---
title: Plan
project:
  name: teiCrafter SZD
  repository: https://github.com/DigitalHumanitiesCraft/szd-teiCrafter
status: active
language: en
created: 2026-10-30
updated: 2026-12-17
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

This plan orders the remaining work of the Stefan Zweig Digital edition, from the takeover of the teiCrafter core to the trial with the partners. Decisions taken along the way move into [specification](specification.md), completed transitions into [journal](journal.md). The relation between this repository and the core is stated in [project](project.md#relation-to-the-teicrafter-core).

## Target state

- This repository holds the teiCrafter core as a copy with version and hash list and, beside it, only its edition, namely the edition module, the action registry, the registers, the documents, the annotation rules, the evidence, the tests of the edition and the trial with the partners.
- The documents stay under `docs/data/` with their bytes and addresses, because the edition module names their paths. `docs/edition/` holds the edition module, the action registry, the labels and the registers, and `docs/core/` holds the copy of the core.
- The operator has accepted the editor once, on that new state. This is the first of the three proofs to which the operator bound version 1.0 of the core, that the Stefan Zweig Digital edition runs on the core and is accepted there ([proofs of the core](https://github.com/DigitalHumanitiesCraft/teiCrafter/blob/main/knowledge/project.md#completion-of-version-10)).
- An edition team works on the documents of the collections in the shared repository, saves at any point and sees per document whether it is well-formed, valid, free of open work and accepted. The annotation actions cover the open work in the HTR output and link persons to the person index of the edition.
- A partner of the edition works on a set of documents through clone, edit, commit and push.

## Projects in this work

- teiCrafter SZD, this repository.
- The teiCrafter core (`DigitalHumanitiesCraft/teiCrafter`) develops the editor from the state imported at `2db102b`. Its version 0.2.0 separates the SZD edition from the core and keeps it as its larger test edition until this repository runs on the core. The takeover comes after that version and before the trials of the core.
- SZD-split, the data repository of Stefan Zweig Digital, owns the header, the catalogue description and the project ODD (ADR-010).
- The Wenzelsbibel editor is a separate product and takes no part in this plan.

## Order of work

### Preparing the edition side

Done on 2026-12-16. The knowledge base separates what is general to the editor from what belongs to the edition, and the rules of the edition inside general requirements stand in the edition half of the [specification](specification.md#rules-of-the-edition-inside-general-requirements). Needs of the edition for the core are raised with the core and not built here.

### Taking over the core

Done on 2026-12-16 on the branch `core-takeover`, with version 0.2.0 of the core from commit `99d21e0` ([journal](journal.md#2026-12-16-takeover-of-the-teicrafter-core)). `docs/core/` is the copy of the core with its version file and hash list, `docs/index.html` its start page, `docs/edition/` the edition with its action registry and registers, and the files under `docs/data/` are byte-identical to their state before the takeover. On 2026-12-17 the copy was renewed with the core at commit `a15088f`, still version 0.2.0 before its release, and the edition was brought in line with what that core expects ([journal](journal.md#2026-12-17-renewal-of-the-core-copy-at-a15088f)). The general requirements point to the core through the [table of the takeover](specification.md#takeover-of-the-general-requirements), design and testing keep only the sections of the edition, and the tests of the editor left this repository with its generic code ([testing](testing.md#checks-the-core-took-over)).

Still open before the branch goes into `main` and the public site changes:

- The operator decides on merging `core-takeover` into `main`, which changes https://dhcraft.org/szd-teiCrafter/.
- Version 0.2.0 of the core is not yet released. Should the release change the core after `a15088f`, the released core replaces the present copy by the step below, followed by the checks of this repository.
- The check `predecessor` of the core, named as the entry condition of the takeover, was not run in this repository and is to be confirmed from the core's own record.

### Taking over a newer core

A newer core replaces the copy in one step from a clone of teiCrafter at the wanted commit.

```
node tools/take-over-core.mjs PATH/TO/teiCrafter
node tools/build-document-index.mjs docs --list tools/working-set.json
cd test && npm run check
```

The script stops before copying anything when the clone's core fails its own hash list or when `docs/core/` here differs from its hash list, so a local change to the core is never overwritten unnoticed. It replaces `docs/core/` file by file, copies the start page to `docs/index.html` and the core tools `core-manifest.mjs` and `build-document-index.mjs` into `tools/`, checks the copy against its hash list and records version, commit and file count in `tools/core-source.json`. Then the document index is rebuilt, because a newer tool or a changed action registry may count open work differently, and the checks of this repository run. Slots and registry of the edition follow what the newer core expects, which its changelog names under the edition contract and its own copy of this edition under `test/editions/szd/edition/` shows in tested form.

### Acceptance by the operator

Entry condition. The takeover is in `main` with the final core of version 0.2.0. The checks pass in full, and an independent review has driven the user tasks in the running editor, in both colour schemes and at 900 px, without the implementer's verdict, with its material findings fixed and rechecked.

The operator performs three tasks in Chrome or Edge on a clone of this repository. The local trial run built by `tools/trial-run/setup.ps1` (guide in `tools/trial-run/README.md`) can stage them in a sandbox.

1. Annotate a letter and save it into the clone. `git diff` then shows only the edits.
2. Break the XML on purpose, for instance by deleting a `>`, save, reload the page, open the file again, see that it is not well-formed, repair it and finish the work.
3. In the document list find the unfinished documents of each collection and work through one of them.

Exit condition. The operator has accepted the three tasks, recorded in the journal in the operator's words. The acceptance holds for that version of the core. Each later version taken over here passes the scripted edits of the core's check `predecessor`, an uninvolved agent repeats the three tasks, and the operator sees only what visibly changed. The edition runs on the released version before version 1.0 of the core is published.

### Trial with a partner

Entry condition. The operator has accepted the editor on the new state.

A project partner works on a set of documents through clone, edit, commit and push, following the partner guide in the README. The trial is done when the partner's commits arrive and are correct.

## Editorial work of the SZD team

This work belongs to the Stefan Zweig Digital team and to the operator as editor. It runs beside the order of work and does not hold up the acceptance of the editor. It closes when the operator accepts that a document the check calls clean has no open work.

- Review of further letters. The calibration letter `o_szd.1222` was decided by the operator on 2026-10-31, and the reviewed letter and its review log lie in `evidence/review/o_szd.1222/`. The operator decided the disputed items one by one and confirmed the rest as a block after both agent checks, without checking each against the facsimile, so it is the first reference annotation with that reach. The proposals of the further letters, all lying as proposal files under `evidence/annotation/`, are reviewed in the editor in the same way, saving TEI and review log.
- Evaluation of the agent annotation against the reference, with precision, recall and correct links per entity type for each way of annotating, a second run of the browser and hybrid agents to measure what the editor changes removed, a run in which agents write proposal files only, with review time and acceptance rate from the review log, and the same task repeated and run on a smaller model for stability and cost.
- Register report. Which person, organisation and place occurs in which documents, with contradicting links of the same name.
- Project ODD. When SZD-split provides it, its generated RELAX NG and action catalogue are pinned here, the schema becomes the first entry of the schema list, and a drift check against the action registry is added (ADR-010, ADR-013, ADR-014). The rules of [annotation](annotation.md) become part of it, with Schematron where RELAX NG cannot express them, among them the rules that ADR-016 needs. Validation against the ODD and delivery to GAMS remain open beside the [offline return](testing.md#offline-tei-return).
- Rules for gaps and remarks. The kinds of open work without an encoding rule, the gap `[...]`, the standalone `[?]` and the bracketed HTR remarks such as `[Randnotiz links:]`, may become `gap`, `note`, `del`, `add` or a signature encoding. Until then F8 selects them and the menu names the open rule. The default attributes of `add`, `del` and `unclear` are decided with them.
- Discussion of the annotation rules of 2026-10-31 and of the rules for `add`, `del`, `unclear` and `gap` with the project partners on the annotated example letters. The rules for places stay with the SZD team and the operator.
- The register errors listed in [data](data.md#limits) await correction in SZD-split.

## What is built

- Since 2026-12-16 the editor is the teiCrafter core with this edition. What it offers is listed here as it was built in this repository before the takeover.
- The editor with checks for well-formedness and TEI All, the IIIF facsimile following the caret, the action menu with HTR marker actions and the F8 queue, person annotation against the SZD person index, and saving in place with protection of unsaved work.
- The working state as a badge (FR-15), acceptance into `revisionDesc` (FR-16, ADR-011), the line comparison, explained Git conflict markers, overwrite protection, and the data safety guarantees after the adversarial review of the save path on 2026-10-30, all of them carried by the core since the takeover ([specification](specification.md#requirements-general-to-the-editor)).
- The working set in one folder per collection, imported byte-exact with provenance (ADR-009, ADR-010), the document list (FR-14) over `docs/data/index.json`, the start at the first page break (FR-17), the hanging indent (FR-18) and the partner guide in the README.
- Annotation rules for persons, organisations, places and dates in [annotation](annotation.md), with unlinked marks counted as open work.
- The public repository, served by GitHub Pages from `docs/` of `main` at https://dhcraft.org/szd-teiCrafter/ (ADR-017). Transcriptions and registers are delivered under CC BY 4.0 with attribution to Stefan Zweig Digital (`docs/data/IMPORT.md`, `docs/data/NOTICE.md`, `docs/edition/register/NOTICE.md`). Facsimile images are only loaded live from GAMS and never delivered with the site or committed, which is also why screenshots of the evidence stay out of Git.

## Needs of the edition for the core

Needs that came from work on this editor concern generic code, so they are raised with the core and not built here. They stand as input of the core's plan in its [needs reported by the SZD edition](https://github.com/DigitalHumanitiesCraft/teiCrafter/blob/main/knowledge/plan.md#needs-reported-by-the-szd-edition), and a new need goes to the `## Open` section of the core's journal.

## Later for the edition

- Works as a fourth entity against the SZD work index, and the letter metadata of SZD-split's `correspDesc` shown beside the body for comparison.
- Collection-specific element suggestions where the TEI profiles differ, and existing `standOff` persons shown and checked against the index.

## Open decisions and dependencies

- The operator is asked what "accepted" means for a letter, that is who may accept and how the acceptance names that person, and whether the check against TEI All is enough until a project schema exists (ADR-006, ADR-014, ADR-018). The answer does not hold up the acceptance of the editor.
- The import scope and the authoritative place (ADR-010) and the place of the working state with the withdrawal of a stale acceptance (ADR-011) are built as reversible defaults, taken by the session on 2026-10-30 and 2026-10-31, and have not been confirmed by the operator.
- The merge of the takeover into `main` depends on the operator, and a replacement of the present core copy by the released version 0.2.0 depends on the core.
- The editorial work depends on SZD-split for the project ODD and for the correction of the register errors.

## How work is verified and accepted

Each step that changes the editor passes three checks in this order.

1. Automated check. The checks of the repository pass in full, with a case for every promised behaviour.
2. Independent review. A fresh agent receives the user tasks, the requirements and the running editor, without the implementer's verdict, drives it with pointer and keyboard and reports findings with screenshots. Material findings are fixed and rechecked before the operator sees the result.
3. Acceptance by the operator. A short list of tasks the operator performs in the running editor, in Chrome or Edge.

## Who decides what

- Settled without asking and reported afterwards are technical and reversible choices, fixes of observed defects, wording and layout within the design rules.
- Researched before asking are facts that live in the vault, the SZD repositories, GAMS or the web, such as reference forms, licences, existing registers or service behaviour. The person index of 2026-10-30 is the model case.
- Asked as one question with a recommendation are methodology and data authority, rights, what counts as finished, scope of a milestone, and every outward or irreversible action such as pushing, publishing or deleting.
- The operator stays in the loop at the start of each step, after the independent review and at acceptance.
