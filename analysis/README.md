# Shared analysis for 2D and 3D

The analysis runs locally with Python 3.10 or later and the standard library. It checks reading annotations against the manuscript and writes a single JSON map shared by both views. The concepts, sentence assignments, and interpretation of the argument are supplied in JSON by a reader or produced with AI assistance and checked by the author. The scripts check evidence and assemble the map.

## Reproduce the fictional example

Download the [v1.2.0 sample ZIP](https://github.com/wintermute-HC/interactive-linked-map/releases/download/v1.2.0/Interactive_Linked_Map_v1.2.0.zip) and place it under this `analysis/` directory. From that directory run:

```sh
mkdir -p build
python3 step1_group_units_20261209.py --data example/sentence_units.json --concepts example/concepts.json --manuscript example/manuscript.txt --out build/concepts.json --sentences build/sentences.json
python3 step2_assign_sentences_20261209.py --data build/concepts.json --sentences build/sentences.json --assign example/assign.json --manuscript example/manuscript.txt --out build/source_map.json --context-input-out build/context_evidence.json --coverage-out build/coverage.json --read-out build/read.json --uncovered-out build/uncovered.json
python3 analyze_context_20261209.py --data build/source_map.json --evidence build/context_evidence.json --out build/context_map.json
python3 render_views.py --data build/context_map.json --templates Interactive_Linked_Map_v1.2.0.zip --out build/linked_map.zip
```

Expand `build/linked_map.zip` and open either HTML file offline. The example produces 24 concepts, 36 links, and 3 reading connections with checked evidence. The shared map keeps the order, role, and manuscript line ranges for these readings.

For your own manuscript, use the four input files in `example/` as a format example and follow the [analysis steps and input schema](analysis_steps_20261209.md). Treat your manuscript, assignments, intermediate evidence files, and generated HTML as private wherever appropriate. The generated HTML embeds the excerpts supplied in the map. Step 3 is optional and can remove connections. Review its proposed removals before using it.
