import asyncio
import json
import sys
from datetime import date
from pathlib import Path

import httpx2
import pytest
from anthropic import Anthropic
from mcp import StdioServerParameters

from daily_brief import cli, reader
from daily_brief.brief import MODELS, BriefError, build_prompt, make_brief
from daily_brief.reader import Material, ReadError, read_material

TODAY = date(2026, 12, 13)
MATERIAL = Material(
    events="- 2026-12-13 終日 大掃除（個人）", reminders="- 期限なし 牛乳（買い物）"
)


def fake_server(*args: str) -> StdioServerParameters:
    script = Path(__file__).with_name("fake_calendar_server.py")
    return StdioServerParameters(
        command=sys.executable,
        args=[str(script), *args],
        # Windows でも日本語をそのままやり取りできるようにする
        env={"PYTHONUTF8": "1"},
    )


def fake_claude(text="【今日やること】\n・大掃除", stop_reason="end_turn", status=200):
    """API の代わりに決まった返事を返すクライアントと、送られた内容の記録を作る。"""
    sent: list[dict] = []

    def reply(request: httpx2.Request) -> httpx2.Response:
        sent.append(json.loads(request.content))
        if status != 200:
            error = {"type": "invalid_request_error", "message": "残高が足りません"}
            return httpx2.Response(status, json={"type": "error", "error": error})
        content = [{"type": "thinking", "thinking": "", "signature": "x"}]
        if text:
            content.append({"type": "text", "text": text})
        return httpx2.Response(
            200,
            json={
                "id": "msg_test",
                "type": "message",
                "role": "assistant",
                "model": "claude-haiku-5-5",
                "content": content,
                "stop_reason": stop_reason,
                "stop_sequence": None,
                "usage": {"input_tokens": 2000, "output_tokens": 1000},
            },
        )

    http_client = httpx2.Client(transport=httpx2.MockTransport(reply))
    return Anthropic(api_key="test", http_client=http_client, max_retries=0), sent


def test_read_material_calls_both_tools(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    material = asyncio.run(read_material(TODAY, 7, fake_server()))
    assert "歯医者 7 日分" in material.events
    assert "2026-12-13" in material.events
    # 親のプログラムにキーがあっても、サーバーには渡らない
    assert "牛乳 キーなし" in material.reminders


def test_read_material_reports_tool_error():
    with pytest.raises(ReadError, match="カレンダーを読めませんでした：許可されていません"):
        asyncio.run(read_material(TODAY, 7, fake_server("fail")))


def test_build_prompt_has_weekdays_and_material():
    prompt = build_prompt(MATERIAL, TODAY, 7)
    assert prompt.startswith("今日は 2026-12-13（日） です。")
    assert "2026-12-19（土）" in prompt
    assert "2026-12-20" not in prompt
    assert MATERIAL.events in prompt
    assert MATERIAL.reminders in prompt


def test_make_brief_sends_once_and_calculates_cost():
    client, sent = fake_claude()
    brief = make_brief(client, MODELS["haiku"], "本文")
    assert brief.text == "【今日やること】\n・大掃除"
    assert brief.cost == pytest.approx(0.0007)
    assert len(sent) == 1
    assert sent[0]["model"] == "claude-haiku-5-5"
    assert sent[0]["messages"] == [{"role": "user", "content": "本文"}]
    assert "tools" not in sent[0]


@pytest.mark.parametrize("stop_reason", ["max_tokens", "refusal"])
def test_make_brief_rejects_unfinished_reply(stop_reason):
    client, _ = fake_claude(stop_reason=stop_reason)
    with pytest.raises(BriefError, match=stop_reason):
        make_brief(client, MODELS["haiku"], "本文")


def test_make_brief_rejects_empty_reply():
    client, _ = fake_claude(text="")
    with pytest.raises(BriefError, match="文章がありません"):
        make_brief(client, MODELS["haiku"], "本文")


def use_fakes(monkeypatch, server_arg: str | None = None, **claude) -> list[dict]:
    """cli が使うサーバーと API を、どちらも代役に差し替える。"""
    server = fake_server(*([server_arg] if server_arg else []))
    client, sent = fake_claude(**claude)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    monkeypatch.setattr(
        cli, "read_material", lambda today, days: reader.read_material(today, days, server)
    )
    monkeypatch.setattr(cli, "Anthropic", lambda: client)
    return sent


def test_main_prints_brief_and_cost(monkeypatch, capsys):
    sent = use_fakes(monkeypatch)
    assert cli.main([]) == 0
    out = capsys.readouterr().out
    assert "・大掃除" in out
    assert "約 0.00070 ドル" in out
    assert "歯医者 7 日分" in sent[0]["messages"][0]["content"]


def test_main_dry_run_does_not_send(monkeypatch, capsys):
    sent = use_fakes(monkeypatch)
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    assert cli.main(["--dry-run"]) == 0
    assert "歯医者 7 日分" in capsys.readouterr().out
    assert sent == []


def test_main_without_key_stops_before_reading(monkeypatch, capsys):
    sent = use_fakes(monkeypatch, "crash")
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    assert cli.main([]) == 1
    assert "API キーがありません" in capsys.readouterr().err
    assert sent == []


@pytest.mark.parametrize(
    ("server_arg", "message"),
    [("fail", "カレンダーを読めませんでした"), ("crash", "MCP サーバーとやり取りできませんでした")],
)
def test_main_does_not_send_when_reading_fails(monkeypatch, capsys, server_arg, message):
    sent = use_fakes(monkeypatch, server_arg)
    assert cli.main([]) == 1
    assert message in capsys.readouterr().err
    assert sent == []


def test_main_reports_api_error(monkeypatch, capsys):
    use_fakes(monkeypatch, status=400)
    assert cli.main([]) == 1
    err = capsys.readouterr().err
    assert "（400）" in err
    assert "残高が足りません" in err


def test_main_explains_invalid_key(monkeypatch, capsys):
    use_fakes(monkeypatch, status=401)
    assert cli.main([]) == 1
    assert "API キーが使えませんでした" in capsys.readouterr().err
