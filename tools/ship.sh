#!/bin/sh
# 핵심 시험 → 커밋 → 배포 → 확인. 사용법: sh tools/ship.sh "커밋 메시지"
cd "$(dirname "$0")/.." || exit 1
sh tools/build_css.sh 2>&1 | grep -i error
python3 tools/stamp_art.py >/dev/null && python3 tools/build_release.py >/dev/null || exit 1
( cd /home/claude/t && for t in n a g h d e t gd tp tr cp nm rv jn ct st p1 bk tg ti sg ar sy mp sv cd lg; do PYTHONPATH=. python3 $t.py > out_$t.txt 2>&1 || { echo "실패: $t"; tail -3 out_$t.txt; exit 1; }; done
  grep -q "'badn': 0" out_n.txt || { echo "실패: 피해 예측"; exit 1; }
  grep -h "^FAIL\|pageerror\|오류 \[.\+\]" out_*.txt && exit 1; grep "online [0-9]" out_t.txt; exit 0 ) || exit 1
rm -rf tools/__pycache__ tools/test/__pycache__
git add -A && git commit -q -m "$1" && git fetch -q && git push origin HEAD:main 2>&1 | tail -1
for i in 1 2 3 4 5 6 7 8 9 10; do sleep 15; r=$(gh api "repos/jaeyoung1004ms/hexa-aether/commits/$(git rev-parse HEAD)/check-runs" -q '[.check_runs[]|select(.name=="deploy")|.conclusion]|first'); [ "$r" = success ] && { echo "배포 완료"; exit 0; }; done; echo "배포 확인 안 됨: $r"
