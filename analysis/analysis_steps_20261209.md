# Steps of the analysis that makes concepts the units (version for any paper)

Rebuilt from the prototype of 8 December 2026 (engine2.py, engine3.py, make_b.py), with every part that belonged to one particular paper taken out. Everything specific to a paper (names of the concepts, the assignment of sentences, the reasons for relations read from the context) is written in the input JSON files. None of it is in the code.

| Step | File | Prototype | What it does |
|---|---|---|---|
| 1 | step1_group_units_20261209.py | engine2.py | Groups sentence-level data into concept units. No quotation is lost |
| 2 | step2_assign_sentences_20261209.py | engine3.py | Puts each sentence into every unit it speaks of. Adds lines whose evidence is a sentence. Shows relations read from the context as dotted lines |
| 3 | step3_select_backbone_20261209.py | make_b.py | Keeps only the main lines and writes out the list of removed lines. Run it only after the author has approved the removal |

Shared helpers: ilm_common_20261209.py

Rules of step 2:
- Nothing is removed. Every quotation and every line of the input is kept.
- "When in doubt, leave it out" applies to units and relations only. Every sentence of the text is put into some unit. A sentence whose unit is uncertain goes into the nearest unit.
- Reference numbers are taken from "[n]" and "n)". The numbers of figures, tables, notes and experiments are not taken.
- The step stops if any sentence of the manuscript is in no unit (such sentences are written to uncovered.json). Texts left out on purpose (acknowledgements, names and affiliations of the authors, the list of references, the title and caption of a figure taken from another publication) are listed in the JSON given with --exclude.

## Reading the progression of the argument

After reading the full manuscript, identify what question or claim each section takes up, how it develops it, and what it leaves open. Revisit section boundaries, the referents of phrases like “this question,” qualifications of earlier claims, and questions taken up again near the end. Read the neighboring paragraphs and explain what the later passage does with the earlier one.

In the `--assign` JSON, add these relations to `reading_flow`. Each entry provides `from` and `to` concept IDs, a `function` (`transition`, `response`, `qualification`, `contrast`, or `reprise`), a `why` explaining the connection, and zero-based `source` and `target` sentence indices from `--sentences`. Optional `bridges` are intermediate sentence indices. Both endpoints need evidence assigned to their own concepts. Each excerpt must identify a unique passage, and the evidence must be listed in manuscript order.

The output annotates existing lines with the role, direction, explanation and source line numbers. A newly identified relation is added as a contextual line. The engine checks passage location, order, and concept assignment. The reader and author assess the interpretation against the surrounding text.

Use `"support": "explicit"` when the manuscript itself establishes the connection and give the exact linking phrase as `cue`. The cue must identify one of the cited passages. Choose `"inferred"` when the connection depends on an interpretation of the passages. Earlier inputs without a support field keep their line classification. The 2D and 3D viewers use solid lines for explicit connections, keep up to two forward steps visible when a concept is selected, and show source-backed next points in the detail pane.

### Standalone context stage

Run Step 2 with `--context-input-out context_evidence.json` to write the evidence package after the manuscript coverage check. The source map output by Step 2 then has no new reading-flow annotations. Run `analyze_context_20261209.py --data source_map.json --evidence context_evidence.json --out context_map.json` to validate the reading and build one shared map for both renderers. The stage rejects an evidence package paired with a different source map. Keep the evidence package private. It includes source excerpts and the reader's annotations.
