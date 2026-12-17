---
title: Annotation
project:
  name: teiCrafter SZD
  repository: https://github.com/DigitalHumanitiesCraft/szd-teiCrafter
status: draft
language: en
created: 2026-10-31
updated: 2026-12-17
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
method:
  name: Promptotyping
  url: https://lisa.gerda-henkel-stiftung.de/digitale_geschichte_pollin
template:
  name: Domain knowledge template
  version: 0.3
  url: https://dhcraft.org/Promptotyping/templates/domain-knowledge.md
related: [data, specification, plan]
---

# Annotation

The rules by which persons, places, organisations, dates and the parts of a letter are marked in the transcription body. They follow the conventions of the Stefan Zweig Digital holdings where those exist (SZD-split `knowledge/data-model.md` and `collections.md`), and record the operator's choices of 2026-10-31 where they do not, including the cases that the first annotation run by LLM agents left open. They are a first stage that a project ODD with Schematron will take over (ADR-010), and they belong to the SZD edition. Works and letter metadata are later stages in [plan](plan.md#later-for-the-edition).

## Scope

These entity rules apply inside `text/body`, including enclosures and poems. Inserting entity markup preserves the transcription, including HTR markers. Separate HTR actions can remove marker syntax. Catalogue metadata belongs to SZD-split. Accepting a proposal can add role declarations in the header. The [local reference check](testing.md#local-references) does not verify membership in the SZD register.

A name is marked for what the passage refers to. When the evidence does not settle which entity that is, for instance two register candidates that the letter does not tell apart, the mark stays without `@ref` and the candidates go into the record of the decision.

## Persons

- Element `persName` around the name as written, inflected forms included (`Zweigs`). Forms of address and titles (`Herr`, `Frau`, `Dr.`) stay outside, as in the editor's search.
- Every naming is marked, in salutation, signature and running text. Pronouns and bare kinship terms are not.
- A person named through another, such as `Mrs Meyer Cohen`, is marked on the name as written and linked to the person meant.
- A person's name standing for a work (`Erasmus` and `Maria Stuart` as Zweig's books) is not a person and waits for the works stage. The person index lists several such names, so a register hit alone does not decide.
- `@ref` points to the SZD person index as `#SZDPER.n`. A person outside the index gets the GND as `http://d-nb.info/gnd/ID`, check character in upper case.
- A person who cannot be identified stays without `@ref`. That counts as open work and blocks acceptance until someone links it or decides otherwise.

## Organisations

- Element `orgName` for publishers, firms, institutions, associations and editorial offices acting as bodies.
- A generic word (`die Kultusgemeinde`, `den Verlag`) is marked only where the context makes one body unambiguous.
- A hotel is marked only where it acts as a body. As an address or place of stay it is not marked in this stage.
- A periodical named as a title waits for the works stage. Ships and telegram addresses are not marked.
- `@ref` is the GND of the entry in the SZD organisation index, or `https://gams.uni-graz.at/o:szd.organisation#SZDORG.n` for an entry without a GND, then the GND for a body outside the index. Without either it is open work like a person.
- Of competing GND records, the one whose dates cover the time of the document is chosen.

## Places

- Element `placeName` for settlements, countries, regions and named geographic features.
- Not marked in this stage are streets, addresses, postal districts, buildings and estates, a place inside an organisation name or used as an adjective (`Wiener`), and mythological or allegorical places.
- A place is linked for what is meant. `Amerika` for the United States is linked to the United States, and the doubt goes into the record of the decision.
- `@ref` holds the GND and, where known, GeoNames, separated by a space: `http://d-nb.info/gnd/4066009-6 http://www.geonames.org/2761367` for Wien. The GeoNames id is taken from the `sameAs` of the GND record at lobid-gnd, which gives it as `https://sws.geonames.org/ID`, and written in the form of the holdings. The holdings have no place index and only one written rule, GeoNames, so both links are kept until SZD decides.
- A place without a GND record gets GeoNames alone. Of a geographic record and the record of the administrative body, the geographic one is chosen unless the body is meant.
- A place that cannot be identified stays without `@ref` and counts as open work.

## Dates

- Element `date` around the date expression, without a preceding preposition or article (`am`, `im`, `le`). A noun that carries the month stays with it (`mois d'Octobre`).
- The value is ISO 8601 in `@when` (`1931`, `1931-05`, `1931-05-10`), `@from` and `@to` for a span, `@notBefore` and `@notAfter` for a window.
- A two-digit year is written out (`'31` as `1931`).
- A date that the text leaves incomplete or relative (`am 10.`, `8.Oktober`, `Montag`, `gestern`) is inferred from the date of the letter and marked `@cert="low"`. A season is a window of its meteorological months (spring March to May, summer June to August, autumn September to November, winter December to February), with `@cert="low"` when the year is inferred.
- A date that cannot be inferred stays without a value and counts as open work.
- Not marked are times of day, durations, adjectives such as `heutig`, event names such as `D-Day`, and the placeholders of printed forms such as `Datum des Poststempels`.
- The date dialog offers `@cert` with the values `low`, `medium`, `high` and `unknown` of the TEI. These rules use only `low`, and the other values have no rule yet.

## Letter parts

The opening and closing formulas of a letter are marked as parts that take the place of a whole paragraph. The HTR output writes each of them as a paragraph of its own, and the editor turns the tags of that paragraph into the tags of the part inside `opener` at the start or `closer` at the end of the division, which it creates or joins. Only the tags change, and the text keeps its `lb`, HTR markers and marks. The operator agreed to the proposal that these four parts belong to the set of the edition (recorded in the knowledge base of the core, `knowledge/design.md`, operator feedback of 2026-12-16, as a paraphrase).

- Place and date, element [`dateline`](https://tei-c.org/release/doc/tei-p5-doc/en/html/ref-dateline.html) inside [`opener`](https://tei-c.org/release/doc/tei-p5-doc/en/html/ref-opener.html), for the paragraph that names where and when the letter was written. In `o_szd.1222` it is the first paragraph, `Hotel Westminster` and `Nizza, den 4.Januar 1935.` on one line, so the hotel stands inside the `dateline`. The date inside it is marked as a `date` of its own.
- Salutation, element [`salute`](https://tei-c.org/release/doc/tei-p5-doc/en/html/ref-salute.html) inside `opener`, for the paragraph that addresses the recipient, `Liebe Frau Meingast!` in `o_szd.1222`. The name in it is marked as a person.
- Closing formula, element `salute` inside [`closer`](https://tei-c.org/release/doc/tei-p5-doc/en/html/ref-closer.html), for the paragraph with the greeting, `Mit besten Grüssen Ihr` in `o_szd.1222`.
- Signature, element [`signed`](https://tei-c.org/release/doc/tei-p5-doc/en/html/ref-signed.html) inside `closer`, for the paragraph with the name of the writer, `Stefan[?]` in `o_szd.1222` and `Stefan Zweig` in `o_szd.1079`. The name in it is marked as a person, and an HTR marker in it stays open work.
- A part replaces only a whole paragraph. A formula that shares its paragraph with running text, as `grüße Sie herzlichst` and `als Ihr freundschaftlich ergebenster` at the end of the last paragraph of `o_szd.1079`, stays unmarked until the paragraph is divided in the XML view.
- The TEI places `opener` before and `closer` after the running text of a division. Where paragraphs follow the signature, as the two paragraphs after `Stefan[?]` in `o_szd.1222`, the schema refuses the `closer`, and the editor names the reason. Whether such paragraphs become a `postscript` is not decided.

## Line breaks and open work

A name or date broken across lines is marked as one element containing the `lb`. HTR marker syntax inside a name (`~~…~~`, `[?]`) stays inside the element and remains open work of its own.

## Producer

Who produced an annotation is part of its evidence. An LLM agent delivers its annotations as a proposal file beside the working copy, never as markup in `docs/data/`, and a person decides each proposal in the editor (ADR-016). The encoding follows the provenance contract of zbz-ocr-tei (decision E131 there): `@resp` names the activities that produced a mark as pointers to `respStmt` declarations in `titleStmt`, and `@cert` keeps its meaning of an inferred date.

```xml
<!-- proposed by an agent and accepted by a person -->
<persName ref="#SZDPER.2188" resp="#resp-agent-annotation #resp-editor-review">Reichner</persName>
<!-- a person's own annotation, also a proposal the person changed before accepting -->
<persName ref="http://d-nb.info/gnd/117458201">Eugen Wolbe</persName>
```

Run metadata, the basis of each proposal, candidate lists and rejected proposals stay in the proposal file and the review log, see [data](data.md#proposal-files).
