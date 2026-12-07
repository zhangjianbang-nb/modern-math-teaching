#!/bin/zsh
# Final content pass after run_pipeline.sh writes READY_FOR_MERGE.
# Order: fix missing meta -> audits -> math hygiene -> merge -> figures -> bundle -> verify.
set -u
cd /Users/whu/workspace/ai_workspace/modern-math-teaching-20261205 || exit 1
export GEN_PROVIDER="${GEN_PROVIDER:-dsv41z}"
LOG=content/finalize.log
SK=~/.zcode/skills/ai-domain-research-and-teaching/scripts

echo "FINALIZE START $(date '+%F %T')" >> "$LOG"

python3 content/repair_meta.py > content/repair_meta.log 2>&1
python3 content/repair_meta_fields.py > content/repair_meta_fields.log 2>&1
echo "repair_meta $(date '+%F %T')" >> "$LOG"

python3 content/audit_math.py > content/audit_math.log 2>&1
echo "audit_math $(date '+%F %T')" >> "$LOG"

python3 content/audit_claims.py > content/audit_claims.log 2>&1
echo "audit_claims $(date '+%F %T')" >> "$LOG"

python3 content/sanitize_bodies.py > content/sanitize2.log 2>&1
python3 content/fix_math_artifacts.py > content/fixmath_final.log 2>&1
node content/check_katex.js > content/katex_final.log 2>&1
echo "math hygiene $(date '+%F %T')" >> "$LOG"

python3 content/merge.py > content/merge.log 2>&1
echo "merge $(date '+%F %T')" >> "$LOG"

python3 content/dedupe.py > content/dedupe.log 2>&1
echo "dedupe $(date '+%F %T')" >> "$LOG"

python3 content/inject_figs.py > content/inject_figs.log 2>&1
echo "figures $(date '+%F %T')" >> "$LOG"

python3 "$SK/bundle_data.py" --site site > content/bundle.log 2>&1
echo "bundle $(date '+%F %T')" >> "$LOG"

python3 "$SK/verify_site.py" --site site --profile L3 --phase all \
  --json-out content/verify.json > content/verify.log 2>&1
echo "verify $(date '+%F %T') exit=$?" >> "$LOG"
echo "FINALIZE DONE $(date '+%F %T')" >> "$LOG"
