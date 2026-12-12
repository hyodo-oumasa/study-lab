"""コマンドとして動かす部分。ふだんは run_daily_brief.sh から呼ばれる。"""

import argparse
import asyncio
import os
import sys
from datetime import date

from anthropic import Anthropic, APIConnectionError, APIStatusError, AuthenticationError

from daily_brief.brief import MODELS, SYSTEM_PROMPT, BriefError, build_prompt, make_brief
from daily_brief.reader import ReadError, read_material

DAYS = 7


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="run_daily_brief.sh",
        description=f"今日から {DAYS} 日分の予定とリマインダーを、Claude API でまとめる。",
    )
    parser.add_argument("--model", choices=sorted(MODELS), default="haiku", help="使うモデル")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Claude に送る文章を表示するだけで、送らない（料金はかからない）",
    )
    return parser.parse_args(argv)


def fail(message: str) -> int:
    print(message, file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not args.dry_run and not os.environ.get("ANTHROPIC_API_KEY"):
        return fail("API キーがありません。run_daily_brief.sh から起動してください。")

    today = date.today()
    print("予定とリマインダーを読んでいます…", file=sys.stderr)
    try:
        material = asyncio.run(read_material(today, DAYS))
    except ReadError as err:
        return fail(str(err))

    prompt = build_prompt(material, today, DAYS)
    if args.dry_run:
        print(f"--- 指示 ---\n{SYSTEM_PROMPT}\n--- 送る内容 ---\n{prompt}")
        return 0

    print("Claude がまとめています…", file=sys.stderr)
    model = MODELS[args.model]
    try:
        brief = make_brief(Anthropic(), model, prompt)
    except BriefError as err:
        return fail(str(err))
    except AuthenticationError:
        return fail("API キーが使えませんでした。期限が切れているか、無効になっています。")
    except APIStatusError as err:
        return fail(f"Claude API がエラーを返しました（{err.status_code}）：{err.message}")
    except APIConnectionError as err:
        return fail(f"Claude API につながりませんでした：{err}")

    print(f"\n{brief.text}\n")
    print(
        f"（{model.id}、入力 {brief.input_tokens}・出力 {brief.output_tokens} トークン、"
        f"約 {brief.cost:.5f} ドル）"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
