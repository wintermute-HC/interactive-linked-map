# Evaluation: trial outputs and scripts

© 2026 Hiroshi Chitose + Interscale Inc. All rights reserved

[日本語](README.ja.md)

This folder holds the material of the evaluation in the paper on Interactive Linked Map (Section 8): the six outputs that an external language model returned in the trials, and the scripts that count them, inject faults and check the released files. Everything here uses the fictional practice paper *Morning Light in a Small Courtyard* (`sample/`). No unpublished paper is included.

## Trial outputs (`trials/`)

The external model was ChatGPT by OpenAI, model GPT-6.2 Astra, setting “high”. It received only the instructions for the AI and the Japanese practice manuscript (`sample/manuscript.ja.txt`). The files are the model's answers as returned, unchanged.

| File | Run | Date (JST) | Instructions at the time |
|---|---|---|---|
| `run1_model_output_20261206.txt` | 1 | 6 December 2026 | Asked for the map data alone (the answer is the map data as text) |
| `run2_linked_map_20261206.html` | 2 | 6 December 2026 | Map file; before the step “Review the relations” |
| `run3_linked_map_20261206.html` | 3 | 6 December 2026 | With “Review the relations” |
| `run4_linked_map_20261206.html` | 4 | 6 December 2026 | With the rule on neighbouring sentences |
| `run5_linked_map_20261207.html` | 5 | 7 December 2026 | Two kinds of relation (v1.1.0) |
| `run6_linked_map_20261214.html` | 6 | 14 December 2026 | v1.2.1 (including the addenda of 14 December) |

Counted with `scripts/recount_trials_20261214.py`:

| Run | Units | Relations (stated + structure) | Quotations | References | Items checked | Units without a line | Units with one line |
|---|---|---|---|---|---|---|---|
| 1 | 19 | 13 (13 + 0) | 37 | 3 | 40 | 2 | 10 |
| 2 | 19 | 16 (16 + 0) | 40 | 3 | 43 | 2 | 8 |
| 3 | 19 | 18 (18 + 0) | 43 | 3 | 46 | 1 | 6 |
| 4 | 19 | 20 (20 + 0) | 46 | 3 | 49 | 0 | 6 |
| 5 | 18 | 20 (17 + 3) | 48 | 3 | 51 | 0 | 6 |
| 6 | 19 | 21 (18 + 3) | 48 | 3 | 51 | 0 | 6 |

The model did not write the record of the check in any run. For run 2, the getting-started guide records nine units with one line; counting the returned file gives eight. Checked with the builder of v1.2.1, the map of run 6 leaves the two sentences of line 3 of the manuscript in no unit, which gives two red items.

## Scripts (`scripts/`)

The scripts need Python 3.10 or later and Playwright for Python (`pip install playwright`, then `python3 -m playwright install chromium`). They run Chromium; to use an installed Google Chrome instead, set the environment variable `CHROME` to its path. Run them from the root of the repository.

| Script | What it does | Command |
|---|---|---|
| `recount_trials_20261214.py` | Counts the six trial outputs | `python3 evaluation/scripts/recount_trials_20261214.py evaluation/trials` |
| `run_builder_20261214.py` | Runs the builder's check headless on pairs of manuscript and map data and prints the red, yellow and green items | `python3 evaluation/scripts/run_builder_20261214.py builder/builder.html "sample/manuscript.ja.txt::sample/map_data.ja.json::ja"` |
| `faults_20261214.py` | Makes seventeen variants of the practice data with one fault each and checks that the builder classifies each as intended | `python3 evaluation/scripts/faults_20261214.py . builder/builder.html /tmp/faults` |
| `faults_v1.2.0_20261214.py` | The first eight faults, for the builder of release v1.2.0 (tag v1.2.0, commit 3ef6558) | `mkdir -p /tmp/v1.2.0 && git archive v1.2.0 \| tar -x -C /tmp/v1.2.0` then `python3 evaluation/scripts/faults_v1.2.0_20261214.py /tmp/v1.2.0 /tmp/v1.2.0/builder/builder.html /tmp/faults_v120` |
| `check_release_20261214.py` | Opens the 2D.html and 3D.html of a release, checks for page errors, finds every quotation in the manuscript and checks that every sentence is in some unit | Unzip `Interactive_Linked_Map_v1.2.0.zip` to a folder, then `python3 evaluation/scripts/check_release_20261214.py <folder> sample/manuscript.ja.txt analysis` |

Results on 14 December 2026: seventeen of seventeen faults as intended with the builder of commit 43a94ad; eight of eight red with the builder of v1.2.0; both released files of v1.2.0 open without page errors, with 24 units, 36 links, 3 reading connections, 99 quotations all found and none of 27 sentences outside a unit.
