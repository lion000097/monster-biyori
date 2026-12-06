# QA: Monster Biyori integrated UI candidate

Base is exact public 1.26.111 (SHA f5696a404ac36751f1c04cfe7d3de8435c61d8f18729e3a7253bddefc370268b). Candidate standalone SHA 63dc1539f46a8bc003d58856de14273e021c9f9b4ae6200922239cf46101b69e. Assets compare byte-for-byte with base.

- broad-audit.cjs: 42 menu/help group observations across new ranch and World Tree 30. No unexpected Japanese in UI text or sampled labels / options and no runtime errors.
- detail-audit.cjs: color comparison, boss repeat goals, party filters, raid view, settings, save toasts. Only the intended bilingual language setting remained.
- stability/live.cjs: PC and 390px, live experience and morale/role, sorting, focus and unchanged portrait identity; all catalogue categories. Independent broad stability test: 15 root lists in tested 4× states.
- barn/probe.cjs: field / resting / stats / empty / swap, individual companion details, invalid training, staff and scout help; actual deposit, return and both Japanese and English search; no unexpected Japanese.
- econ/audit.cjs: actual rare visitor and special-order delivery, expedition destination, World Tree bulk upgrades/native confirm without committing an upgrade, backup confirm, filled postcard album, treasure display and request office.
- onboarding/audit.cjs: tutorial path, four help pages, World Tree/delivery ordering, empty and full Shiny Egg offer, rare material/treasure/blueprint/hatch. Only bilingual language toggles and literal personal nickname remain.
- battle-regression.cjs: actual normal battle win and late boss loss, no residual Japanese in sampled battle canvas.
- save-compat.cjs: imported/exported an actual v1.26.95 developer fixture, retained World Tree Lv30, clears, monster species, personal ranch/monster names, and locale after reload.
- These tests do not prove all exceptional branches or overlay frames, or cover text baked into artwork.
