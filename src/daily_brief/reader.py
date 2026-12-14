"""MCP サーバー（calendar_mcp）を起動して、予定とリマインダーを読む部分。

読む道具は毎回同じなので、どの道具を呼ぶかは Claude に選ばせず、ここで決める。
"""

import sys
from dataclasses import dataclass
from datetime import date

from mcp import Client, MCPError, StdioServerParameters
from mcp.types import CallToolResult, TextContent

TIMEOUT_SECONDS = 90

# このプログラムと同じ Python でサーバーを起動する。
# mcp の部品は、決まった環境変数（PATH や HOME など）だけをサーバーに渡す。
# API キーの環境変数は含まれないので、サーバーはキーを受け取らない。
CALENDAR_SERVER = StdioServerParameters(command=sys.executable, args=["-m", "calendar_mcp.server"])


class ReadError(Exception):
    """予定かリマインダーを読めなかった。原因の説明を、そのまま画面に出せる文章で持つ。"""


@dataclass(frozen=True)
class Material:
    """まとめの材料。どちらも、MCP サーバーが返した文章のまま持つ。"""

    events: str
    reminders: str


def text_of(result: CallToolResult) -> str:
    """道具の結果から文章を取り出す。道具がエラーを返していたら ReadError にする。"""
    text = "\n".join(c.text for c in result.content if isinstance(c, TextContent))
    if result.is_error:
        raise ReadError(text or "道具がエラーを返しました")
    return text


def first_cause(err: BaseException) -> BaseException:
    """mcp の部品がまとめて投げたエラー（ExceptionGroup）から、最初の原因を取り出す。"""
    while isinstance(err, BaseExceptionGroup):
        err = err.exceptions[0]
    return err


async def read_material(
    today: date, days: int, server: StdioServerParameters = CALENDAR_SERVER
) -> Material:
    """サーバーを起動し、今日から days 日分の予定と、完了していないリマインダーを読む。"""
    try:
        async with Client(server, read_timeout_seconds=TIMEOUT_SECONDS) as client:
            events = await client.call_tool(
                "list_events", {"start_date": today.isoformat(), "days": days}
            )
            reminders = await client.call_tool("list_reminders", {})
    except (ExceptionGroup, MCPError, OSError) as err:
        cause = first_cause(err)
        if not isinstance(cause, MCPError | OSError):
            raise
        raise ReadError(f"MCP サーバーとやり取りできませんでした：{cause}") from err
    return Material(events=text_of(events), reminders=text_of(reminders))
