## Work order and decision

Link a public request and explain which asset was reused or added. Use only public sources and synthetic evidence. Keep internal comparisons, tenant identifiers and logs out of this repository.

## Checks

- [ ] Verify grain, tie-breaking, exact rows and rejection before writes.
- [ ] Compare both passes and link the synthetic evidence
- [ ] Record which Fabric checks were performed and which remain
- [ ] For a new Silver entity, register it once in shared ENTITIES after its dependencies. Verify SQL, loader, fixtures and packaging agree.
- [ ] For a changed source, investigate removals and retargeting with `python -I -B tools/shortcut_diff.py BASE_FILE PROPOSED_FILE`.
- [ ] Check a new input and a prior target row. Identify who approved any deletion, key migration, identity change or parity tolerance.
- [ ] Record the result of `python -m unittest -v`, `python demo.py` and `python build.py` when applicable.
