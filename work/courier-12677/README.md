# Courier layout fix

Based on v1.26.76. `build.py` builds the two HTML editions from verified inputs; `tested.json` pins the tested output. `qa.cjs` uses five real delivery cards and verifies stable coordinates, scroll reset, no skipped cards, and save persistence, on Chromium. Build branches prepare a draft package; publish only after verification and explicit approval.
