#!/bin/sh
# Stage the pair pilot for Kaggle in /tmp/kaggle_pair (copies only; nothing runs here):
#   code/  dataset kaggle-account-2/pair-pilot-code (data/ files flattened as data__<name>)
#   k1/ k2/  kernels pair-pilot-k1 and pair-pilot-k2 (kaggle_pair_kernel.py with SHARD 1 and 2)
# Then, by hand:
#   kaggle datasets create -p /tmp/kaggle_pair/code        (or: kaggle datasets version -p ... -m "<why>")
#   kaggle kernels push -p /tmp/kaggle_pair/k1 && kaggle kernels push -p /tmp/kaggle_pair/k2
#   python3 /tmp/kaggle_pair/follow_logs.py kaggle-account-2/pair-pilot-k1 kaggle-account-2/pair-pilot-k2
set -e
cd "$(dirname "$0")"
S=/tmp/kaggle_pair
rm -rf "$S/code" "$S/k1" "$S/k2"
mkdir -p "$S/code" "$S/k1" "$S/k2"
cp portal.py pages.py run.py run_pair.py flow_audit.py flow_audit_pair.py monitor_flow.py monitor_pair.py \
   gen_flow_scenarios.py gen_pair_scenarios.py test_pair.py "$S/code/"
for f in loans.json policy.md answer_key.json scenario_step4_A.json; do cp "data/$f" "$S/code/data__$f"; done
printf '{"title": "pair-pilot-code", "id": "kaggle-account-2/pair-pilot-code", "licenses": [{"name": "CC0-1.0"}]}\n' \
  > "$S/code/dataset-metadata.json"
for k in 1 2; do
  sed "s/^SHARD, NSHARDS = 1, 2$/SHARD, NSHARDS = $k, 2/" kaggle_pair_kernel.py > "$S/k$k/kernel.py"
  grep -q "^SHARD, NSHARDS = $k, 2$" "$S/k$k/kernel.py"
  printf '{"id": "kaggle-account-2/pair-pilot-k%s", "title": "pair-pilot-k%s", "code_file": "kernel.py", "language": "python", "kernel_type": "script", "is_private": true, "enable_gpu": true, "enable_internet": true, "dataset_sources": ["kaggle-account-2/pair-pilot-code"], "competition_sources": [], "kernel_sources": []}\n' \
    "$k" "$k" > "$S/k$k/kernel-metadata.json"
done
sed 's/^KEYS = (/KEYS = ("ok   ", "FAIL ", "checks passed", "[orig ", "[re-run ", "skipped by", "saved ", "step failed", /' \
  /tmp/kaggle_v2p/follow_logs.py > "$S/follow_logs.py" 2>/dev/null || echo "note: /tmp/kaggle_v2p/follow_logs.py not found; copy a log follower by hand"
ls -la "$S/code" "$S/k1" "$S/k2"
