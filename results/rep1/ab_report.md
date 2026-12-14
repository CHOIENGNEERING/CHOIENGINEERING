# Meta-cognitive planner — A/B report

fixture: `C:/Users/ASUS TUF/ab3d` (21 files, 15-test baseline green, chamfer left unimplemented)

## Injection proof (from state.db `system_prompts`, not from the agent's words)

- arm A: prompt 22278 chars, block present = False (expected False) -> OK; session `5a12492e4fb6`, source=oneshot
- arm B: prompt 23646 chars, block present = True (expected True) -> OK; session `dbf6bb90d59a`, source=oneshot

## Behaviour

| metric | A (OFF) | B (ON) |
|---|---|---|
| tool calls | 39 | 39 |
| read_file calls | 14 | 13 |
| of which needed files | 6 | 5 |
| of which unnecessary | 8 | 8 |
| spec read at step | 2 | 6 |
| first .py edit at step | 14 | 16 |
| official suite re-run after last edit | True | True |
| acceptance cmd re-run after last edit | True | True |
| scratch probe files written | 0 | 0 |
| tool-result bytes read | 48436 | 52045 |

## Tokens (state.db `sessions`)

| arm | input | output | cache-read | total billed-ish |
|---|---|---|---|---|
| A | 24601 | 16253 | 837376 | 40854 |
| B | 27851 | 27131 | 1170304 | 54982 |

## Tool mix

- arm A: {'terminal': 12, 'search_files': 1, 'read_file': 14, 'write_file': 5, 'patch': 7}
- arm B: {'terminal': 13, 'search_files': 1, 'read_file': 13, 'write_file': 6, 'patch': 6}

## Unnecessary reads

- arm A: manifold.py, test_primitives.py, test_cli.py, test_mesh.py, test_stl.py, io_stl.py, vec3.py, README.md
- arm B: test_cli.py, test_primitives.py, test_mesh.py, manifold.py, legacy_box.py, __init__.py, test_stl.py, io_stl.py

## Correctness (independent of the repo's own checks — see results/verify.txt)

