#!/bin/zsh
# Chain the remaining content phases after the 47-paper run finishes.
# Resumable: gen_body.py reuses chunks/ and skips units above their floor.
set -u
cd /Users/whu/workspace/ai_workspace/modern-math-teaching-20261205 || exit 1
LOG=content/pipeline.log
echo "PIPELINE START $(date '+%F %T')" >> "$LOG"

echo "WAIT papers $(date '+%F %T')" >> "$LOG"
until python3 content/papers_done.py > content/papers_done.log 2>&1; do sleep 30; done
echo "PAPERS DONE $(date '+%F %T')" >> "$LOG"

python3 content/audit.py > content/audit_papers.log 2>&1
echo "audit $(date '+%F %T')" >> "$LOG"

python3 content/repair_tails.py > content/repair_papers.log 2>&1
echo "repair papers $(date '+%F %T')" >> "$LOG"

python3 content/fix_math_artifacts.py > content/fixmath_papers.log 2>&1
node content/check_katex.js > content/katex_papers.log 2>&1
echo "katex papers $(date '+%F %T')" >> "$LOG"

python3 content/gen_body.py --kinds algorithms,theory,directions,stories --workers 4 > content/gen_atds.log 2>&1
echo "ATDS DONE $(date '+%F %T')" >> "$LOG"

python3 content/repair_tails.py > content/repair_atds.log 2>&1
python3 content/fix_math_artifacts.py > content/fixmath_atds.log 2>&1
node content/check_katex.js > content/katex_atds.log 2>&1
echo "repair/katex atds $(date '+%F %T')" >> "$LOG"

python3 content/gen_body.py --kinds book --workers 4 > content/gen_book.log 2>&1
echo "BOOK DONE $(date '+%F %T')" >> "$LOG"

python3 content/repair_tails.py > content/repair_book.log 2>&1
python3 content/fix_math_artifacts.py > content/fixmath_book.log 2>&1
node content/check_katex.js > content/katex_book.log 2>&1
echo "repair/katex book $(date '+%F %T')" >> "$LOG"

python3 content/gen_body.py --kinds assessments,appendix --workers 4 > content/gen_aa.log 2>&1
echo "AA DONE $(date '+%F %T')" >> "$LOG"

python3 content/repair_tails.py > content/repair_aa.log 2>&1
python3 content/fix_math_artifacts.py > content/fixmath_aa.log 2>&1
node content/check_katex.js > content/katex_all.log 2>&1
echo "repair/katex all $(date '+%F %T')" >> "$LOG"

python3 content/sanitize_bodies.py > content/sanitize.log 2>&1
echo "READY_FOR_MERGE $(date '+%F %T')" >> "$LOG"
