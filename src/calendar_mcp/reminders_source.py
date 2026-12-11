"""macOS のリマインダーのアプリから、まだ完了していないリマインダーを読む部分。

カレンダーと同じく、AppleScript を osascript コマンドで実行して問い合わせる。
完了済みを含む全件（144 件）を数えたときは約 70 秒かかったため、
アプリの中で「完了していないもの」に絞ってから読む（約 3 秒だった）。
"""

import subprocess
from dataclasses import dataclass

TIMEOUT_SECONDS = 60

# 件名に改行やタブが入っていても崩れないように、区切りには
# ふつうの文章に出てこない制御文字を使う。
FIELD_SEP = "\x1f"  # 項目の区切り（Unit Separator）
RECORD_SEP = "\x1e"  # 1 件の区切り（Record Separator）

# 1 件の形：リストの名前、件名、期限（なければ空）、旗が付いているか
APPLESCRIPT = """
on run argv
    set listFilter to item 1 of argv
    set fs to character id 31
    set rsep to character id 30
    set output to {}
    tell application "Reminders"
        repeat with l in lists
            set listName to name of l
            if listFilter is "" or listName is listFilter then
                set rs to (reminders of l whose completed is false)
                repeat with r in rs
                    set d to due date of r
                    if d is missing value then
                        set ds to ""
                    else
                        set ds to (d as «class isot» as string)
                    end if
                    set end of output to listName & fs & (name of r) & fs & ds & fs & ¬
                        ((flagged of r) as string)
                end repeat
            end if
        end repeat
    end tell
    set AppleScript's text item delimiters to rsep
    return output as string
end run
"""


@dataclass(frozen=True)
class Reminder:
    list_name: str
    title: str
    due: str  # 期限。YYYY-MM-DDTHH:MM:SS の形。期限がなければ空
    flagged: bool


def parse_output(text: str) -> list[Reminder]:
    """AppleScript の出力を、リマインダーの一覧にする。

    期限の早い順に並べ、期限のないものは最後に置く。
    """
    reminders = []
    for record in text.rstrip("\n").split(RECORD_SEP):
        if not record.strip():
            continue
        list_name, title, due, flagged = record.split(FIELD_SEP)
        reminders.append(Reminder(list_name, title, due, flagged == "true"))
    return sorted(reminders, key=lambda r: (r.due == "", r.due, r.list_name, r.title))


def fetch_reminders(list_name: str = "") -> list[Reminder]:
    """まだ完了していないリマインダーを読む。list_name を渡すと、そのリストだけを読む。"""
    try:
        completed = subprocess.run(
            ["osascript", "-", list_name],
            input=APPLESCRIPT,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as err:
        raise RuntimeError(str(err)) from err
    if completed.returncode != 0:
        message = completed.stderr.strip() or f"osascript の終了コード {completed.returncode}"
        raise RuntimeError(message)
    return parse_output(completed.stdout)
