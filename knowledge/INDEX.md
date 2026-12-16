---
title: Index
project:
  name: teiCrafter SZD
  repository: https://github.com/DigitalHumanitiesCraft/szd-teiCrafter
status: draft
language: en
version: 0.1
created: 2026-10-30
updated: 2026-12-16
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
method:
  name: Promptotyping
  url: https://lisa.gerda-henkel-stiftung.de/digitale_geschichte_pollin
template:
  name: Index template
  version: 0.6
  url: https://dhcraft.org/Promptotyping/templates/index.md
related: [project, specification, data, annotation, design, testing, plan, journal]
---

# Index

This knowledge base describes teiCrafter SZD, the tool of the Stefan Zweig Digital edition, in which the edition team corrects and annotates TEI beside the facsimile. It is written for the operator, the agents working in this repository and the partners of the edition. The schema version of the knowledge base is kept here once (`version` above), and the other documents inherit it.

## Documents

| Path | Function | Routing question | Updated |
|---|---|---|---|
| [project](project.md) | Charter | What is this tool, for whom, on which material, and how does it relate to the teiCrafter core? | when identity, scope or the relation to the core changes |
| [specification](specification.md) | Specification | What does the edition require and configure, which decisions shape it, and where did the general requirements go in the core? | when a requirement or decision changes |
| [data](data.md) | Material | What do the documents, the facsimile service, the registers and the GND deliver? | when a source or the encoding changes |
| [annotation](annotation.md) | Domain knowledge, editorial rules | How are persons, places, organisations and dates marked, with which references? | when an annotation rule or reference form changes |
| [design](design.md) | Design | What does the edition set in the interface of the core? | when a label, a footer link or another setting of the edition changes |
| [testing](testing.md) | Quality assurance | What do the checks of the edition cover, how are they run, and which core tests cover the rest? | when a check is added or its scope changes |
| [plan](plan.md) | Planning | What comes next after the takeover of the core, up to the acceptance and the partner trial, and how is a newer core taken over? | when a step is accepted, done or reordered |
| [journal](journal.md) | Provenance and open points | What is open, and what was decided, corrected or changed, and why? | at session start and after each coherent transition |

The action layer is [AGENTS.md](../AGENTS.md) in the repository root, which `CLAUDE.md` loads.

Since the takeover the general requirements, design and checks of the editor are those of the teiCrafter core. The [table of the takeover](specification.md#takeover-of-the-general-requirements) keeps the former requirement numbers citable, the decisions taken here before the takeover keep their records in the specification, and the rules of the edition named in general requirements stay in the edition half ([plan](plan.md#taking-over-the-core)).

## Storage zones

- `docs/` holds the application and is the GitHub Pages root, so only the application is served, never `knowledge/`, `evidence/`, `tools/` or `test/`. `docs/.nojekyll` keeps Pages from rendering Markdown.
- `docs/core/` holds the copy of the teiCrafter core with its version file, hash list, vendored libraries and TEI schema, each third-party part with its `NOTICE.md`. It is never changed here, and `docs/index.html` is its start page.
- `docs/edition/` holds the edition, `edition.js` with the files it names, the action registry `actions.json`, the registers under `register/` and the footer logo, with `NOTICE.md` files for the registers and the logo.
- `knowledge/` holds these documents.
- `docs/data/` holds the research data, the TEI files edited with the tool in one folder per collection, with their provenance in `docs/data/IMPORT.md` and their licence in `docs/data/NOTICE.md`, and the generated document index.
- `tools/` holds `take-over-core.mjs`, which replaces the core copy, the core tools `core-manifest.mjs` and `build-document-index.mjs` with the record `core-source.json` of the copied core, the Node scripts that import the working set and build the document index and the registers, the check of agent-annotated copies, the conversion of annotated copies into proposal files, the Python builder of the offline return, and under `tools/trial-run/` the scripts and guide of the local trial run, whose sandbox lies in the ignored folder `trial-run/`.
- `evidence/` holds the frozen results of the agent runs and of the reviews, each folder with a checksum manifest, see `evidence/README.md`.
- `test/` holds the checks of the edition, in Node, in Chromium with stand-ins for GAMS and lobid-gnd, and the Python return tests.

## Reading paths

- Session start: INDEX, then [journal](journal.md#open), then [plan](plan.md), then the document for the task.
- Taking over a newer core: [plan](plan.md#taking-over-a-newer-core), then [testing](testing.md#how-to-run).
- Changing what the edition configures: [specification](specification.md#what-the-edition-configures), then [annotation](annotation.md), then [data](data.md), then `docs/edition/edition.js` and `docs/edition/actions.json`.
- Editorial work on letters: [annotation](annotation.md), then [plan](plan.md#editorial-work-of-the-szd-team), then the review records under `evidence/`.

## Convention

This knowledge base follows the [convention for Promptotyping Documents](https://dhcraft.org/Promptotyping/templates/convention.md), which explains the naming contract, the frontmatter schema and the routing heuristic. The schema version is kept in the frontmatter of this index. The proposal file format named in [data](data.md#proposal-files) carries a version of its own.

## Terms

Terms owned by one document are defined there: the action registry (ADR-013), the agentic layer (ADR-015), the collections (ADR-009), the document index and the working set ([data](data.md#sources)), proposal files and review logs ([data](data.md#proposal-files)), the person index (ADR-007), the schema list (ADR-014), the edition module `docs/edition/edition.js`, formerly the source configuration (ADR-002), and the text view (ADR-012), all in [specification](specification.md) unless named otherwise.

### Edition

The material of one edition together with what configures the editor for it, namely its edition module, action registry, registers, data and annotation rules. The Stefan Zweig Digital edition is the first edition on the teiCrafter core.

### GAMS

Geisteswissenschaftliches Asset Management System of the University of Graz, the repository that publishes Stefan Zweig Digital objects, their images and their IIIF manifests.

### GND

Gemeinsame Normdatei of the German National Library. The editor writes a GND URI into `persName/@ref` for persons outside the person index, and the index itself carries GND links where it has them.

### HTR

Handwritten Text Recognition. The HTR output of szd-htr marks open editorial work in plain text, see [data](data.md#model).

### ODD

One Document Does it all, the TEI customisation format. The project ODD of Stefan Zweig Digital lives in SZD-split (ADR-010).

### SZD

Stefan Zweig Digital, the digital edition of the Literaturarchiv Salzburg whose collections this editor works on.

### Takeover

The step of 2026-12-16 in which this repository replaced its generic code by a copy of the teiCrafter core with version and hash list and kept only its edition ([plan](plan.md#taking-over-the-core)). A newer core is taken over by the same step ([plan](plan.md#taking-over-a-newer-core)).

### teiCrafter core

The editor core developed in the teiCrafter repository from the state of this editor imported at commit `2db102b`, from which the tool of an edition is set up ([project](project.md#relation-to-the-teicrafter-core)).

### Working state

Where a document stands on the way to finished, from not well-formed through well-formed, valid and free of open work to accepted. Saving is possible in every state, and the state is shown. Only in progress and accepted are stored, in `revisionDesc/@status`, and the steps between are computed by the editor. A document saved after a change since its acceptance is stored as in progress again, see ADR-006, ADR-008 and ADR-011 in the specification. Local reference errors prevent a new acceptance. The document list reads indexed status without rechecking each file.
