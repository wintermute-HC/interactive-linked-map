# Getting started — Interactive Linked Map

© 2026 Hiroshi Chitose + Interscale Inc. All rights reserved

[日本語](GUIDE.ja.md) · [Instructions for the AI](AI_INSTRUCTIONS.md) · [README](../README.md)

## Start with the current 2D and 3D edition

1. Try the [2D demo](https://wintermute-hc.github.io/interactive-linked-map/2D.html) or the [3D demo](https://wintermute-hc.github.io/interactive-linked-map/3D.html). Click a node to follow the links and read the source passages. Both have piano sound and volume controls.
2. To use your own paper without writing code, prepare a UTF-8 copy of the manuscript and a context-map JSON. The [AI instructions](AI_INSTRUCTIONS.md#current-2d-and-3d-edition) describe that JSON. Send a manuscript to an AI service only if you have permission to share it there.
3. Open the [browser builder](https://wintermute-hc.github.io/interactive-linked-map/builder/builder.html). Load or paste the exact manuscript and its context-map JSON. Click **Check**. Fix the red items and review the yellow items and the reading explanations against the text.
4. Click **Save 2D & 3D ZIP**, unzip it, and open either HTML file. Both contain the excerpts from your own manuscript. Share them within the scope you intend.

The builder runs locally in the browser, including when opened from the [downloaded source ZIP](https://github.com/wintermute-HC/interactive-linked-map/archive/refs/heads/main.zip). Extract the ZIP and keep all files in its `builder/` folder together. It checks the supplied evidence; the [Python analysis workflow](../analysis/README.md) also checks coverage against the manuscript and produces the shared context map from annotated inputs.

**To try the builder first**, use [the fictional manuscript](../analysis/example/manuscript.txt) and [its context map](../sample/context_map.ja.json).

## Earlier single-file 2D workflow

The sections below describe the earlier 2D workflow. The same builder still accepts the earlier format and exports a single 2D HTML.

This guide is for researchers who do not write programs. It shows how to use Interactive Linked Map to create a 2D Knowledge Graph Visualization of your own paper.

---

## The whole process

A map is made in three moves.

1. **An AI makes a map from your paper.** (You give it the instructions and your paper; it returns a map file.)
2. **The builder checks that map against the paper.** (A mechanical check that the AI has added nothing that is not in the paper.)
3. **You, the author, review it and receive the checked map.**

An AI is convenient, but it sometimes adds things that are not in the paper. This tool is meant to show only what the author has stated, so that would defeat its purpose. The map made by the AI is therefore never used as it is: it always passes the check in step 2 and the review in step 3.

- A map as the AI made it says “Not yet checked against the manuscript” in its left panel.
- When the check shows nothing that must be fixed, the builder builds the map again, and the line changes to “Quotes checked against the manuscript: N”.
- **Show other people only the checked map.**

## What you need

- A computer (Mac or Windows) and a browser (Chrome, Edge, Safari, and so on)
- A conversational AI that accepts files or long text
- The text of your paper, including the reference list

Nothing needs to be installed. A network connection is needed only to download the files and to use the AI.

---

## 1. Download

1. Click the following link. Everything arrives as one zip file. You do not need to operate the GitHub pages.

   https://github.com/wintermute-HC/interactive-linked-map/archive/refs/heads/main.zip

2. Open (unzip) the downloaded file by double-clicking it. A folder named “interactive-linked-map-main” appears.
3. Put the folder somewhere easy to find.

You will use these items in the folder.

| Path | What it is |
|---|---|
| `guide/AI_INSTRUCTIONS.md` | Instructions for the AI. **Give this one file to the AI together with your paper.** The program of the map (the template) is kept inside it |
| `builder/builder.html` | The builder. Open it by double-clicking |
| `sample/manuscript.en.txt` | A fictional manuscript for practice |
| `sample/map_data.en.json` | Map data for practice |

## 2. Practise first (five minutes)

Before using your own paper, go through the process once with the fictional paper.

1. Open `builder/builder.html` by double-clicking. The builder appears in your browser.
2. Under “1 Manuscript text”, use the file button to choose `sample/manuscript.en.txt`.
3. Under “2 Map made by the AI”, use the file button to choose `sample/map_data.en.json` (for practice, a file of map data is used).
4. Click “Check”. It shows “Must fix: 0”.
5. Click “Build the map file”. `linked_map_checked.html` is saved.
6. Open the saved `linked_map_checked.html` by double-clicking. The map appears.

**See that the check works.** Change one number in box 2 (for example “1.8” to “2.4”) and click “Check” again. An item that must be fixed appears, and the button for building the map can no longer be pressed.

---

## 3. Make a map of your own paper

### 3.1 Prepare the manuscript

- Put the whole text of the manuscript, including the reference list, in one place.
- **Give the AI and the builder the same text.** If the versions differ, the check shows red items.
- For a Word manuscript, selecting all and copying is enough.
- Text copied from a PDF may have words broken at line ends or columns in the wrong order. The check ignores differences in spaces and line breaks, but it cannot repair missing characters or a changed order. Use the original manuscript (Word and the like) whenever you can.

### 3.2 Prepare the AI

- **Start a new conversation**, so that earlier conversations and stored material are not mixed in.
- **Turn off web search and any feature that consults outside material.** How to do this differs from product to product and changes often; check the settings of the product you use. Even where it cannot be turned off, the instructions forbid its use, and anything added will be found by the check.
- **You will be handing over an unpublished manuscript.** Confirm first that the text you give is not used to train the AI, and that the rules of your journal and your institution allow the use of AI.

### 3.3 Give the AI the two things

1. Give the AI these two things (attach the files).
   - `guide/AI_INSTRUCTIONS.md` (the instructions)
   - The text of your paper
2. Ask it as follows.

   > Following the attached instructions, make the map of the attached paper. Keep all of the “Absolute rules” in the instructions.

3. The AI returns a map file, `linked_map.html`. Save it.
4. Open the saved `linked_map.html` by double-clicking and the map appears. Its left panel says “Not yet checked against the manuscript”. **Do not show the map to anyone at this stage.**

If the AI cannot make a file (an AI without file handling), it returns the map data alone (a block that begins with `{` and ends with `}`). In that case copy the whole block and paste it into box 2 in step 3.4.

### 3.4 Check

1. Open `builder/builder.html`.
2. Put the manuscript text into box 1 (paste it or choose the file).
3. In box 2, choose the `linked_map.html` made by the AI.
4. Click “Check”.

The result is shown in three colours.

| Colour | Meaning | What to do |
|---|---|---|
| Red (must fix) | A quotation, description, number, or reference is not in the paper; the quotation for a line overlaps no sentence of either of its two units; a dashed line (a relation from the structure of the paper) does not follow its rules; or the data is malformed | Go to 3.5. The checked map cannot be built until this is 0 |
| Yellow (author to confirm) | A very short quotation, a unit connected to nothing, and the like | Read and confirm that there is no problem |
| Green | The number of quotations found in the text of the paper | — |

The check only compares characters. It ignores differences in spaces and line breaks, in full-width and half-width forms, and in the shapes of quotation marks and dashes. Anything else that differs by even one character is red.

(Addendum, 2026-12-14) The builder also makes the checks of the analysis steps (analysis/). Red: a sentence of the body that is in no unit (except the title, section headings, the list of references, and the texts listed in `excluded` in the data); a text in `excluded` that is not in the manuscript; a relation whose quotation has no words (only a heading such as “Proof” or “Theorem 2”); a relation from the structure of the paper that uses the same sentence twice; reading quotations that are not different sentences with words, that are not in manuscript order, or that appear in more than one place in the manuscript; and a manuscript text in which no sentence of the body is found. Yellow: a text listed in `excluded`; a reference number cited in a quotation but missing from the references of that unit; a unit whose lines are all minor.

### 3.5 Fix the red items

1. Click “Copy the red list”.
2. In the same conversation, ask the AI as follows and paste the list.

   > The check found that the following items do not match the text of the paper. Keeping the rules of the instructions, correct only these items. Replace each with a sentence that exists in the text of the paper character for character, or, if that is not possible, remove it and list it under omitted. Leave the other items unchanged and make the map file again.

3. Choose the new `linked_map.html` in box 2 and click “Check” again.
4. Repeat until there is no red item.

If an item is still red after two or three rounds, stop asking the AI. Delete that item yourself from the data shown in box 2, or correct it by hand.

### 3.6 Review as the author

The check tells you only whether the characters are in the paper. The following can be confirmed only by the author. **Do this before you show the map to anyone.**

- [ ] **Relations.** For each line, does the attached quotation really state the relation between the two units?
- [ ] **Dashed lines.** A dashed line is a “relation from the structure of the paper”: a line for which the paper has no sentence that states the two together (question and conclusion, method and result, and so on). Did that method really give that result, and does that result really support that conclusion, as you understand your own paper? Remove a line that does not fit, with the steps in 3.7.
- [ ] **Labels.** Does each label (the short wording by the AI) say more than the quotation, or shift its meaning?
- [ ] **Categories.** Does the sorting into question, background, concept, method, result, and discussion match your intention?
- [ ] **Omissions.** Is any claim, method, result, or limitation of the paper missing from the map?
- [ ] **Left out by the AI.** Read the list “Left out by the AI” in the result. Should anything in it be included?
- [ ] **Remarks by the AI.** Read the errors or contradictions it pointed out. Does the manuscript need correcting?

When you open the map and select a circle, the right panel lists, under “Relations as stated in the text”, the quotation for each line. Reading these is the quickest way to review the relations. Dashed lines appear below, under “Relations from the structure of the paper”, with the sentence at each end.

The list in the result of the check also shows items that read “The quotation for this relation contains a sentence of only one of the two nodes.” These are not errors, but lines to read: confirm that the quotation really states the relation to the other unit. If it does not, remove the line with the steps in 3.7.

To change something, ask the AI, or edit the data in box 2 directly, and check again.

### 3.7 Add or remove a line

The AI leaves out any line it is unsure about (rule 8 of the instructions). As a result, a line that the author knows should be there may be missing from the map. Whether to add a line is the author’s decision. The steps are as follows.

**To add a line**

1. Decide which line to add. The yellow item “This unit is connected to no other unit.” in the result of the check, and circles with few lines on the map, are the clues.
2. Open the manuscript, find the sentence that states the two together, and copy it.
   - If you cannot find such a sentence, the line cannot be added. A relation the paper does not state does not go into the map.
3. In the same conversation, ask the AI as follows. Replace the parts in quotation marks to suit your map. Copy the names of the circles exactly as they appear on the map.

   > Add the following relation to the map. For the quotation, use the sentence below character for character. Leave the other items unchanged and make the map file again.
   >
   > - “(name of one circle)” and “(name of the other circle)”
   > - Quotation: “(the sentence copied from the manuscript)”

4. Choose the new `linked_map.html` in box 2 of the builder and click “Check”. Confirm that there is no red item.
5. Open the map, select a circle on the added line, and confirm that the sentence you gave appears under “Relations as stated in the text” in the right panel.

**To add a dashed line (a relation from the structure of the paper)**

Two units that the paper does not state together in one passage (for example, the question and the conclusion) can be joined by a dashed line. Only these pairs can be joined: question and method, method and result, result and discussion, result and conclusion, discussion and conclusion, question and conclusion. Ask as follows; the rest is the same as step 4 above.

   > Add the following two to the map as a relation from the structure of the paper (a dashed line). For the quotations, use one quoted sentence of each unit. Leave the other items unchanged and make the map file again.
   >
   > - “(name of one circle)” and “(name of the other circle)”

**To remove a line**

If the review in 3.6 finds a line whose quotation does not state the relation between the two, ask as follows; the rest is the same as step 4 above.

   > Remove the following relation from the map. Leave the other items unchanged and make the map file again.
   >
   > - “(name of one circle)” and “(name of the other circle)”

**What not to ask**

Do not ask only “add more lines” or “connect more of them”. That leads the AI to make up relations that are not in the paper. The author names each line to add, together with the sentence from the manuscript.

### 3.8 Receive the checked map

1. With no red item, click “Build the map file”. `linked_map_checked.html` is saved.
2. Open it by double-clicking and look it over. The line in the left panel now reads “Quotes checked against the manuscript: N (date)”.
3. **The file to show, send, or attach to a submission is this `linked_map_checked.html`.** Do not use the `linked_map.html` as the AI made it.

The builder puts the checked data back into the original program that it carries inside itself, and builds the map from that. Even if the AI altered the program in the template, the finished map is not affected.

“Save the checked data” keeps the data alone as `map_data.json`, for later changes.

---

## 4. Use the map

The checked map, `linked_map_checked.html`, is a single self-contained file. It opens without a network connection.

- **While drafting** — check that the question is connected to the conclusion through method and results.
- **With co-authors and supervisors** — send the file and agree on the structure of the argument before the wording.
- **With a submission** — attach it as supplementary material. Check the rules of the journal.
- **In a presentation** — show the paper as a structure to walk through rather than as a row of slides.

When you revise the manuscript, build the map again. A map made from an old manuscript will disagree with the new one.

## 5. Troubleshooting

| What happened | What to do |
|---|---|
| The AI returned only text, not a map file | That AI cannot make files. Copy the whole block from `{` to `}` and paste it into box 2 of the builder |
| “The map data cannot be read” | The answer of the AI was cut off, or the wrong file was chosen. Choose the `linked_map.html` made by the AI again. If it was cut off, ask the AI to make it again |
| The map still says “Not yet checked against the manuscript” | You are looking at the file as the AI made it. Check it with the builder and use `linked_map_checked.html` |
| A great many red items | The text given to the AI and the text used for the check probably differ. Use the same text |
| Red items with text taken from a PDF | Missing characters or a changed order may be the cause. Use the original manuscript |
| The map says “This map cannot be shown because its data has a mistake” | A bracket, quotation mark, or comma was lost when the data was edited by hand. Build the file again with the builder |
| Circles run off the screen | Drag the background to move the map. Scroll to zoom |

## 6. Appendix: without an AI

Without an AI, you write the map data yourself.

1. Copy `sample/map_data.en.json` and open the copy in a plain-text editor (Notepad, TextEdit, and the like).
2. The format is described under “Form of the answer” in `guide/AI_INSTRUCTIONS.md`. Replace the content of the sample with that of your paper.
3. Choose that file in box 2 of the builder and check it. Data written by hand is checked in the same way, and copying mistakes are found.
4. When there is no red item, build the map.

## 7. What has been verified

The steps in this guide were actually tried within the following limits (6 December 2026).

- Written by: the builder, the map template, the instructions for the AI, this guide, and the practice manuscripts and data were written by an AI (Claude Fable 5.2 by Anthropic) to the design and under the direction of Hiroshi Chitose.
- The builder and the map template: tried in Chromium (the family of Chrome and Edge) with the practice manuscripts in Japanese and English — the check, the detection of red items (an altered number; an invented quotation, reference, and relation), taking the data out of a map file, building and displaying the checked map, and the fact that a file whose program or record of the check has been altered does not affect the rebuilt map.
- Not verified: the builder in Safari and Firefox.
- Trial with an AI, first run (with an earlier version of the instructions that asked for the map data alone): the instructions and the practice manuscript (Japanese) were given to an AI different from the one used to write the tools (ChatGPT by OpenAI, model GPT-6.2 Astra, setting “high”), which made the map data; its answer was then checked with the builder. Result: 19 units and 13 relations. All 40 quotations were found in the manuscript, and nothing had to be fixed (no second round). Two items were for the author to confirm (two units connected to no other unit).
- Trial with an AI, second run (with the version of the instructions before the step “Review the relations” was added): as in 3.3, only two things — the instructions and the practice manuscript (Japanese) — were given to the same AI (ChatGPT by OpenAI, model GPT-6.2 Astra, setting “high”). The AI returned the map file `linked_map.html`. Result: the program outside the marked block did not differ from the template by a single character. 19 units and 16 relations. All 43 quotations were found in the manuscript, and nothing had to be fixed (no second round). Two items were for the author to confirm (two units connected to no other unit). The AI had not written a record of the check (as rule 14 requires). From this file the builder made the checked map, and it was confirmed to open. However, two units had no line and nine had only one: the map had few lines.
- Trial with an AI, third run (with the version of the instructions to which the step “Review the relations” had been added): the same two things as in the second run were given to the same AI in a new conversation. The AI returned `linked_map.html`. Result: the program outside the marked block did not differ from the template by a single character. 19 units and 18 relations. All 46 quotations were found in the manuscript, and nothing had to be fixed (no second round). One item was for the author to confirm (one unit connected to no other unit). The units with only one line fell to six. The AI had not written a record of the check. From this file the checked map was built and confirmed to open. On the other hand, for 3 of the 18 lines the attached quotation stated only one of the two units. The check does not find this; the author removes such lines through the review in 3.6 and the steps in 3.7.
- Changes after the third run: the instructions now allow a relation between two sentences that stand next to each other, and the builder now checks that the quotation for a line overlaps a sentence of at least one of its two units. The check in the builder was tried with the practice data and with the maps from the second and third runs (a line whose quotation overlaps neither unit turns red; the maps from the second and third runs still have no red item). The practice map data was remade to follow this rule.
- Trial with an AI, fourth run (with the version of the instructions to which the rule on neighbouring sentences had been added): the same two things were given to the same AI in a new conversation. The AI returned `linked_map.html`. Result: the program outside the marked block did not differ from the template by a single character. 19 units and 20 relations. All 49 quotations were found in the manuscript; nothing had to be fixed and nothing was left for the author to confirm (no second round). No unit was left without a line. The AI had not written a record of the check. From this file the checked map was built and confirmed to open. Of the 20 lines, 18 rest on two sentences that stand next to each other, and their quotations contain a sentence of both units. The other 2 contain a sentence of only one unit and appeared in the list as lines to read. Because most lines join neighbouring sentences, the map follows the order of the text. Lines between distant passages (for example, the question and the conclusion) are added by the author with the steps in 3.7.
- Changes after the fourth run (7 December 2026, version 1.1.0): there are now two kinds of line. In addition to relations stated in the paper (solid), relations from the structure of the paper (dashed) were introduced, and the instructions, the template, the builder, and the practice data were revised. The new checks in the builder were tried with the practice data (Japanese and English) and with data into which one error at a time had been put (not exactly two quotations; a quotation not in the manuscript; a quotation that is not a sentence of the unit at that end; a pair of categories that is not allowed; a pair that already has a line; a wrong name of kind) — each turns red.
- Trial with an AI, fifth run (with the current instructions, 7 December 2026): the same two things were given to the same AI in a new conversation. The AI returned `linked_map.html`. Result: the program outside the marked block did not differ from the template by a single character. 18 units and 20 relations (17 solid, 3 dashed). All 51 quotations were found in the manuscript; nothing had to be fixed and nothing was left for the author to confirm (no second round). The three dashed lines joined a result and its interpretation, the interpretation and the conclusion, and the question and the conclusion: they kept to the backbone. The AI had not written a record of the check. From this file the checked map was built and confirmed to open.
- Not verified: trying the requests in 3.7 (adding and removing a line) with an AI.
- The code examples in the instructions (the check, taking the template out of the instructions, and putting the data into the template) were run exactly as written, to confirm that the check finds errors, that the resulting file opens as a map, and that not a single character outside the marked block changes.
- The practice map data (the two files under `sample/`) was prepared separately from this trial, when the tools were made, following the same rules.
- Not verified: a trial with an AI on a real paper of ordinary length, trials with other AIs, and a trial with an AI on an English manuscript. How well the rules are kept varies with the product and the version. **Whatever AI you use, do not skip the check in 3.4 and the review in 3.6.**

- (Addendum, 2026-12-14) Verified with version 1.2.0 (GitHub release v1.2.0, tag at 3ef6558): the builder gave no red and no yellow item for the practice manuscripts and map data (Japanese and English). Eight kinds of data with one error each (an altered number; an invented quotation, reference and relation; a structural relation with one quotation; a pair of categories that may not be joined; a relation given twice; an unknown kind) all turned red. The 2D.html and 3D.html in the release ZIP opened without errors in Google Chrome (Linux, headless), and all 99 quotations were found in the practice manuscript. On the other hand, the practice map data of version 1.2.0 (Japanese and English) leaves five sentences of the body in no unit in each language, and the builder of version 1.2.0 does not find this.
- (Addendum, 2026-12-14) Verified with the builder that adds the checks of the addendum above (version number not yet decided): the five missing sentences in each language were added to the nearest units of the practice map data. The data then gave no red item and one yellow item (the unit for the status of the sample is connected to no other unit). Seventeen kinds of data with one error each (the eight above and nine for the new checks) all turned red or yellow as intended. The fictional context map (sample/context_map.ja.json) and the map made from the example of the analysis steps (analysis/example) gave no red item.
- (Addendum, 2026-12-14) Correction to the second run above: counting the file that the AI returned gives eight units with only one line, not nine. The five files that the AI returned in the five runs, and the scripts that count them, are in evaluation/ (see evaluation/README.md).

## 8. License

- Noncommercial use (personal research and study, educational institutions, public research organisations, and so on) is free under the [PolyForm Noncommercial License 1.0.0](../LICENSE.md).
- Commercial use requires a separate, paid license. Contact: contact@interscale-inc.com
- The map data (the content made from your paper) belongs to the author of the paper.
- For how to cite, see the [README](../README.md#how-to-cite).
