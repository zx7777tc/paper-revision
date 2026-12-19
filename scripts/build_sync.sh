#!/usr/bin/env bash
# 编译论文并跳到修改所在页（macOS: Skim / Linux: zathura / Windows: 转交 build_sync.ps1）
#
# 用法（在论文仓库根目录，即 main.tex 所在目录执行）：
#   scripts/build_sync.sh                          # 默认编译 main.tex 并跳到 sections/evaluation.tex:1
#   scripts/build_sync.sh -s sections/eval.tex -l 42
#   scripts/build_sync.sh -m paper/main.tex -n     # -n 只编译，不跳页
set -euo pipefail

source_file="sections/evaluation.tex"
line=1
main="main.tex"
no_jump=0

usage() {
  echo "Usage: $0 [-s source.tex] [-l line] [-m main.tex] [-n]" >&2
}

while getopts ":s:l:m:nh" opt; do
  case "$opt" in
    s) source_file="$OPTARG" ;;
    l) line="$OPTARG" ;;
    m) main="$OPTARG" ;;
    n) no_jump=1 ;;
    h) usage; exit 0 ;;
    \?) echo "Unknown option: -$OPTARG" >&2; usage; exit 2 ;;
    :) echo "Option -$OPTARG requires a value" >&2; usage; exit 2 ;;
  esac
done

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
kernel="$(uname -s 2>/dev/null || echo unknown)"

case "$kernel" in
  MINGW*|MSYS*|CYGWIN*)
    exec powershell.exe -NoProfile -ExecutionPolicy Bypass \
      -File "$(cygpath -w "$script_dir/build_sync.ps1")" \
      -Source "$source_file" -Line "$line" -Main "$main" $([ "$no_jump" -eq 1 ] && echo "-NoJump")
    ;;
esac

if [ ! -f "$main" ]; then
  echo "[build_sync] ERROR: main file not found: $main (run from the paper repo root or pass -m)" >&2
  exit 2
fi

if ! command -v latexmk >/dev/null 2>&1; then
  echo "[build_sync] ERROR: latexmk not found in PATH. Install TeX Live (or MacTeX) first." >&2
  exit 1
fi

main_dir="$(dirname "$main")"
main_name="$(basename "$main")"
pdf_path="$main_dir/$(basename "${main_name%.tex}").pdf"

start_ts="$(date +%s)"
(
  cd "$main_dir"
  latexmk -pdf -synctex=1 -interaction=nonstopmode -halt-on-error "$main_name"
)
end_ts="$(date +%s)"
echo "[build_sync] latexmk OK in $((end_ts - start_ts))s -> $pdf_path"

[ "$no_jump" -eq 1 ] && exit 0

if [ "$kernel" = "Darwin" ]; then
  skim="$(osascript -e 'POSIX path of (path to application "Skim")' 2>/dev/null || true)"
  if [ -n "$skim" ] && [ -x "${skim%/}/Contents/SharedSupport/displayline" ]; then
    ( cd "$main_dir" && "${skim%/}/Contents/SharedSupport/displayline" -r -b "$line" "$(basename "$pdf_path")" "$source_file" )
    echo "[build_sync] jumped to $source_file : $line"
  else
    echo "[build_sync] Skim not found; PDF is at $pdf_path (open $source_file line $line manually)."
    open "$pdf_path" >/dev/null 2>&1 || true
  fi
elif command -v zathura >/dev/null 2>&1; then
  ( cd "$main_dir" && zathura "--synctex-forward" "$line:0:$source_file" "$(basename "$pdf_path")" >/dev/null 2>&1 & )
  echo "[build_sync] jumped to $source_file : $line (zathura)"
else
  echo "[build_sync] No supported PDF reader found (Skim / zathura); PDF is at $pdf_path"
  echo "             Open it and jump manually to $source_file line $line."
fi
