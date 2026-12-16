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
| [specification](specification.md) | Specification | What must the editor do, which decisions shape it, and which part is general and which belongs to the edition? | when a requirement or decision changes |
| [data](data.md) | Material | What do the documents, the facsimile service, the registers and the GND deliver? | when a source or the encoding changes |
| [annotation](annotation.md) | Domain knowledge, editorial rules | How are persons, places, organisations and dates marked, with which references? | when an annotation rule or reference form changes |
| [design](design.md) | Design | How does the interface look and behave, and what has the operator required of it? | when the design system, an interaction pattern or a requirement's status changes |
| [testing](testing.md) | Quality assurance | What is checked, how, and what stays unchecked? | when a check is added or its scope changes |
| [plan](plan.md) | Planning | What comes next up to the takeover of the core, the acceptance and the partner trial? | when a step is accepted, done or reordered |
| [journal](journal.md) | Provenance and open points | What is open, and what was decided, corrected or changed, and why? | at session start and after each coherent transition |

The action layer is [CLAUDE.md](../CLAUDE.md) in the repository root.

In specification, design and testing the sections general to the editor stand as one block before the sections of the SZD edition, and the takeover replaces the general requirements one by one through the [table of the takeover](specification.md#takeover-of-the-general-requirements), while the rules of the edition named in general requirements stay in the edition half ([plan](plan.md#taking-over-the-core)).

## Storage zones

- `docs/` holds the application and is the GitHub Pages root, so only the application is served, never `knowledge/`, `evidence/`, `tools/` or `test/`. `docs/.nojekyll` keeps Pages from rendering Markdown.
- `knowledge/` holds these documents.
- `docs/data/` holds the research data, the TEI files edited with the tool in one folder per collection, with their provenance in `docs/data/IMPORT.md`, the generated document index and the person and organisation registers, each third-party object with a `NOTICE.md`.
- `tools/` holds the Node scripts that import the working set and build the document index and the registers, the check of agent-annotated copies, the conversion of annotated copies into proposal files, the Python builder of the offline return, and under `tools/trial-run/` the scripts and guide of the local trial run, whose sandbox lies in the ignored folder `trial-run/`.
- `evidence/` holds the frozen results of the agent runs and of the reviews, each folder with a checksum manifest, see `evidence/README.md`.
- `docs/vendor/` and `docs/schemas/` hold vendored third-party code and the TEI schema, each with its `NOTICE.md`.
- `test/` holds JavaScript unit and browser checks, the size check and the separate Python return tests.

## Reading paths

- Session start: INDEX, then [journal](journal.md#open), then [plan](plan.md), then the document for the task.
- Preparing or carrying out the takeover of the core: [project](project.md#relation-to-the-teicrafter-core), then [plan](plan.md#order-of-work), then the general and edition parts of [specification](specification.md), [design](design.md) and [testing](testing.md).
- Changing what the edition configures: [specification](specification.md#what-the-edition-configures), then [annotation](annotation.md), then [data](data.md), then `docs/js/source.js` and `docs/data/actions.json`.
- Editorial work on letters: [annotation](annotation.md), then [plan](plan.md#editorial-work-of-the-szd-team), then the review records under `evidence/`.

## Convention

This knowledge base follows the [convention for Promptotyping Documents](https://dhcraft.org/Promptotyping/templates/convention.md), which explains the naming contract, the frontmatter schema and the routing heuristic. The schema version is kept in the frontmatter of this index. The proposal file format named in [data](data.md#proposal-files) carries a version of its own.

## Terms

Terms owned by one document are defined there: the action registry (ADR-013), the agentic layer (ADR-015), the collections (ADR-009), the document index and the working set ([data](data.md#sources)), proposal files and review logs ([data](data.md#proposal-files)), the person index (ADR-007), the schema list (ADR-014), the source configuration (ADR-002) and the text view (ADR-012), all in [specification](specification.md) unless named otherwise.

### Edition

The material of one edition together with what configures the editor for it, namely its source configuration, action registry, registers, data and annotation rules. The Stefan Zweig Digital edition is the first edition on the teiCrafter core.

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

The step in which this repository replaces its generic code by a copy of the teiCrafter core with version and hash list and keeps only its edition ([plan](plan.md#taking-over-the-core)).

### teiCrafter core

The editor core developed in the teiCrafter repository from the state of this editor imported at commit `2db102b`, from which the tool of an edition is set up ([project](project.md#relation-to-the-teicrafter-core)).

### Working state

Where a document stands on the way to finished, from not well-formed through well-formed, valid and free of open work to accepted. Saving is possible in every state, and the state is shown. Only in progress and accepted are stored, in `revisionDesc/@status`, and the steps between are computed by the editor. A document saved after a change since its acceptance is stored as in progress again, see ADR-006, ADR-008 and ADR-011 in the specification. Local reference errors prevent a new acceptance. The document list reads indexed status without rechecking each file.
