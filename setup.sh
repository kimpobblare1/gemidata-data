#!/usr/bin/env bash
# 개미데이터 마감 글 자동화 — 작업 폴더 준비 (새 세션에서 한 번 실행)
# 사용 전: add_repo로 kimpobblare1/kemi, kimpobblare1/gemidata-data 를 push 권한으로 붙여둘 것
set -e
A=/home/claude/auto            # 이 automation 브랜치 클론 위치
cd /home/claude
[ -d site/.git ] || git clone -q --depth 1 https://github.com/kimpobblare1/kemi site
git -C site pull -q --rebase origin main
rm -rf gd && git clone -q --depth 1 -b data https://github.com/kimpobblare1/gemidata-data gd
mkdir -p h handoff/tools /mnt/user-data/outputs
cp $A/template/daily_merged_template.html h/
cp $A/tools/*.py handoff/tools/
cp $A/build_daily.py handoff/
python3 -c "import docx, playwright" 2>/dev/null || pip install -q --break-system-packages python-docx playwright
echo "setup ok: site=$(git -C site rev-parse --short HEAD) data=$(git -C gd log -1 --format=%cd --date=iso)"
