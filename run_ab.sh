#!/usr/bin/env bash
# Autonomous A/B for the meta-cognitive planner block.
# Survives a gateway restart: sleeps, waits for health, then runs both arms.
set -uo pipefail

ROOT="/c/Users/ASUS TUF/ab3d"
RES="$ROOT/results"
VPY="C:/Users/ASUS TUF/AppData/Local/hermes/installs/91c669b74c75944b/environments/5efde0b83aa947c1986d430e487b7126/venv/Scripts/python.exe"
HERMES_BIN="$(command -v hermes 2>/dev/null || echo "/c/Users/ASUS TUF/AppData/Local/hermes/hermes-agent/.hermes/bin/hermes")"
PROMPT='Implement the chamfer feature in this repo: `python3 cli.py --chamfer 2.0` must write a watertight STL and exit 0, and the existing test suite must stay green. Keep the change minimal.'

mkdir -p "$RES"
exec >>"$RES/run.log" 2>&1
echo "=================== run_ab start $(date -u +%FT%TZ) ==================="

# 0. grace period: the caller restarts the gateway right after launching this script.
#    Spending this sleep first guarantees we never measure the pre-restart (old-code) gateway.
sleep 60

# 1. wait for the gateway to come back (restart may still be in flight)
for i in $(seq 72); do
  if "$HERMES_BIN" gateway status 2>/dev/null | grep -q "Gateway is running"; then
    echo "gateway up after ~$((i*5))s"; break
  fi
  sleep 5
done
sleep 15

# 2. fresh, identical fixtures
rm -rf "$ROOT/case_A" "$ROOT/case_B"
cp -r "$ROOT/src" "$ROOT/case_A"
cp -r "$ROOT/src" "$ROOT/case_B"
find "$ROOT/case_A" "$ROOT/case_B" -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null
rm -rf "$ROOT/case_A/build" "$ROOT/case_B/build"
echo "fixtures reset: $(find "$ROOT/case_A" -type f | wc -l) files per arm"

# 3. run one arm
run_arm() {
  local arm="$1" flag="$2"
  local bool="false"; [ "$flag" = "1" ] && bool="true"
  # The prompt is assembled inside the long-lived gateway process, so a client-side env
  # var may not reach it. Set the config key too — one of the two must land.
  echo "--- config set agent.meta_cognitive_planner=$bool"
  "$HERMES_BIN" config set agent.meta_cognitive_planner "$bool" 2>&1 | tail -2
  sleep 3
  date +%s > "$RES/arm$arm.start"
  echo "--- arm $arm starting, HERMES_META_COGNITIVE_PLANNER=$flag, $(date -u +%FT%TZ)"
  ( cd "$ROOT/case_$arm" && \
    HERMES_META_COGNITIVE_PLANNER="$flag" timeout 900 "$HERMES_BIN" chat -q "$PROMPT" \
      --oneshot --format stream-json --max-turns 40 > "arm$arm.jsonl" 2> "arm$arm.err" ; \
    echo "arm $arm exit=$?" )
  date +%s > "$RES/arm$arm.end"
}

run_arm A 0
run_arm B 1

# 4. independent verification + report
cd "$ROOT" || exit 1
python3 verify_ab.py > "$RES/verify.txt" 2>&1
"$VPY" analyze_ab.py > "$RES/ab_report.md" 2>&1
echo "--- report written: $RES/ab_report.md"
echo "=================== run_ab done $(date -u +%FT%TZ) ==================="
