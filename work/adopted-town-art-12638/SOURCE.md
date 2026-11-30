# Approved town art for 1.26.38

The four confirmed material batches are applied cumulatively to the actual web and launcher bodies from 1.26.37. No preview-only UI, state, or camera presets are used.

- a0: Greenhouse and star-free rainbow fountain.
- a1: The garden's optional lawn, with an offline fallback.
- a2: The independent play plaza, open-air gallery, lamp-only night lighting and paintable ground in the theatre.
- a3: The forest bookbindery and archive.

The launcher remains under 4 MiB. Its companion bank reconstructs the complete game byte-for-byte and is included in the ZIP for offline startup.

Local Chromium tests: four facings for each changed sprite; gallery changes with its selected exhibit; lamp bounds and no rear glow; theatre paving with four road types and restoring the original via road erase; previous World Tree growth and relocation behavior. Both browser and offline launcher entry points are covered. The package job checks the final ZIP once and verifies the draft asset matches the checked copy.
