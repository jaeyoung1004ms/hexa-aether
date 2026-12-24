#!/bin/sh
# 시험 도구 준비: 새 작업 공간에서 한 번만 실행. 이후 `cd /home/claude/t && python3 n.py` 처럼 사용
set -e
R=$(cd "$(dirname "$0")/../.." && pwd); T=/home/claude/t
[ "$R" = /home/claude/hexa-aether ] || { mkdir -p /home/claude; ln -sfn "$R" /home/claude/hexa-aether; }
mkdir -p $T/www $T/px; cp "$R"/tools/test/*.py $T/; gunzip -c "$R/tools/test/prev7.html.gz" > $T/prev7.html
ln -sfn "$R" $T/www/hexa-aether; cp "$R"/assets/sprites/*.webp $T/px/
python3 -c "import playwright, cv2, PIL" || pip install --break-system-packages playwright opencv-python-headless pillow numpy
echo "n 피해·ZOC / a 자동 턴 / s 소환 / g 목표 / h 메뉴 / d 대화 / e 덱·강화·이벤트 / k AI / t 오프라인 / rec <id> 공격 촬영 / ko <id> 쓰러짐 촬영 / sim 대량 대전"
