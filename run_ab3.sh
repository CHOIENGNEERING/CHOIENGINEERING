#!/usr/bin/env bash
# Drive run_ab2.sh three times and archive each repetition separately.
# Each repetition keeps its own transcripts, verify output and report under results/rep<N>/.
set -uo pipefail

ROOT="/c/Users/ASUS TUF/ab3d"
RES="$ROOT/results"

# refuse to start on top of a live run
if [ -e "$RES/.run.lock" ]; then
  echo "!!! abort: $RES/.run.lock exists"; exit 3
fi
mkdir -p "$RES"

for rep in 1 2 3; do
  echo "##### repetition $rep starting $(date -u +%FT%TZ)"
  bash "$ROOT/run_ab2.sh"
  rc=$?
  echo "##### repetition $rep run_ab2 exit=$rc $(date -u +%FT%TZ)"

  d="$RES/rep$rep"
  rm -rf "$d"; mkdir -p "$d"
  cp "$RES/run.log" "$d/run.log" 2>/dev/null
  cp "$ROOT/case_A/armA.jsonl" "$d/armA.jsonl" 2>/dev/null
  cp "$ROOT/case_B/armB.jsonl" "$d/armB.jsonl" 2>/dev/null
  cp "$ROOT/case_A/armA.err"   "$d/armA.err"   2>/dev/null
  cp "$ROOT/case_B/armB.err"   "$d/armB.err"   2>/dev/null
  mv "$RES"/armA.start "$RES"/armA.end "$RES"/armA.session \
     "$RES"/armB.start "$RES"/armB.end "$RES"/armB.session \
     "$RES"/verify.txt "$RES"/ab_report.md "$d"/ 2>/dev/null
  [ "$rc" -ne 0 ] && echo "##### repetition $rep was not valid (exit $rc) — see $d/run.log"
done

echo "##### all repetitions done $(date -u +%FT%TZ)"
