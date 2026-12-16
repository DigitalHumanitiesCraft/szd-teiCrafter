---
title: Plan
project:
  name: teiCrafter SZD
  repository: https://github.com/DigitalHumanitiesCraft/szd-teiCrafter
status: active
language: en
created: 2026-10-30
updated: 2026-12-16
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
method:
  name: Promptotyping
  url: https://lisa.gerda-henkel-stiftung.de/digitale_geschichte_pollin
template:
  name: Plan template
  version: 0.3
  url: https://dhcraft.org/Promptotyping/templates/plan.md
related: [specification, testing, journal, INDEX]
---

# Plan

This plan orders the remaining work of the Stefan Zweig Digital edition, from preparing its side of the takeover of the teiCrafter core to the trial with the partners. Decisions taken along the way move into [specification](specification.md), completed transitions into [journal](journal.md). The relation between this repository and the core is stated in [project](project.md#relation-to-the-teicrafter-core).

## Target state

- This repository holds the teiCrafter core as a copy with version and hash list and, beside it, only its edition, namely the source configuration, the action registry, the registers, the data, the annotation rules, the evidence, the tests of the edition and the trial with the partners.
- The operator has accepted the editor once, on that new state. This acceptance is the first of the three proofs to which the operator bound version 1.0 of the core on 2026-12-16, namely that the Stefan Zweig Digital edition runs on the core and is accepted there.
- An edition team works on the documents of the collections in the shared repository, saves at any point and sees per document whether it is well-formed, valid, free of open spots and accepted. The annotation actions cover the open work in the HTR output and link persons to the edition's person index.
- A partner of the edition works on a set of documents through clone, edit, commit and push.

## Projects in this work

- teiCrafter SZD, this repository, carries the milestones below.
- The teiCrafter core (`DigitalHumanitiesCraft/teiCrafter`) develops the editor from the state imported at `2db102b`. Step A of its plan separates the SZD edition from the core, with package C2.1 as the move and C2.4 and C2.5 for what the separation needs. The takeover by this repository comes right after step A and before the trials of the core with an account book and a language corpus. After the separation the core refactors the tests of the editor and makes them more compact.
- SZD-split, the data repository of Stefan Zweig Digital, owns the header, the catalogue description and the project ODD (ADR-010).
- The Wenzelsbibel editor is a separate product and takes no part in this plan.
- The vault mirrors the state in ACTIVE-WORK (entries Stefan Zweig Digital and teiCrafter), written back at each milestone close.

## Order of work

### 1 Prepare the edition side for the takeover

Entry condition. None. The work runs now.

- The knowledge base separates what is general to the editor from what belongs to the edition. In [specification](specification.md), [design](design.md) and [testing](testing.md) the general sections stand as one block, which the takeover replaces by the core's own documents.
- What the edition keeps is named in the [target state](#target-state). Generic findings from the edition go to the core as needs, listed under [needs of the edition for the core](#needs-of-the-edition-for-the-core), because no interface or generic code is developed here until the takeover.

Exit condition. Done when the general and edition parts are separated in the knowledge base and the edition files are named.

### 2 Take over the core

Entry condition. Step A of the core's plan is done (C2.1, C2.4 and C2.5 among its packages): the edition is out of the core, `VERSION.json` and the hash list are written, and the check `predecessor` returns the same bytes as this editor at `2db102b` for the same scripted edits.

- The generic code of this repository is replaced by the copy of the core with its version and hash list. The source configuration and the action registry move into the edition form the core defines.
- The general sections of specification, design and testing are replaced by the core's documents, and the edition sections stay.
- The tests of the editor leave this repository with the generic code. This repository keeps only the tests of its edition.

Exit condition. Done when the hash check of the core copy passes, the checks of the core and of the edition pass on this repository, and the files under `docs/data/` are unchanged by the takeover.

### 3 Operator acceptance on the new state

Entry condition. The takeover is done. The checks pass in full, and an independent review has driven the user tasks in the running editor, in both colour schemes and at 900 px, without the implementer's verdict, with its material findings fixed and rechecked.

The operator performs three tasks in Chrome or Edge on a clone of this repository. The local trial run built by `tools/trial-run/setup.ps1` (guide in `tools/trial-run/README.md`) can stage them in a sandbox.

1. Annotate a letter and save it into the clone. `git diff` then shows only the edits (S1).
2. Break the XML on purpose, for instance by deleting a `>`, save, reload the page, open the file again, see that it is not well-formed, repair it and finish the work (S2).
3. In the document list find the unfinished documents of each collection and work through one of them (S3).

Exit condition. Done when the operator has accepted the three tasks. The acceptance is recorded in the journal in the operator's words.

### 4 Partner trial

Entry condition. The operator has accepted the editor on the new state.

A project partner works on a set of documents through clone, edit, commit and push, following the partner guide in the README.

Exit condition. Done when the partner's commits arrive and are correct (S5).

## Editorial work of the SZD team

This work belongs to the Stefan Zweig Digital team and to the operator as editor. It runs beside the order of work and does not hold up the acceptance of the editor (S4).

- Review of further letters. The calibration letter `o_szd.1222` was decided by the operator on 2026-10-31, and the reviewed letter and its review log lie in `evidence/review/o_szd.1222/`. The operator decided the disputed items one by one and confirmed the rest as a block after both agent checks, without checking each against the facsimile, so it is the first reference annotation with that reach. The proposals of the further letters, all lying as proposal files under `evidence/annotation/`, are reviewed in the editor in the same way, saving TEI and review log.
- Evaluation of the agent annotation against the reference: precision, recall and correct links per entity type for each way of annotating, a second run of the browser and hybrid agents to measure what the editor changes removed, a run in which agents write proposal files only, with review time and acceptance rate from the review log, and the same task repeated and run on a smaller model for stability and cost.
- Register report. Which person, organisation and place occurs in which documents, with contradicting links of the same name.
- Project ODD. When SZD-split provides it, its generated RELAX NG and action catalogue are pinned here, the schema becomes the first entry of `source.schemas`, and a drift check against `docs/data/actions.json` is added (ADR-010, ADR-013, ADR-014). The rules of [annotation](annotation.md) become part of it, with Schematron where RELAX NG cannot express them. The ODD has to allow `@resp` and `respStmt` as ADR-016 writes them, with a Schematron rule that every `@resp` token resolves. Validation against the ODD and delivery to GAMS remain open beside the [offline return](testing.md#offline-tei-return).
- Rules for gaps and remarks. The open-work kinds without an encoding rule, the gap `[...]`, the standalone `[?]` and the bracketed HTR remarks such as `[Randnotiz links:]`, may become `gap`, `note`, `del`, `add` or a signature encoding. Until then F8 selects them and the menu names the open rule. The default attributes of `add`, `del` and `unclear` are decided with them (ADR-013).
- Discussion of the annotation rules of 2026-10-31 and of the rules for `add`, `del`, `unclear` and `gap` with the project partners on the annotated example letters, before S4 closes. The rules for places stay with the SZD team and the operator (ADR-012).
- The register errors listed in [data](data.md#limits) await correction in SZD-split.

S4 closes when the operator accepts that a document the check calls clean has no open work.

## Milestones

| Milestone | Deliverable | Status (2026-12-16) | Open |
|---|---|---|---|
| S1 Editor core | editing, checks, facsimile, person and marker annotation | built | acceptance task 1 |
| S2 Visible state and safe round trip | state ladder, saving always possible, overwrite and conflict protection | built | acceptance task 2 |
| S3 Collections and project page | collections with per-document state, switching, partner guide | built in part | acceptance task 3 and the remaining parts below |
| S4 Editorial rule layer | project rules for remaining markers and references | in progress | [editorial work](#editorial-work-of-the-szd-team) |
| S5 Publication and partner trial | public repository served from `docs/`, a partner working through Git | published | [partner trial](#4-partner-trial) |
| S6 Derivation contract and takeover | the contract any edition holds, and this repository on the core | contract in the core, takeover pending | [takeover](#2-take-over-the-core) |

Legend: built, built in part, in progress, published, pending.

What each milestone built:

- S1. The CodeMirror editor with checks for well-formedness and TEI All, the IIIF facsimile following the caret, the action menu with HTR marker actions and the F8 queue, person annotation against the SZD person index, saving in place with protection of unsaved work. The findings of the independent review of 2026-10-30 are fixed.
- S2. The working state as a badge in the header (FR-15), acceptance into `revisionDesc` in the ready state (FR-16, ADR-011), the line comparison, Git conflict markers explained in the problem list, overwrite protection with a question dialog, and the [data safety guarantees](specification.md#data-safety-guarantees) after the adversarial review of the save path on 2026-10-30. The save confirmation names the working state since 2026-10-31. The automated malformed-save case uses a simulated file handle ([testing](testing.md#gaps)).
- S3. The working set in one folder per collection, imported byte-exact with provenance (ADR-009, ADR-010), the document list (FR-14) over `docs/data/index.json` with search including the shelf mark, collection and state filters, the start at the first page break (FR-17), the hanging indent (FR-18), the documents dialog revised after the Human User's feedback, and the partner guide in the README. Its remaining parts stand under [needs of the edition for the core](#needs-of-the-edition-for-the-core) and [later for the edition](#later-for-the-edition).
- S4. Annotation rules for persons, organisations, places and dates in [annotation](annotation.md) since 2026-10-31, with unlinked marks counted as open work and actions for all four.
- S5. The repository is public, and GitHub Pages serves `docs/` of `main` at https://dhcraft.org/szd-teiCrafter/, as decided on 2026-11-06 (ADR-017) and checked on 2026-11-10. Public delivery of the transcriptions and registers is covered by CC BY 4.0 with attribution to Stefan Zweig Digital (`docs/data/IMPORT.md`, `docs/data/NOTICE.md`, `docs/data/register/NOTICE.md`). Facsimile images are only loaded live from GAMS and never delivered with the site or committed, which is also why screenshots of the evidence stay out of Git.
- S6. The teiCrafter base wrote `knowledge/derivation.md` with the forms of derivation, the invariants, the integration traps, the checks and a case register, as the handoff of 2026-10-30 requested. Since the decisions of 2026-12-14 and 2026-12-16 the edition contract of the core takes the place of the derivation contract, and this milestone closes with the takeover.

## Needs of the edition for the core

These needs came from work on this editor. They concern generic code, so they are raised with the core and not built here.

- Lookup quality. The card of a GND-linked person shows name and dates from lobid, the register search matches whole words or name beginnings instead of substrings (`Rom` finds unrelated persons today), a person hit that is also a work title is flagged, and the place ranking is measured again on the queries of the research of 2026-10-31.
- The open requirements of the Human User on the action menu, the documents dialog and the actions dialog, with their status in [design](design.md#requirements-from-the-human-user).
- The open interface parts of S3, a link to the version history of the open file and an index that follows state changes without a manual step.
- German framing for parser and schema messages.
- Refactoring with a measured need, one function that opens the dialog of an action instead of four branches in `docs/js/app.js`, one helper for card placement and one for downloads, and `docs/js/person.js` renamed after what it holds. The browser check split per run with a local stand-in for the GAMS manifest belongs to the refactoring of the tests in the core.
- A quiet working-state display beyond the badge, with a count line of persons, places, organisations and dates with their unlinked share, a strip per facsimile page, and the counts in the document list.
- Scaling, with documents assigned to persons, a way to the next open document, and performance on very large documents, where the longest works of the working set are the test case.
- Documents beyond the size limit of NFR-05. Opening a large document is fast, while every check after a typing pause and every edit in the text view work on the whole text. Research items, each to be measured with `test/size-check.mjs`:
  - Live well-formedness from the incremental syntax tree CodeMirror already keeps, with the full parse only on demand.
  - Open work counted only in the changed lines instead of the whole text.
  - Text view decorations built for the visible part only.
  - Parse and open work moved into the worker, with results that may arrive a moment later.
  - Editing one section of a very large document at a time, cut out by its offsets and spliced back byte-exact, as the teiCrafter base edits by offset splices.
  - Where the browser stops altogether, namely the memory of one tab and the address space of WebAssembly, which bounds validation inside the worker.

## Later for the edition

- Works as a fourth entity against the SZD work index, and the letter metadata of SZD-split's `correspDesc` shown beside the body for comparison.
- Collection-specific element suggestions where the TEI profiles differ, and existing `standOff` persons shown and checked against the index (S3).

## Open decisions and dependencies

- Question to the operator: what "accepted" means for a letter, that is who may accept and how the acceptance names that person, and whether the check against TEI All is enough until a project schema exists (ADR-006, ADR-014, ADR-018). The answer does not hold up the acceptance of the editor.
- The import scope and the authoritative place (ADR-010) and the place of the working state with the withdrawal of a stale acceptance (ADR-011) are built as reversible defaults, taken by the session on 2026-10-30 and 2026-10-31, and have not been confirmed by the operator.
- The takeover depends on step A of the core's plan. The runnable tree lies inside `docs/` of an edition repository as `core/`, `edition/` and `index.html`, as decided for the core on 2026-12-16.
- The editorial work depends on SZD-split for the project ODD and for the correction of the register errors.

## How work is verified and accepted

Each step that changes the editor passes three checks in this order.

1. Automated check. The checks of the repository pass in full, with a case for every promised behaviour.
2. Independent review. A fresh agent receives the user tasks, the requirements and the running editor, without the implementer's verdict, drives it with pointer and keyboard and reports findings with screenshots. Material findings are fixed and rechecked before the operator sees the result.
3. Operator acceptance. A short list of tasks the operator performs in the running editor, in Chrome or Edge.

## Who decides what

- Settled without asking and reported afterwards: technical and reversible choices, fixes of observed defects, wording and layout within the design rules.
- Researched before asking: facts that live in the vault, the SZD repositories, GAMS or the web, such as reference forms, licences, existing registers or service behaviour. The person index of 2026-10-30 is the model case.
- Asked as one question with a recommendation: methodology and data authority, rights, what counts as finished, scope of a milestone, and every outward or irreversible action such as pushing, publishing or deleting.
- The operator stays in the loop at each milestone start (scope confirmed), after the independent review (findings and fixes reported) and at acceptance.
