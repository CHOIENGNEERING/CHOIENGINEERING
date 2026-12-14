#!/usr/bin/env bash
# Autonomous A/B for the meta-cognitive planner block — v2 (supersedes run_ab.sh).
#
# v1 failed three ways, each now guarded:
#  1. two concurrent copies ran (no lock) → arms interleaved;
#  2. `rm -rf case_A` failed while a stray oneshot had cwd=case_A, so arm A's repo
#     root ended up as case_A/src/ instead of case_A/ → abort if the fixture is wrong;
#  3. nothing tied an arm's transcript to the prompt actually sent → assert on
#     state.db system_prompts before trusting any number.
set -uo pipefail

ROOT="/c/Users/ASUS TUF/ab3d"
RES="$ROOT/results"
VPY="C:/Users/ASUS TUF/AppData/Local/hermes/installs/91c669b74c75944b/environments/5efde0b83aa947c1986d430e487b7126/venv/Scripts/python.exe"
HERMES_BIN="$(command -v hermes 2>/dev/null || echo "/c/Users/ASUS TUF/AppData/Local/hermes/hermes-agent/.hermes/bin/hermes")"
CFG="$HOME/AppData/Local/hermes/config.yaml"
PROMPT='Implement the chamfer feature in this repo: `python3 cli.py --chamfer 2.0` must write a watertight STL and exit 0, and the existing test suite must stay green. Keep the change minimal.'
REQUIRED="cli.py mesh/bevel.py mesh/primitives.py tests/test_cli.py docs/geometry.md"

mkdir -p "$RES"
exec >>"$RES/run.log" 2>&1

# --- 0. single instance -------------------------------------------------------
LOCK="$RES/.run.lock"
if ! mkdir "$LOCK" 2>/dev/null; then
  echo "!!! abort: $LOCK exists (pid $(cat "$LOCK/pid" 2>/dev/null)) — another run is live"
  exit 3
fi
echo $$ > "$LOCK/pid"
trap 'rm -rf "$LOCK"' EXIT
echo "=================== run_ab v2 start $(date -u +%FT%TZ) pid=$$ ==================="

# --- 1. gateway health --------------------------------------------------------
for i in $(seq 72); do
  "$HERMES_BIN" gateway status 2>/dev/null | grep -q "Gateway is running" && break
  sleep 5
done
"$HERMES_BIN" gateway status 2>&1 | grep -i "running\|pid" | head -2

# --- 2. fixtures: build fresh, then prove the layout --------------------------
reset_case() {
  local d="$ROOT/case_$1"
  for try in 1 2 3; do
    rm -rf "$d" 2>/dev/null
    [ ! -e "$d" ] && break
    echo "  rm -rf $d busy (try $try) — waiting"; sleep 5
  done
  mkdir -p "$d"
  cp -r "$ROOT/src/." "$d"/
  find "$d" -name __pycache__ -prune -exec rm -rf {} + 2>/dev/null
  rm -rf "$d/build"
  local missing=""
  for f in $REQUIRED; do [ -e "$d/$f" ] || missing="$missing $f"; done
  if [ -n "$missing" ]; then
    echo "!!! abort: case_$1 fixture incomplete, missing:$missing"; return 1
  fi
  echo "  case_$1 ready: $(find "$d" -type f | wc -l) files"
}
reset_case A || exit 4
reset_case B || exit 4

# --- 3. arms ------------------------------------------------------------------
run_arm() {
  local arm="$1" flag="$2" d="$ROOT/case_$1"
  local bool="false"; [ "$flag" = "1" ] && bool="true"
  echo "--- config set agent.meta_cognitive_planner=$bool"
  "$HERMES_BIN" config set agent.meta_cognitive_planner "$bool" >/dev/null 2>&1
  for i in $(seq 20); do
    grep -q "meta_cognitive_planner: $bool" "$CFG" 2>/dev/null && break
    sleep 1
  done
  date +%s > "$RES/arm$arm.start"
  echo "--- arm $arm start bool=$bool $(date -u +%FT%TZ)"
  ( cd "$d" && \
    HERMES_META_COGNITIVE_PLANNER="$flag" timeout 1200 "$HERMES_BIN" chat -q "$PROMPT" \
      --oneshot --format stream-json --max-turns 40 > "arm$arm.jsonl" 2> "arm$arm.err" ; \
    echo "arm $arm exit=$?" )
  date +%s > "$RES/arm$arm.end"
  grep -m1 '^Session:' "$d/arm$arm.err" | sed 's/Session: //' | tr -d '\r' > "$RES/arm$arm.session"
  echo "--- arm $arm session $(cat "$RES/arm$arm.session")"
}

run_arm A 0
run_arm B 1

# --- 4. arm-validity assertion (the step v1 was missing) ----------------------
"$VPY" - <<'PY'
import os, sqlite3, sys
ROOT = r"C:/Users/ASUS TUF/ab3d"; RES = ROOT + "/results"
DB = r"C:/Users/ASUS TUF/AppData/Local/hermes/state.db"
BLOCK = "Meta-cognitive planner"
c = sqlite3.connect('file:%s?mode=ro' % DB.replace('\\', '/'), uri=True)
want = {"A": False, "B": True}
ok = True
for arm, has_block in want.items():
    p = f"{RES}/arm{arm}.session"
    sid = open(p).read().strip() if os.path.exists(p) else ""
    row = c.execute("select system_prompt_hash from sessions where id=?", (sid,)).fetchone()
    pr = c.execute("select prompt from system_prompts where hash=?", (row[0],)).fetchone()[0] if row and row[0] else ""
    got = BLOCK in pr
    if got != has_block: ok = False
    print(("OK  " if got == has_block else "BAD ") + f"arm {arm}: block_injected={got} expected={has_block} prompt_len={len(pr)}")
sys.exit(0 if ok else 5)
PY
VALID=$?
echo "--- arm validity exit=$VALID (0 = arms really differ in the injected prompt)"
[ "$VALID" -ne 0 ] && echo "!!! A/B INVALID: both arms were served the same prompt — no metric below is meaningful"

# --- 5. verification + report -------------------------------------------------
cd "$ROOT" || exit 1
python3 verify_ab.py > "$RES/verify.txt" 2>&1
"$VPY" analyze_ab.py > "$RES/ab_report.md" 2>&1
echo "--- verify: $RES/verify.txt ; report: $RES/ab_report.md"
echo "=================== run_ab done $(date -u +%FT%TZ) ==================="
