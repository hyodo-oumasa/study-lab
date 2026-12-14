import io
import json
from datetime import date

from calendar_mcp.calendar_source import FIELD_SEP, RECORD_SEP, Event, parse_output
from calendar_mcp.reminders_source import Reminder
from calendar_mcp.reminders_source import parse_output as parse_reminders
from calendar_mcp.server import Sources, handle, serve


def fake_fetch(start: date, days: int) -> list[Event]:
    """カレンダーの代わりに、決まった予定を返す。テストのときだけ使う代役。"""
    return [
        Event("個人", "歯医者", "2026-10-15T10:00:00", "2026-10-15T11:00:00", False),
        Event("個人", "旅行", "2026-10-16T00:00:00", "2026-10-17T00:00:00", True),
    ]


def failing_fetch(start: date, days: int) -> list[Event]:
    raise RuntimeError("許可されていません")


def fake_reminders(list_name: str) -> list[Reminder]:
    """リマインダーの代わりに、決まったリマインダーを返す。テストのときだけ使う代役。"""
    items = [
        Reminder("買い物", "牛乳", "2026-12-12T09:00:00", False),
        Reminder("仕事", "請求書", "", True),
    ]
    return [r for r in items if not list_name or r.list_name == list_name]


def failing_reminders(list_name: str) -> list[Reminder]:
    raise RuntimeError("許可されていません")


def sources(fetch=fake_fetch, reminders=fake_reminders) -> Sources:
    return Sources(events=fetch, reminders=reminders)


def respond(message: dict, fetch=fake_fetch, reminders=fake_reminders) -> dict:
    """handle の応答を返す。応答がない（None）ときは、テストを失敗させる。"""
    response = handle(message, sources(fetch, reminders))
    assert response is not None
    return response


def test_initialize_returns_server_info():
    response = respond({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
    assert response["result"]["protocolVersion"] == "2025-06-18"
    assert response["result"]["serverInfo"]["name"] == "study-lab-calendar"
    assert "tools" in response["result"]["capabilities"]


def test_notification_gets_no_response():
    message = {"jsonrpc": "2.0", "method": "notifications/initialized"}
    assert handle(message, sources()) is None


def test_tools_list_has_read_only_tools():
    response = respond({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    tools = response["result"]["tools"]
    assert [t["name"] for t in tools] == ["list_events", "list_reminders"]
    assert all(t["annotations"]["readOnlyHint"] is True for t in tools)


def call(arguments: dict, fetch=fake_fetch) -> dict:
    message = {
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "list_events", "arguments": arguments},
    }
    return respond(message, fetch)["result"]


def test_tools_call_lists_events():
    result = call({"start_date": "2026-10-15", "days": 2})
    text = result["content"][0]["text"]
    assert "isError" not in result
    assert "歯医者" in text
    assert "2026-10-16 終日 旅行（個人）" in text


def test_tools_call_rejects_bad_date():
    result = call({"start_date": "10/15"})
    assert result["isError"] is True


def test_tools_call_rejects_too_many_days():
    result = call({"start_date": "2026-10-15", "days": 32})
    assert result["isError"] is True


def test_tools_call_reports_calendar_error():
    result = call({"start_date": "2026-10-15"}, fetch=failing_fetch)
    assert result["isError"] is True
    assert "許可されていません" in result["content"][0]["text"]


def test_unknown_method_is_an_error():
    response = respond({"jsonrpc": "2.0", "id": 4, "method": "resources/list"})
    assert response["error"]["code"] == -32601


def test_serve_answers_one_line_per_request():
    stdin = io.StringIO(
        '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n'
        '{"jsonrpc":"2.0","method":"notifications/initialized"}\n'
        '{"jsonrpc":"2.0","id":2,"method":"tools/list"}\n'
    )
    stdout = io.StringIO()
    serve(stdin, stdout, sources())
    lines = stdout.getvalue().splitlines()
    assert [json.loads(line)["id"] for line in lines] == [1, 2]


def test_parse_output_sorts_by_start():
    records = [
        ["個人", "B", "2026-10-15T13:00:00", "2026-10-15T14:00:00", "false"],
        ["個人", "A\n改行\tタブ", "2026-10-15T09:00:00", "2026-10-15T10:00:00", "false"],
    ]
    text = RECORD_SEP.join(FIELD_SEP.join(r) for r in records) + "\n"
    assert [e.title for e in parse_output(text)] == ["A\n改行\tタブ", "B"]


def test_parse_output_of_no_events_is_empty():
    assert parse_output("\n") == []


def call_reminders(arguments: dict, reminders=fake_reminders) -> dict:
    message = {
        "jsonrpc": "2.0",
        "id": 5,
        "method": "tools/call",
        "params": {"name": "list_reminders", "arguments": arguments},
    }
    return respond(message, reminders=reminders)["result"]


def test_list_reminders_lists_all_lists():
    result = call_reminders({})
    text = result["content"][0]["text"]
    assert "isError" not in result
    assert "- 期限 2026-12-12T09:00:00 牛乳（買い物）" in text
    assert "- 期限なし 請求書 [旗]（仕事）" in text


def test_list_reminders_filters_by_list():
    text = call_reminders({"list_name": "買い物"})["content"][0]["text"]
    assert "牛乳" in text
    assert "請求書" not in text


def test_list_reminders_unknown_list_says_so():
    result = call_reminders({"list_name": "ない"})
    assert "isError" not in result
    assert "「ない」" in result["content"][0]["text"]


def test_list_reminders_rejects_non_string_list_name():
    assert call_reminders({"list_name": 3})["isError"] is True


def test_list_reminders_reports_error():
    result = call_reminders({}, reminders=failing_reminders)
    assert result["isError"] is True
    assert "許可されていません" in result["content"][0]["text"]


def test_unknown_tool_is_an_error():
    message = {
        "jsonrpc": "2.0",
        "id": 6,
        "method": "tools/call",
        "params": {"name": "delete_reminder", "arguments": {}},
    }
    assert respond(message)["error"]["code"] == -32602


def test_parse_reminders_sorts_by_due_and_puts_no_due_last():
    records = [
        FIELD_SEP.join(["仕事", "期限なし", "", "false"]),
        FIELD_SEP.join(["仕事", "あと", "2026-12-20T09:00:00", "false"]),
        FIELD_SEP.join(["買い物", "さき\n2 行目", "2026-12-12T09:00:00", "true"]),
    ]
    result = parse_reminders(RECORD_SEP.join(records) + "\n")
    assert [r.title for r in result] == ["さき\n2 行目", "あと", "期限なし"]
    assert result[0].flagged is True


def test_parse_reminders_empty_output():
    assert parse_reminders("\n") == []
