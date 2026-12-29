# Changelog

## 0.7.0 — Usability and compendium refinement
- Structured, categorised reference cache, detailed source records, bulk selection and search/filtering.
- Searchable kit editor with optional quality and paid outfitting/upgrade costs.
- Faction summary, grouped formation and settlement inspectors, sortable ledger and checkpoint trends.
- Human-readable event journal, daily balances, grouping/filtering, forecast deltas and report presentation.
- Optional D&D reference attachments to party/world events.
- New automated regression and UI tests; both release branch capitalisations supported.


## 0.6.1 — Archive-verified connector correction
- Resolve bestiary and spell index paths relative to their respective directories.
- Import both general items and base equipment; prefer XMM and XPHB in source pickers.
- Pin Ubuntu 24.04 and run CI on release branches without deploying them.
- Refine warcamp marker to show a tent, palisade and flag.
- No magic-variant expansion or live remote verification; no third-party compendium files bundled.

## 0.6.0 — Warcamp icon split and 5eTools connector
- New fortified warcamp icon with a small flag; existing double-tent icon retained for staging posts / camp nodes.
- Demo fixtures updated with a distinct Covenant rear warcamp, a forward staging post and a new connecting route.
- Military → References can now connect to a 5eTools-style GitHub repository or Pages URL and import selected creature, spell and item sources into the local reference library.
- Military state now validates and persists the external provider descriptor.
- Regression coverage added for repository URL normalisation and the updated demo fixture.

## 0.5.0 — Military foundation and hosted release
- Optional military layer with finite civilian recruitment, training, outfitting, physical deployment and manpower-conserving reinforcement.
- Formation composition weights, D&D reference names, equipment kits and spare-equipment penalties; commander morale/movement/power bonuses.
- Prioritised defend, reinforce, capture and siege objectives with viability checks and fallback.
- Local creature/item/spell reference index and JSON adapter; no live 5eTools service.
- GitHub Actions/Pages package, static build, PWA shell, IndexedDB-first persistence.
- Public package excludes real campaign skeleton and map; private import package retains them.
- Legacy fixtures and v0.4 behaviour remain available.
