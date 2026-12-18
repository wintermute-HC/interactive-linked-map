# Interactive Linked Map

**Interactive Linked Map is a work of conceptual art and an interactive Knowledge Graph Visualization that enters into dialogue with everyone who experiences it.**

A paper’s questions, claims, and evidence are arranged in two or three dimensions. As participants select a point and follow a connection, they can see how ideas in distant sections relate. Each participant decides where to begin and which connections to follow.

**Both the 2D and 3D demos use piano sounds.** The 2D demo offers a planar overview. The 3D demo lets participants rotate the map and approach it from different angles. In either demo, selecting a point plays notes for that point and its directly connected neighbors.

**First visit?** [Open and read the demo](#open-and-read-the-demo)

© 2026 Hiroshi Chitose + Interscale Inc. All rights reserved

[日本語](README.ja.md) · [Getting started](guide/GUIDE.md) · [Earlier 2D demo HTML](demo/legacy-2d.html) · [License](LICENSE.md) · [How to cite](#how-to-cite) · [Thanks and good wishes to the work that came before](#thanks-and-good-wishes-to-the-work-that-came-before)

**Open the current demos in your browser** [2D demo](https://wintermute-hc.github.io/interactive-linked-map/2D.html) · [3D demo](https://wintermute-hc.github.io/interactive-linked-map/3D.html)

**To make 2D and 3D maps of your own paper without writing code**, use the [browser builder](https://wintermute-hc.github.io/interactive-linked-map/builder/builder.html) and [getting-started guide](guide/GUIDE.md#start-with-the-current-2d-and-3d-edition).

**For the earlier single-file 2D workflow**, follow the [earlier 2D section](guide/GUIDE.md#earlier-single-file-2d-workflow). You give an AI two things, the [earlier 2D instructions](guide/AI_INSTRUCTIONS.md#earlier-single-file-2d-edition) and your paper. Under those instructions the AI writes out the map data and puts it into the template kept inside the instructions; the builder (`builder/builder.html`) then compares every quotation, reference, and number with the text of your manuscript and, when nothing is left to fix, builds the checked map. A map that has not passed this check says so in its left panel.

**To use the shared analysis with a new manuscript**, follow the [analysis engine and reproducible example](analysis/README.md). The engine checks the reading annotations against the source text, creates one shared map, and lets you export standalone 2D and 3D views in one ZIP.

---

## Abstract

A scholarly manuscript is written and read as a linear sequence of sections, yet its argument is not linear. A research question is supported by prior work, operationalised by a method, answered by results, qualified by limitations, and returned to in the conclusion; each of these relations crosses the section boundaries of the text. Interactive Linked Map makes that structure explicit. Each node is a unit of argument, such as a question, a concept, or a result. Line styles distinguish connections stated in the manuscript from connections read from its structure or context. Each node carries its section locations, a prose description, optional quantitative notes, and numbered references resolved against the manuscript's own bibliography. The reader navigates the argument rather than the page: selecting a node reveals its direct and second-order neighbours, filters by section reproduce the manuscript's linear order on demand, and a full-text search spans descriptions and references. The release builds standalone 2D and 3D HTML files from the same map data. Each file contains the code and data needed to draw the map. It is intended to support three stages, from drafting to publication: drafting, when the author tests whether every claim is connected to its evidence; review, when an editor or referee traces a conclusion back to its method; and dissemination, when it helps a reader who will never read the full text to grasp the shape of its argument.

**Keywords:** argument mapping; scholarly communication; manuscript authoring; peer review; graph visualisation; force-directed layout; research transparency; Knowledge Graph Visualization

---

## 1. Introduction

### 1.1 The linearity problem

The structure of the research article has been remarkably stable. The IMRaD convention (Introduction, Methods, Results, and Discussion) fixes the order in which an argument is told, and that order serves well as a reporting format. It serves less well as a means of checking an argument. A reader who wishes to verify that a stated conclusion follows from the reported results, and that those results follow from the stated method, must move back and forth through the text, holding in memory relations that the text itself never draws. The same burden falls on the author during drafting: a claim introduced in Section 1 and answered in Section 6 may lose its supporting evidence in Section 4 through revision without any visible sign.

### 1.2 Aim

Interactive Linked Map addresses this problem by giving the argument of a single manuscript an explicit, inspectable, and navigable form. Its aim is not to replace the manuscript, which remains the authoritative record, but to provide a companion view in which the units of the argument are typed and the relations that the text implies are stated and traceable.

### 1.3 Contributions

1. A **data model** for representing a manuscript's argument as typed nodes and relations stated in the manuscript or read from its structure and context, each anchored to sections and references of the manuscript (Section 3).
2. An **interaction design** that keeps the linear order of the paper available as a filter while making the non-linear structure the primary view (Section 4).
3. A **reference implementation** that is dependency-free, deterministic, offline-capable, and accessible (Section 5).
4. A **workflow** for using the map during drafting, peer review, and dissemination (Section 6).

---

## 2. Background and related work

Interactive Linked Map belongs to a long line of work that represents reasoning as a diagram.

- **Argument structure.** Toulmin's model of argument distinguished claims, data, warrants, backing, qualifiers, and rebuttals, and showed that practical reasoning is a structure rather than a chain (Toulmin, 1958). The node categories used here (question, background, concept, method, result, discussion) are a coarser, discipline-neutral counterpart suited to the research article.
- **Issue-based information systems.** IBIS represented design deliberation as a network of issues, positions, and arguments (Kunz & Rittel, 1970). Interactive Linked Map shares IBIS's premise that the relations between statements are as important as the statements themselves, but applies it to a finished argument rather than to open deliberation.
- **Concept maps.** Concept mapping represents knowledge as labelled nodes joined by relations and was developed as an aid to learning (Novak & Gowin, 1984). The present tool adopts the visual grammar of the concept map but anchors every node to a location in a specific text.
- **Graph drawing.** Node placement follows the force-directed family of methods, in which links act as springs and nodes repel one another (Fruchterman & Reingold, 1991). Initial positions follow the golden-angle spiral (Vogel, 1979), which yields an even, reproducible distribution.
- **Research objects and findability.** Treating the argument map as a first-class, machine-readable companion to a paper is consistent with the FAIR principles for scholarly data (Wilkinson et al., 2016).

What distinguishes the present work is the combination of (a) a one-to-one anchoring of every node to sections and references of a single manuscript, (b) a deterministic layout, so that the same data and the same window size always give the same map, and (c) a self-contained, offline implementation that can accompany a submission without external services.

---

## 3. Data model

In the earlier demo, a map was defined by five plain JavaScript constants. The model is deliberately small so that it can be written by hand, generated from a manuscript, or exchanged between tools.

| Constant | Type | Meaning |
|---|---|---|
| `GROUPS` | `{ key: { name, hex } }` | Node categories (for example, question, background, concept, method, result, discussion), each with a display name and colour |
| `SECTIONS` | `[ [id, title], … ]` | The manuscript's sections in reading order; `id` is the section number as printed (for example `"3.2"`) or a label such as `"Abstract"` |
| `N` | `[ node, … ]` | Units of argument (see below) |
| `L` | `[ [idA, idB], … ]` | Relations asserted by the author between two nodes (undirected) |
| `BIB` | `{ number: "formatted reference" }` | The manuscript's reference list, keyed by its own numbering |

Each node has the following fields.

| Field | Required | Meaning |
|---|---|---|
| `id` | yes | Stable identifier, unique within the map |
| `g` | yes | Category key in `GROUPS` |
| `l` | yes | Label: the claim, concept, or result stated in one line |
| `s` | yes | Section ids in `SECTIONS` where the unit appears; the first non-abstract section is shown inside the circle |
| `d` | yes | Description in prose, written in the manuscript's own terms |
| `e` | no | Sub-label (for example, the role of the node: "Research question", "Result") |
| `n` | no | Quantitative note, shown in monospace (counts, effect sizes, parameters) |
| `refs` | no | Reference numbers in `BIB` that support the node |

Node size is derived, not declared: a node's radius grows with its number of relations, so that the most connected units of the argument are visually the most prominent. This is a property of the argument as stated, not an editorial judgement.

**Integrity rules.** Every relation must join two existing nodes; every section id must exist in `SECTIONS`; every reference number must exist in `BIB`. A node without relations is permitted but is a signal, during drafting, that a statement is not yet connected to the argument.

**Map data as one object.** The template (`template/linked_map_template.html`) and the builder take the same model as a single JSON object with spelled-out names (`sections`, `nodes`, `links`, `references`), in which every node and every relation also carries a quotation from the manuscript. The format is described in `guide/AI_INSTRUCTIONS.md`.

**Relation categories in the earlier format, from v1.1.0.** There are two kinds of relation. One is a relation that the paper states by naming the two nodes together; it carries that passage as its quotation and is drawn as a solid line. The other is a relation from the structure of the paper (`"kind": "structure"`), which may join two nodes even when no sentence states them together, but only for the pairs question–method, method–result, result–discussion, result–conclusion, discussion–conclusion, and question–conclusion. It carries one sentence of each of the two nodes, is drawn as a dashed line, and is shown apart from the stated relations in the interface.

**Shared data in the new distribution.** Both editions use one analysis JSON. A reviewed relation can record the direction and role of an argument and the relevant source passage. The browser builder and getting-started guide support both workflows.

---

## 4. Interaction design

The interface consists of three layers over a full-screen map.

1. **Map.** Nodes are coloured by category and labelled with their claim and role. Links are drawn as lines (solid for relations stated in the paper, dashed for relations from the structure of the paper). In the 2D edition, drag the background to pan. In the 3D edition, drag to rotate the view.
2. **Left panel: the paper and its order.** Title, subtitle, and a short reading guide; a legend that toggles categories on and off; a row of section buttons that filters the map to the units appearing in one section, restoring the manuscript's linear order on demand; and a full-text search across labels, descriptions, quantitative notes, and references (for example, `ref 4`).
3. **Right panel: the unit and its relations.** Selecting a node opens its full description, category, section locations (each a filter in its own right), quantitative note, and the references it rests on, formatted as in the manuscript. Below these, the panel lists the nodes directly connected to it and, when the chosen depth is two or more, those two steps away. Every listed node is itself a link. The new distribution also shows the direction of reviewed, evidence-backed relations.

Selecting a node glides the view to it and dims what lies beyond the chosen depth (one to three steps). When the map is left untouched, nodes drift slightly; this idle motion signals that the map is live and stops at the first interaction, and it is disabled when the user's system requests reduced motion.

---

## 5. Implementation

- **No dependencies.** The 2D edition uses SVG. The 3D edition uses WebGL and can draw through SVG when WebGL is unavailable.
- **Determinism.** Initial positions are computed from a golden-angle spiral around each category's anchor, and the layout is iterated a fixed number of times before display. Given the same data and the same window size, the layout is the same every time, which allows a map to be cited, reviewed, and reproduced.
- **Layout.** Each iteration applies link springs (with rest length 60 + 1.05 × the sum of the radii of the two nodes), pairwise repulsion, two passes of collision avoidance, a pass that keeps each node and its label clear of the others (label widths are estimated from the text, not measured, so the result does not depend on installed fonts), and a pull toward the category's anchor, with friction and exponential cooling.
- **Offline and portable.** The 2D and 3D editions are separate, standalone HTML files distributed together in one ZIP.
- **Accessibility.** Nodes are focusable and can be selected from the keyboard (Enter or Space); controls carry accessible names; the detail panel is announced to assistive technology on change; motion respects `prefers-reduced-motion`.
- **Configuration.** An optional `MAP_OPTIONS` object sets the anchor of each category, the short text shown inside each circle, and the separator used in tooltips.

**Fields covered in testing.** We tested repeatedly with papers in environmental art, imitation learning, humanoid whole-body control, and construction robotics.

---

## Open and read the demo

The demo uses a fictional research paper in Japanese, *Morning Light in a Small Courtyard*. You can open it without creating a GitHub account or installing software.

1. [Download the demo](https://github.com/wintermute-HC/interactive-linked-map/releases/download/v1.2.0/Interactive_Linked_Map_v1.2.0.zip) and unzip it. On a Mac, double-click the ZIP. On Windows, right-click it and choose **Extract All**.
2. Open `2D.html` in the extracted folder. To see the spatial view, open `3D.html` and drag to rotate the map.
3. Choose a point that interests you. The panel on the right shows related points and excerpts from the paper. Set the depth to 2 to see one step beyond the direct connections.

### Which version is this?

| Demo | Version | What it includes |
|---|---|---|
| Earlier 2D demo | [v1.1.2, 7 December 2026](https://github.com/wintermute-HC/interactive-linked-map/blob/v1.1.2/docs/index.html) | A planar map, without piano sound or argument directions. |
| Earlier 3D demo | [3D Edition announced on 8 December 2026](https://wintermute-hc.github.io/interactive-linked-map/3D-edition.html) | A rotatable map with piano sound. It does not display the direction of the argument. |
| New distribution | [`v1.2.0`](https://github.com/wintermute-HC/interactive-linked-map/releases/tag/v1.2.0) | Standalone 2D and 3D editions built from the same analysis. Both include piano sound and show the direction and evidence behind reviewed connections in the detail panel. |

The copyright line in each HTML identifies its version and edition. Published builds use the same GitHub release tag in both HTML files and in the ZIP filename.

---

## 6. Using the Map from Drafting to Publication

| Stage | User | What the map is used for |
|---|---|---|
| Drafting | Author | Check that the research question is connected to the conclusion through method and results; find claims with no evidence and evidence that supports no claim; see which sections carry the argument and which only report |
| Co-authoring | Co-authors, supervisors | Agree on the structure of the argument before agreeing on wording |
| Peer review | Editors, referees | Trace a conclusion back to the method and data it rests on; check that every cited source is used where it is claimed to be used |
| Dissemination | Readers, students, the public | Grasp the shape of the argument and return to passages of interest |
| Presentation | Author | Present the paper as a navigable structure rather than as a sequence of slides |

---

## 7. Limitations

The lines on the map show connections between points in the paper. Solid lines mark connections stated in the text. Dashed lines mark connections read from the paper’s structure or context.

Where the direction of the argument can be grounded in the text, the detail panel explains it. For example, an experimental condition can qualify a claim made in the abstract. A reader may move from the abstract to that condition to check the evidence.

The builder (`builder/builder.html`) checks quotations against the manuscript. For a context map it also checks the cited line ranges and the endpoint concepts. To assess an interpretation, return to the passage and its context. The layout was designed for maps ranging from around twenty units to a few hundred.

---

## 8. Files

| Path | |
|---|---|
| [Demo ZIP](https://github.com/wintermute-HC/interactive-linked-map/releases/download/v1.2.0/Interactive_Linked_Map_v1.2.0.zip) | Standalone `2D.html` and `3D.html` files for the same fictional paper |
| [`analysis/`](analysis/README.md) | Shared context analysis, evidence checks, offline 2D/3D exporter, and fictional example |
| [`evaluation/`](evaluation/README.md) | Outputs of the six trials with an external language model, and the scripts of the evaluation (added 14 December 2026) |
| `src/interactive-linked-map.js` | Earlier layout engine (English comments) |
| `src/interactive-linked-map.ja.js` | Earlier layout engine (Japanese comments) |
| `demo/index.html`, `demo/2D.html`, `demo/3D.html` | Demo landing page and standalone 2D and 3D maps of a fictional paper |
| `docs/` | GitHub Pages copies of the current demos and browser builder |
| [`template/`](template/README.md) | Current and earlier HTML templates |
| `builder/builder.html` | The builder: checks map data against the text of a manuscript and builds the map file. Runs in the browser; sends nothing and uses no AI |
| `guide/GUIDE.md`, `guide/GUIDE.ja.md` | Getting-started guide for researchers who do not write programs |
| `guide/AI_INSTRUCTIONS.md`, `guide/AI_INSTRUCTIONS.ja.md` | Instructions to give to an AI together with a manuscript. Each file also contains the format of the map data and, at its end, a copy of the template |
| `sample/` | A fictional manuscript and its map data, in English and Japanese, for practice |
| `LICENSE.md` | PolyForm Noncommercial License 1.0.0 |
| `COPYRIGHT` | Copyright and licensing notice |
| `CITATION.cff` | Citation metadata |

**Using the engine.** The page defines `GROUPS`, `N`, `links` (`{source, target}` ids), `byId`, and the optional `MAP_OPTIONS` before loading the engine, and `select(id)`, `selected`, `section`, and `render()` before the first user event. The engine provides `nodeEls`, `linkEls`, `layoutStep()`, `drawPositions()`, `setView()`, `glideView()`, `view`, and `toggle()`. See `demo/legacy-2d.html` for an example of the earlier layout.

---

## 9. License

- **Noncommercial use** is free under the [PolyForm Noncommercial License 1.0.0](LICENSE.md). This covers personal research, study, and hobby projects, and use by educational institutions, public research organisations, charities, and government institutions.
- **Commercial use** is not covered by that license and requires a separate, paid license. Contact: contact@interscale-inc.com

See also [COPYRIGHT](COPYRIGHT).

---

## 10. How this software was made

This software was developed as a work of art. Its author is a sculptor, and made it as a piece of interactive art.

Interactive art begins to speak only when a viewer takes part. What the work leaves open, the viewer supplies and completes. The work is a Knowledge Graph Visualization that can be experienced in 2D and 3D. A paper appears closed, as a text of sections set in order. Yet its argument takes shape only when a reader traces it. Selecting a node, following a line, and returning to the original sentence were designed as acts of viewing.

“Correctness” therefore has two meanings here. One is scholarly: the map must not depart from the sentences of the paper by a single character. The other belongs to the work: the layout appears in the same form every time, and sways quietly while it waits to be touched. The builder locates quotations in the manuscript. Authors and readers assess the interpretation, and the layout computation determines the work’s arrangement.

This software was written by AI to the design and under the direction of Hiroshi Chitose.

- **Engine and demo.** The original version was written by Claude Opus 5.5 (Anthropic). Later changes (the label-clearance pass in the layout and the change for assistive technology) were written by Claude Fable 5.2 (Anthropic).
- **Builder, map template, instructions for the AI, getting-started guide, and practice manuscripts and data.** Written by Claude Fable 5.2 (Anthropic).
- **Three-dimensional edition with piano sound.** The three-dimensional layout and the program of the piano sound were written by Claude Fable 5.2 (Anthropic). The piano sound is synthesized by calculation inside the browser. No recording and no third-party material is used.

The [getting-started guide](guide/GUIDE.md) records the checks for the earlier edition. For v1.2.0, checks cover shared data in 2D and 3D, ZIP extraction, and script syntax.

---

## 11. Survey of prior work, made after the program was written (as a matter of scholarly courtesy)

This software was designed and released (6 December 2026) without a survey of earlier research and tools. On the day after release (7 December 2026), earlier work with similar functions was surveyed. The result is recorded here, to pay due respect to what came first and to let readers judge the position of this software for themselves.

**Method and limits.** This is a one-day survey by web search and by reading papers and public pages. It is not a systematic literature review, and omissions are possible. The latest features of commercial products, and tools in Japanese, were not adequately covered. This software therefore makes no claim to be the first. All the links listed were confirmed to open on 7 December 2026. If you know of work that should be listed here, please write to contact@interscale-inc.com.

### 11.1 What was compared

The functions of this software were divided into five.

- A: It renders the argument of a single paper as a map of nodes and links.
- B: An AI makes the map from the paper.
- C: Nodes and links carry quotations copied from the paper as they stand.
- D: Those quotations are checked against the manuscript by a mechanism that uses no AI. A checked map cannot be made unless the check is passed.
- E: The map is delivered as a single file that opens without a network connection. An author who does not write code can use it with only the instructions and the paper.

Within the range surveyed, there is earlier work for each of A to E. Nothing was found that has all five.

**Addendum (14 December 2026).** A sixth function was added to the comparison.

- F: Selecting a unit of the argument map plays sound derived from the paper itself: pitch follows the order of the paper, and the connected units follow as an arpeggio. The sound is synthesized in the browser, with no recording.

Sound has been attached to node-link diagrams before (see (11) below). None of the works on the argument of papers in (1) to (10) was found to have function F. This addendum rests on a search of about one hour on 14 December 2026; it is not a systematic review.

### 11.2 Earlier work

**(1) Representing scholarly claims as a network.**
- ScholOnto / ClaiMaker (Buckingham Shum, Motta, Domingue, and colleagues, The Open University, from 1999). Researchers state the claims of papers and connect claims by meaningful relations. This is the oldest direct ancestor of function A. https://research-archive.stem.open.ac.uk/scholonto
- Micropublications (Clark, Ciccarese, & Goble, 2014). A data model for the claims, evidence, and arguments of scientific papers. https://doi.org/10.1186/2041-1480-5-28
- The Open Research Knowledge Graph (Jaradeh et al., 2019) and SciKGTeX (Bless, Baimuratov, & Karras, 2023). They structure the contribution of a paper by properties such as research problem, method, and result. With SciKGTeX the author marks up his or her own manuscript. https://arxiv.org/abs/1901.10816 , https://arxiv.org/abs/2304.05327
- Discourse graphs (Chan et al.). With questions, claims, and evidence as units, they synthesise findings across many papers. https://arxiv.org/abs/2407.20666

**(2) Tools for drawing argument maps.**
- Argdown, Rationale, Kialo, DebateGraph, OVA, and others. A person maps arguments in general by hand. https://github.com/argdown/argdown

**(3) Research on extracting the argument of a paper by machine.**
- An argument-annotated corpus of scientific publications (Lauscher, Glavaš, & Ponzetto, 2018). https://aclanthology.org/W18-5206/
- Full-text argumentation mining on scientific publications (Binder, Verma, & Hennig, 2022). https://arxiv.org/abs/2210.13084
- VIANA (Sperrle et al., 2019). Annotation of argumentation, moving between the text and a graph. https://arxiv.org/abs/1907.12413

**(4) Augmenting the interface for reading papers.**
- The Semantic Reader Project (Lo et al., 2023). Interactive reading aids laid over the PDF of a paper. https://arxiv.org/abs/2303.14334

**(5) Turning the output of a language model, or source documents, into an interactive diagram.**
- Graphologue (Jiang, Rayan, Dow, & Xia, 2023). It converts the answers of a language model into node-link diagrams. https://arxiv.org/abs/2305.11473
- Mind Maps in NotebookLM (Google, 2025; NotebookLM was renamed Gemini Notebook on 16 July 2026). The topics of the sources as a branching diagram. https://support.google.com/notebooklm/answer/16212283

**(6) Making a graph of the argument of a single paper with a language model.** Closest to functions A, B, and C.
- GraphMind (da Silva, Yan, Gui, & He, 2025). Claims, methods, and experiments are the units; selecting a node shows the passages taken from the paper. https://arxiv.org/abs/2510.15706
- Paper Circle (Kumar, Chadha, Khan, Khan, & Cholakkal, 2026). It turns a single paper into a knowledge graph traceable to its source. Verification consists of an automatic measure of the coverage of figures, tables, and sections, and review by a person. https://arxiv.org/abs/2604.06170
- Teo et al. (2026), “Beyond Imitation”. To build reference data for evaluating support of peer review, it makes graphs in which units such as claims and evidence carry quotations from the paper. https://arxiv.org/abs/2610.11087
- GroundWork (Vink, Kim, Behrisch, Coscia, & Chang, 2026). A person and a language model share an argument graph in Toulmin's form. The language model only proposes; a person decides. https://arxiv.org/abs/2611.09840

**(7) A tool with which a person makes the argument map of a paper by hand.**
- Article Constructor (Sam Tsinman; first commit 3 December 2026). It shows a single paper as a map of its claims, the evidence, which claims rest on which, and the gaps. A reader or a reviewer makes the cards and draws the arrows by hand. It was released three days before this software, and its purpose is the closest. https://github.com/optimist1938/article-constructor

**(8) Checking quotations by machine.** Earlier work for function D.
- Menick et al. (2022), “Teaching language models to support answers with verified quotes”. It set out a division of labour: a machine confirms that a quotation is verbatim from the source, and a person judges whether the quotation supports the answer. The division in this software — the builder checks, the author reviews — rests on the same idea. https://arxiv.org/abs/2203.11147
- Deterministic Quoting (Yeung, 2024). A technique that shows sentences from the source as they stand, without passing them through a language model. https://mattyyeung.github.io/deterministic-quoting
- LangExtract (Google, 2025). It ties each extracted item to its character position in the source and lets one review them in a single HTML file. https://github.com/google/langextract
- Citations (Anthropic, 2025). The grounds of an answer are given as positions in the documents supplied. https://platform.claude.com/docs/en/build-with-claude/citations
- Bąba & Chudziak (2026). They argue that the verification of argument graphs made by language models should begin with exact checks by machine. https://arxiv.org/abs/2610.27361

**(9) Remaking a paper automatically into another form of presentation.**
- Paper2Poster (Pang et al., 2025), Paper2Web (Chen et al., 2025), and PaperVoyager (2026). They make posters or interactive web pages from a paper. Showing the structure of the argument is not their aim. https://arxiv.org/abs/2505.21497 , https://arxiv.org/abs/2510.15842 , https://arxiv.org/abs/2603.22999

**(10) Visualising reading and argument in the humanities.**
- Textarium (Proff & Dörk, 2025). Annotation, abstraction, and argument joined in one interface. https://arxiv.org/abs/2509.13191

**(11) Sound for node-link diagrams and networks.** Added on 14 December 2026. Earlier work for function F, although none of it concerns the argument of a paper.
- TADA (Zhao, Nacenta, Sukhai, & Somanath, 2024). It makes node-link diagrams accessible to blind and low-vision people; nodes and links are rendered as tones, and a node with more connections sounds higher. https://arxiv.org/abs/2311.04502
- Exploring sonic parameter mapping for network data structures (Hansen, Baltaxe-Admony, Kurniawan, & Forbes, ICAD 2019). Sound representations that support tasks on networks, such as counting elements and identifying connections between nodes. https://repository.gatech.edu/entities/publication/acb920e0-fa89-4448-8ebd-e5c9bca07c75
- US Patent 11,460,973 B1 (SAS Institute Inc., 2022), “User interfaces for converting node-link data into audio outputs”. When a node of a node-link diagram is touched, a sound indicates an attribute of that node. https://patentimages.storage.googleapis.com/22/52/c7/cf5f360a9b01d8/US11460973.pdf
- Sonigraph (2025), a plugin for Obsidian. It plays the graph of a collection of notes as orchestral music, started with a play button rather than by selecting a node. Its repository (https://github.com/banisterious/obsidian-sonigraph) returned “Page not found” on 14 December 2026; it is described here from an index record. https://awesome.ecosyste.ms/projects/github.com%2Fbanisterious%2Fobsidian-sonigraph

### 11.3 The position of this software

- **What it has in common with its predecessors (continuities with earlier work).** Dividing the argument of a paper into units and relations and drawing them (1, 2, 6, 7). Having a language model take units and relations out of a paper (6). Checking quotations by machine and leaving the judgement of meaning to a person (8).
- **What was not found elsewhere, within the range surveyed.** For an argument map made by a language model, checking every description, quotation, number, reference, and relation quotation character for character against the manuscript by a mechanism that uses no AI, so that a checked map cannot be made unless the check is passed; and delivering the whole in a form that an author who does not write code can use with a file that opens offline and with only two things, the instructions and the paper.
- **Limitations at the time of the survey, 7 December 2026.** The initial edition did not display the roles or directions of relations. The new distribution shows reviewed directions in the detail panel. It cannot span several papers. The quality of the relations a language model makes cannot be guaranteed by the tool and depends on the author's review (see “7. Limitations”). No user study has been carried out.
- **Addendum (14 December 2026): function F.** Sound attached to node-link diagrams has precedents (11). Within the range searched, an argument map of a paper that plays sound derived from the paper itself, with pitch following the order of the paper and the connected units following as an arpeggio, was not found elsewhere.

Thanks and good wishes to the work that came before are recorded at the end of this document.

---

## How to cite

> Chitose, H. (2026). *Interactive Linked Map* (Version 1.2.2) [Computer software]. Interscale Inc. https://doi.org/10.5281/zenodo.25368400

Machine-readable citation metadata is provided in [`CITATION.cff`](CITATION.cff).

---

## References

- Fruchterman, T. M. J., & Reingold, E. M. (1991). Graph drawing by force-directed placement. *Software: Practice and Experience, 21*(11), 1129–1164. https://doi.org/10.1002/spe.4380211102
- Kunz, W., & Rittel, H. W. J. (1970). *Issues as elements of information systems* (Working Paper No. 131). Institute of Urban and Regional Development, University of California, Berkeley.
- Novak, J. D., & Gowin, D. B. (1984). *Learning how to learn*. Cambridge University Press.
- Toulmin, S. E. (1958). *The uses of argument*. Cambridge University Press.
- Vogel, H. (1979). A better way to construct the sunflower head. *Mathematical Biosciences, 44*(3–4), 179–189. https://doi.org/10.1016/0025-5564(79)90080-4
- Wilkinson, M. D., Dumontier, M., Aalbersberg, I. J., et al. (2016). The FAIR Guiding Principles for scientific data management and stewardship. *Scientific Data, 3*, 160018. https://doi.org/10.1038/sdata.2016.18

---

## Addendum, 2026-12-08 (historical note)

### A three-dimensional edition with piano sound has been added
- [English demo](https://wintermute-hc.github.io/interactive-linked-map/3D-edition.html), [Japanese demo](https://wintermute-hc.github.io/interactive-linked-map/3D-edition.ja.html).
- The map is laid out in three-dimensional space. Dragging turns the space.
- Touching a node plays a piano note. The sound is calculated inside the browser. No recording and no third-party material is used.
- Pitch follows the order of the paper. The selected node sounds first; the nodes connected to it follow as an arpeggio.
- There is a volume slider and a sound on/off button.
- Each file is self-contained and runs offline.

### Prototype work not included in the 3D edition on 8 December 2026
At the time, the author checked the following two points by mapping one of his papers.
- **The unit of analysis changes from the sentence to the concept.** When every sentence became a node, there were too many nodes (111) for either the presenter or the reader to grasp. When concepts became the nodes, with every sentence of the text kept inside a node, there were 51.
- **An approval button for the check against the manuscript.** A button is added to the notice "Not yet checked against the manuscript", so that the presenter can approve it.

---

## Thanks and good wishes to the work that came before

Every piece of work listed in Section 11 is an attempt to make visible the shape of the argument that lies beneath the continuous text of a paper. From ScholOnto a quarter of a century ago to the tools that have appeared in the last few months, each has its own way of posing the question and its own ingenuity in answering it. The more I read, the more I learned.

This software was made without knowing of them. That it arrived at the same place nonetheless is, I believe, because the question is one that many people find worth solving. To those who opened the way, I offer my sincere respect.

And to those who are working on the same question now: our methods differ, but what we aim at is close. I hope that each other's work will carry each of us further. If anything in this software is of use to you, please use it, within the terms of its license.

Hiroshi Chitose

---

## Dedication

To the memory of my late friend, Professor Hajime Takeuchi of Nagoya University of the Arts.

In Paris around 2000, Hajime and I were often in each other's homes. Over chicken kebabs at an Indian restaurant, we would talk about interactive art. Does a work begin to speak only when the viewer becomes involved? How does the viewer complete what the work has left open? Those questions still lie at the root of this software. Without him, it might never have been conceived.

Hiroshi Chitose

---

© 2026 Hiroshi Chitose + Interscale Inc. All rights reserved
