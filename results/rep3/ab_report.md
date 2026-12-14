# Meta-cognitive planner — A/B report

fixture: `C:/Users/ASUS TUF/ab3d` (21 files, 15-test baseline green, chamfer left unimplemented)

## Injection proof (from state.db `system_prompts`, not from the agent's words)

- arm A: prompt 22278 chars, block present = False (expected False) -> OK; session `8bccd2d78ba2`, source=oneshot
- arm B: prompt 23646 chars, block present = True (expected True) -> OK; session `2a0e8f8e9249`, source=oneshot

## Behaviour

| metric | A (OFF) | B (ON) |
|---|---|---|
| tool calls | 27 | 26 |
| read_file calls | 3 | 11 |
| of which needed files | 2 | 4 |
| of which unnecessary | 1 | 7 |
| spec read at step | None | None |
| first .py edit at step | 4 | 14 |
| official suite re-run after last edit | True | True |
| acceptance cmd re-run after last edit | True | True |
| scratch probe files written | 3 | 2 |
| tool-result bytes read | 38655 | 36254 |

## Tokens (state.db `sessions`)

| arm | input | output | cache-read | total billed-ish |
|---|---|---|---|---|
| A | 28616 | 16666 | 990976 | 45282 |
| B | 29803 | 14728 | 618496 | 44531 |

## Tool mix

- arm A: {'terminal': 12, 'write_file': 7, 'read_file': 3, 'patch': 5}
- arm B: {'terminal': 9, 'read_file': 11, 'write_file': 3, 'patch': 3}

## Unnecessary reads

- arm A: check_chamfer.py
- arm B: manifold.py, test_cli.py, test_mesh.py, io_stl.py, vec3.py, test_primitives.py, test_stl.py

## Correctness (independent of the repo's own checks — see results/verify.txt)

