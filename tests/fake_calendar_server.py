"""テスト用の MCP サーバー。本物と同じやり取りをし、決まった予定を返す。

引数に fail を付けると予定の読み取りに失敗し、crash を付けるとすぐに終わる。
"""

import os
import sys
from datetime import date

from calendar_mcp.calendar_source import Event
from calendar_mcp.reminders_source import Reminder
from calendar_mcp.server import Sources, serve


def events(start: date, days: int) -> list[Event]:
    if "fail" in sys.argv:
        raise RuntimeError("許可されていません")
    day = start.isoformat()
    return [Event("個人", f"歯医者 {days} 日分", f"{day}T10:00:00", f"{day}T11:00:00", False)]


def reminders(list_name: str) -> list[Reminder]:
    # API キーがサーバーに渡っていないことを、テストから確かめられるようにする
    key = "あり" if "ANTHROPIC_API_KEY" in os.environ else "なし"
    return [Reminder("買い物", f"牛乳 キー{key}", "", False)]


if __name__ == "__main__":
    if "crash" in sys.argv:
        sys.exit(1)
    serve(sys.stdin, sys.stdout, Sources(events=events, reminders=reminders))
