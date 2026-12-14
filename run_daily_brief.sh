#!/bin/zsh
# 今日からの予定とリマインダーを、Claude API でまとめる。
# API キーは macOS のキーチェーンから取り出し、このプログラムだけに渡す。
# ファイル、画面、履歴には残さない。
#
# 使い方：
#   ./run_daily_brief.sh                 まとめを表示する
#   ./run_daily_brief.sh --dry-run       送る内容だけを表示する（キーも料金も使わない）
#   ./run_daily_brief.sh --model sonnet  モデルを変える
set -eu
cd "${0:A:h}"

KEYCHAIN_ITEM="anthropic-mcp-course"
PYTHON="venv/bin/python"

# 送らないとき（使い方の表示も含む）は、キーを取り出さない。
for arg in "$@"; do
  case "$arg" in
    --dry-run|-h|--help) exec "$PYTHON" -m daily_brief.cli "$@" ;;
  esac
done

if ! KEY="$(security find-generic-password -a "$USER" -s "$KEYCHAIN_ITEM" -w 2>/dev/null)"; then
  echo "キーチェーンから API キーを取り出せませんでした。" >&2
  echo "キーを登録していないか、確認の画面で「拒否」を押した可能性があります。" >&2
  exit 1
fi

ANTHROPIC_API_KEY="$KEY" exec "$PYTHON" -m daily_brief.cli "$@"
