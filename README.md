# freightline

A P8 Build project.

- `p8 board` lists the cards. `p8 claim <card> --agent <you>` takes one and prints what it says: what to do, its rule and what closes it.
- `.p8/schematic.json` is the source: modules, arrows and the cards on the board.
- `.p8/skills/` holds the rules agents follow.
- `freightline/<module>/interface.py` is a contract. `freightline/<module>/_impl/` is what one agent builds.
- A built module owns `freightline/<module>/_impl/` and `tests/<module>/`, and nothing else. A card names the modules it works on.
- Every `interface.py` and every `test_contract.py` belongs to the module `contracts`, so a builder cannot change its own contract.

Order of work: fill in the contracts and the arrows, write the fakes, then let agents claim cards.
