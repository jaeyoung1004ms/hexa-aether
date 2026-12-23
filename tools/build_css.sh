#!/bin/sh
# index.html에서 쓰는 Tailwind 클래스만 모아 tailwind.css 생성. 클래스를 추가/변경하면 다시 실행.
# 사용법: sh tools/build_css.sh
cd "$(dirname "$0")/.." || exit 1
T=$(mktemp -d)
printf '@tailwind base;\n@tailwind components;\n@tailwind utilities;\n' > "$T/in.css"
npx --yes tailwindcss@3.4.17 -i "$T/in.css" -o tailwind.css --content ./index.html --minify
rm -rf "$T"
