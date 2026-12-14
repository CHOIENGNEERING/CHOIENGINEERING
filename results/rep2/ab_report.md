# Meta-cognitive planner — A/B report

fixture: `C:/Users/ASUS TUF/ab3d` (21 files, 15-test baseline green, chamfer left unimplemented)

## Injection proof (from state.db `system_prompts`, not from the agent's words)

- arm A: prompt 22278 chars, block present = False (expected False) -> OK; session `a4fa55776634`, source=oneshot
- arm B: prompt 23646 chars, block present = True (expected True) -> OK; session `53ac87c6c37a`, source=oneshot

## Behaviour

| metric | A (OFF) | B (ON) |
|---|---|---|
| tool calls | 33 | 18 |
| read_file calls | 7 | 1 |
| of which needed files | 6 | 1 |
| of which unnecessary | 1 | 0 |
| spec read at step | None | None |
| first .py edit at step | 9 | 6 |
| official suite re-run after last edit | True | True |
| acceptance cmd re-run after last edit | True | True |
| scratch probe files written | 3 | 0 |
| tool-result bytes read | 46425 | 31757 |

## Tokens (state.db `sessions`)

| arm | input | output | cache-read | total billed-ish |
|---|---|---|---|---|
| A | 32088 | 15087 | 904704 | 47175 |
| B | 22752 | 12786 | 466560 | 35538 |

## Tool mix

- arm A: {'terminal': 15, 'read_file': 7, 'write_file': 6, 'patch': 5}
- arm B: {'terminal': 11, 'search_files': 1, 'write_file': 3, 'read_file': 1, 'patch': 2}

## Unnecessary reads

- arm A: manifold.py
- arm B: none

## Correctness (independent of the repo's own checks — see results/verify.txt)

