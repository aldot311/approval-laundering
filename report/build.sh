#!/bin/zsh
# report.md -> report.html -> report.pdf (Chrome headless)
cd "$(dirname "$0")"
pandoc report.md -s --metadata pagetitle="Approval Laundering" -c style.css -o report.html || exit 1
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="$PWD/report.pdf" "file://$PWD/report.html" 2>/dev/null
ls -la report.pdf
