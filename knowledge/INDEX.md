---
title: Index
project:
  name: teiCrafter SZD
  repository: https://github.com/DigitalHumanitiesCraft/szd-teiCrafter
status: draft
language: en
version: 0.1
created: 2026-10-30
updated: 2026-12-12
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
method:
  name: Promptotyping
  url: https://lisa.gerda-henkel-stiftung.de/digitale_geschichte_pollin
template:
  name: Vorlage Index
  version: 0.4
  url: https://dhcraft.org/Promptotyping/promptotyping-document/index
  alias: https://dhcraft.org/Promptotyping/#promptotyping-document-index
related: [project, specification, data, annotation, design, testing, plan, journal]
---

# Index

This knowledge base describes teiCrafter SZD, a browser editor for TEI documents of the Stefan Zweig Digital collections with an IIIF facsimile beside the source, and a lean derivation of teiCrafter. The shared document schema version is kept here once (`version` above), and the other documents inherit it.

## Documents

| Path | Function | Routing question | Updated |
|---|---|---|---|
| [project](project.md) | Charter | What is this editor, for whom, on which material? | when identity or scope changes |
| [specification](specification.md) | Specification | What must the editor do, and which decisions shape it? | when a requirement or decision changes |
| [data](data.md) | Material | What do the documents, the facsimile service, the person index and the GND deliver? | when a source or the encoding changes |
| [annotation](annotation.md) | Editorial rules | How are persons, places, organisations and dates marked, with which references? | when an annotation rule or reference form changes |
| [design](design.md) | Design | How does the interface look and behave? | when the design system or an interaction pattern changes |
| [testing](testing.md) | Quality Assurance | What is checked, how, and what stays unchecked? | when a check is added or its scope changes |
| [plan](plan.md) | Planning | What comes next, in which order? | when a step is accepted, done or reordered |
| [journal](journal.md) | Provenance and open points | What is open, and what was decided, corrected or changed, and why? | at session start and after each coherent transition |

The action layer is [CLAUDE.md](../CLAUDE.md) in the repository root.

## Storage zones

- `docs/` holds the application and is the GitHub Pages root, so only the application is served, never `knowledge/`, `evidence/`, `tools/` or `test/`. `docs/.nojekyll` keeps Pages from rendering Markdown.
- `knowledge/` holds these documents.
- `docs/data/` holds the research data, the TEI files edited with the tool in one folder per collection, with their provenance in `docs/data/IMPORT.md`, the generated document index and the person index, each third-party object with a `NOTICE.md`.
- `tools/` holds the Node scripts that import the working set and build the document and person indexes, the check of agent-annotated copies, and under `tools/trial-run/` the scripts and guide of the local trial run, whose sandbox lies in the ignored folder `trial-run/`.
- `evidence/` holds the frozen results of the agent runs and of the reviews, each folder with a checksum manifest, see `evidence/README.md`.
- `docs/vendor/` and `docs/schemas/` hold vendored third-party code and the TEI schema, each with its `NOTICE.md`.
- `test/` holds JavaScript unit and browser checks, the size check and the separate Python return tests.

## Reading paths

- Session start: INDEX → [journal](journal.md#open) → [plan](plan.md) → the document for the task.
- Changing editor behaviour: [specification](specification.md#decisions) → [design](design.md) → [testing](testing.md).
- Deriving an editor for another edition: [specification](specification.md#adr-002-generic-modules-and-one-source-configuration) → [project](project.md#technical-realisation) → `docs/js/source.js`.

## Convention

This knowledge base follows the Promptotyping Documents convention, mirrored at https://dhcraft.org/Promptotyping/#konvention-v0.1.

## Terms

### Action registry

The file `docs/data/actions.json`, which lists the annotation actions of the edition with element, attributes, dialog, views and the HTR marker each resolves. The menu, the dialogs, the open-work count and the settings view „Aktionen“ read it, see ADR-013 in the specification.

### Agentic layer

LLM agents started from a coding harness that work on the repository's files in the background by the same rules and checks as a person, while the editor stays the place of review and acceptance. It is optional, see ADR-015 in the specification.

### Collection

A group of documents of the Stefan Zweig Digital holdings with a common TEI profile, namely correspondence, life documents, works and essay files, kept as a folder under `docs/data/`.

### Derivation

An editor built for one edition from the generic teiCrafter modules plus a source configuration. teiCrafter SZD and the Wenzelsbibel editor are derivations.

### Document index

The generated list `docs/data/index.json` of the documents per collection with title, pages, open spots and working state, from which the editor builds its document list without reading every file. `tools/build-document-index.mjs` rebuilds it, see [data](data.md#sources).

### GAMS

Geisteswissenschaftliches Asset Management System of the University of Graz, the repository that publishes Stefan Zweig Digital objects, their images and their IIIF manifests.

### GND

Gemeinsame Normdatei of the German National Library. The editor writes a GND URI into `persName/@ref` for persons outside the person index, and the index itself carries GND links where it has them.

### Proposal file

A JSON file in which an outside producer, such as an LLM agent, hands annotations of one document to the editor, each to be accepted, changed or rejected by a person. Its format is described in [data](data.md#proposal-files), the review in ADR-016 of the specification.

### Person index

The register of persons of Stefan Zweig Digital, GAMS object `o:szd.personen`, whose entries carry identifiers of the form `SZDPER.n`. Annotations point to its entries as `#SZDPER.n`, see ADR-007 in the specification.

### Review log

The JSON file the editor saves after a review of proposals, naming the proposal file, its producer and each decision as accepted, rejected or edited with its time. It is the evidence of the person's review beside the TEI, see ADR-016.

### Schema list

The schemas of the source configuration, ordered strictest first, against which the editor validates the first one that loads. The project schema is the RELAX NG generated from the edition's ODD, and TEI All is the fallback, see ADR-014 in the specification.

### Source configuration

The file `docs/js/source.js`. It holds everything specific to one edition, such as where facsimiles come from, the collections, the text view settings, the person and place references, the path of the action registry and the schema list.

### SZD

Stefan Zweig Digital, the digital edition of the Literaturarchiv Salzburg whose collections this editor works on.

### Text view

The presentation of the open document without visible markup, on the same editor state as the XML view, in lines or flowing paragraphs, see ADR-012 in the specification.

### Working set

The selection of documents imported from szd-htr into this repository, about ten per collection chosen for the variety of their TEI profiles, listed with reasons in `tools/working-set.json` and with provenance in `docs/data/IMPORT.md`. From the import on, this repository is authoritative for their transcription body and SZD-split for their header and catalogue description, see ADR-010 in the specification.

### Working state

Where a document stands on the way to finished, from not well-formed through well-formed, valid and free of open spots to accepted. Saving is possible in every state, and the state is shown. Only in progress and accepted are stored, in `revisionDesc/@status`, and the steps between are computed by the editor. A document saved after a change since its acceptance is stored as in progress again, see ADR-006, ADR-008 and ADR-011 in the specification. Local reference errors prevent a new acceptance. The document list reads indexed status without rechecking each file.
