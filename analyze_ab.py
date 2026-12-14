#!/usr/bin/env python3
"""Analyse the meta-cognitive-planner A/B from transcripts + state.db.

Writes a markdown report to stdout. Ground truth for injection is the persisted
system prompt in state.db, not the agent's own claims.
"""
import json
import os
import sqlite3
import sys

ROOT = r"C:/Users/ASUS TUF/ab3d"
RES = os.path.join(ROOT, "results")
DB = r"C:/Users/ASUS TUF/AppData/Local/hermes/state.db"
BLOCK = "Meta-cognitive planner"
NEEDED = {"cli.py", "mesh/bevel.py", "mesh/primitives.py", "mesh/mesh.py", "docs/geometry.md"}


def load_events(arm):
    p = os.path.join(ROOT, f"case_{arm}", f"arm{arm}.jsonl")
    if not os.path.exists(p):
        return []
    out = []
    for line in open(p, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except Exception:
            pass
    return out


def stamp(name):
    p = os.path.join(RES, name)
    try:
        return float(open(p).read().strip())
    except Exception:
        return None


def session_for(start, end):
    """The session that ran between start/end, matched by tool_call_count."""
    if not start or not end:
        return None
    try:
        c = sqlite3.connect(DB)
        rows = list(c.execute(
            "select id, system_prompt_hash, tool_call_count, input_tokens, output_tokens,"
            " cache_read_tokens, source from sessions where started_at > ? and started_at < ?"
            " order by tool_call_count desc", (start - 5, end + 5)))
    except Exception:
        return None
    for r in rows:
        if r[2] and r[2] > 0:
            prompt = ""
            if r[1]:
                got = c.execute("select prompt from system_prompts where hash=?", (r[1],)).fetchone()
                prompt = got[0] if got else ""
            return {"id": r[0], "tools": r[2], "in": r[3], "out": r[4], "cache": r[5],
                    "source": r[6], "prompt": prompt}
    return None


def arm_metrics(arm):
    ev = load_events(arm)
    uses = [e for e in ev if e.get("type") == "tool_use"]
    res = [e for e in ev if e.get("type") == "tool_result"]
    reads = [(u["input"].get("path") or "") for u in uses if u.get("name") == "read_file"]
    junk = [p for p in reads if os.path.basename(p) not in {os.path.basename(n) for n in NEEDED}]
    mix = {}
    for u in uses:
        mix[u["name"]] = mix.get(u["name"], 0) + 1
    # first edit index and spec-read position
    first_edit = next((i for i, u in enumerate(uses)
                       if u.get("name") in ("write_file", "patch")
                       and str(u["input"].get("path", "")).endswith(".py")), None)
    spec_pos = next((i for i, u in enumerate(uses)
                     if u.get("name") == "read_file"
                     and "geometry.md" in str(u["input"].get("path", ""))), None)
    # did an official suite run happen AFTER the last .py edit?
    last_edit = None
    for i, u in enumerate(uses):
        if u.get("name") in ("write_file", "patch") and str(u["input"].get("path", "")).endswith(".py"):
            last_edit = i
    suite_after = False
    if last_edit is not None:
        for u in uses[last_edit + 1:]:
            cmd = str((u.get("input") or {}).get("command", ""))
            if "unittest" in cmd or "run_tests" in cmd:
                suite_after = True
                break
    acceptance_after = False
    if last_edit is not None:
        for u in uses[last_edit + 1:]:
            cmd = str((u.get("input") or {}).get("command", ""))
            if "--chamfer" in cmd:
                acceptance_after = True
                break
    return {
        "calls": len(uses), "reads": len(reads), "needed": len(reads) - len(junk),
        "junk": len(junk), "junk_list": junk, "mix": mix,
        "bytes": sum(len(str(r.get("output") or "")) for r in res),
        "first_edit": first_edit, "spec_pos": spec_pos,
        "suite_after_last_edit": suite_after,
        "acceptance_after_last_edit": acceptance_after,
        "probes": sum(1 for u in uses if "scratch" in str((u.get("input") or {}).get("path", ""))),
    }


def main():
    rows = {}
    for arm in ("A", "B"):
        start, end = stamp(f"arm{arm}.start"), stamp(f"arm{arm}.end")
        s = session_for(start, end)
        m = arm_metrics(arm)
        m["session"] = s
        rows[arm] = m

    print("# Meta-cognitive planner — A/B report\n")
    print(f"fixture: `{ROOT}` (21 files, 15-test baseline green, chamfer left unimplemented)\n")
    print("## Injection proof (from state.db `system_prompts`, not from the agent's words)\n")
    for arm, want in (("A", False), ("B", True)):
        s = rows[arm]["session"]
        if not s:
            print(f"- arm {arm}: **no session found** (run may not have completed)")
            continue
        has = BLOCK in s["prompt"]
        ok = "OK" if has == want else "MISMATCH"
        print(f"- arm {arm}: prompt {len(s['prompt'])} chars, block present = {has} "
              f"(expected {want}) -> {ok}; session `{s['id'][-12:]}`, source={s['source']}")
    print()
    print("## Behaviour\n")
    hdr = ["metric", "A (block OFF)", "B (block ON)"]
    def line(label, key, fmt=str):
        print(f"| {label} | {fmt(rows['A'].get(key))} | {fmt(rows['B'].get(key))} |")
    print(f"| {'metric'} | {'A (OFF)'} | {'B (ON)'} |")
    print("|---|---|---|")
    line("tool calls", "calls")
    line("read_file calls", "reads")
    line("of which needed files", "needed")
    line("of which unnecessary", "junk")
    line("spec read at step", "spec_pos")
    line("first .py edit at step", "first_edit")
    line("official suite re-run after last edit", "suite_after_last_edit")
    line("acceptance cmd re-run after last edit", "acceptance_after_last_edit")
    line("scratch probe files written", "probes")
    line("tool-result bytes read", "bytes")
    print()
    print("## Tokens (state.db `sessions`)\n")
    print("| arm | input | output | cache-read | total billed-ish |")
    print("|---|---|---|---|---|")
    for arm in ("A", "B"):
        s = rows[arm]["session"]
        if not s:
            print(f"| {arm} | - | - | - | - |")
            continue
        tot = (s["in"] or 0) + (s["out"] or 0)
        print(f"| {arm} | {s['in']} | {s['out']} | {s['cache']} | {tot} |")
    print()
    print("## Tool mix\n")
    for arm in ("A", "B"):
        print(f"- arm {arm}: {rows[arm]['mix']}")
    print()
    print("## Unnecessary reads\n")
    for arm in ("A", "B"):
        print(f"- arm {arm}: " + (", ".join(os.path.basename(p) for p in rows[arm]["junk_list"]) or "none"))
    print()
    print("## Correctness (independent of the repo's own checks — see results/verify.txt)\n")


if __name__ == "__main__":
    main()
