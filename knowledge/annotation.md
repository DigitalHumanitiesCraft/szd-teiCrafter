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

Each kind of mark has one entry under [Entries](#entries), in the form that `tools/check-edition.mjs` of the core compares with `docs/edition/actions.json`. The form is described in the [template of teiCrafter](https://github.com/DigitalHumanitiesCraft/teiCrafter/blob/main/template/knowledge/annotation.md#form-of-an-entry).

A name is marked for what the passage refers to. When the evidence does not settle which entity that is, for instance two register candidates that the letter does not tell apart, the mark stays without `@ref` and the candidates go into the record of the decision.

## Practice

### Normalisation

Spelling, capitals and punctuation follow the transcription. Values are normalised only in attributes, such as the ISO form of a date in `@when`.

### Hyphenation

A word divided at the end of a line keeps its hyphen and its `lb`. A name or date broken across lines is one mark that contains the `lb`.

### Correction

The transcription is unreviewed output of an LLM (Large Language Model). A reading error is corrected against the facsimile. Deletions, uncertain readings and additions come from the HTR as marker syntax and become `del`, `unclear` and `add`.

### Interpretation

A mark names what the passage refers to, and a reference that the evidence does not settle stays open. A date inferred from the date of the letter carries `@cert="low"`.

## Entries

### `persName`

- Guidelines: https://tei-c.org/Vault/P5/4.11.0/doc/tei-p5-doc/en/html/ref-persName.html
- Meaning here: Marks a person's name as written, inflected forms included (`Zweigs`).
- Applies to: every naming, in salutation, signature and running text. A person named through another, such as `Mrs Meyer Cohen`, is marked on the name as written and linked to the person meant.
- Does not apply to: forms of address and titles (`Herr`, `Frau`, `Dr.`), which stay outside the mark as in the editor's search, pronouns and bare kinship terms.
- Attribute `ref`: points to the person meant, as `#SZDPER.n` in the SZD person index. A person outside the index gets the GND as `http://d-nb.info/gnd/ID`, check character in upper case. A person who cannot be identified stays without `@ref`, which counts as open work and blocks acceptance until someone links it or decides otherwise.
  - Register: the SZD person index, `docs/edition/register/szd-persons.json`, then the GND
- Example: `Reichner` (`o_szd.1222`, line 65), written `<persName ref="#SZDPER.2188">Reichner</persName>`.
- Counter-example: `Erasmus` and `Maria Stuart` as Zweig's books. A person's name standing for a work is not a person and waits for the works stage. The person index lists several such names, so a register hit alone does not decide.
- Decided by: the operator, 2026-10-31

### `orgName`

- Guidelines: https://tei-c.org/Vault/P5/4.11.0/doc/tei-p5-doc/en/html/ref-orgName.html
- Meaning here: Marks publishers, firms, institutions, associations and editorial offices acting as bodies.
- Applies to: names of such bodies, and a generic word (`die Kultusgemeinde`, `den Verlag`) only where the context makes one body unambiguous.
- Does not apply to: ships, telegram addresses, and a periodical named as a title, which waits for the works stage.
- Attribute `ref`: is the GND of the entry in the SZD organisation index, or `https://gams.uni-graz.at/o:szd.organisation#SZDORG.n` for an entry without a GND, then the GND for a body outside the index. Of competing GND records, the one whose dates cover the time of the document is chosen. Without a reference it is open work like a person.
  - Register: the SZD organisation index, `docs/edition/register/szd-organisations.json`, then the GND
- Example: `Viking Press` (`o_szd.1222`, line 44), written `<orgName ref="http://d-nb.info/gnd/10102943-3">Viking Press</orgName>`.
- Borderline: a hotel. Decision: marked only where it acts as a body, and in this stage not marked as an address or place of stay.
- Decided by: the operator, 2026-10-31

### `placeName`

- Guidelines: https://tei-c.org/Vault/P5/4.11.0/doc/tei-p5-doc/en/html/ref-placeName.html
- Meaning here: Marks settlements, countries, regions and named geographic features.
- Applies to: a place named as such, linked for what is meant.
- Does not apply to: streets, addresses, postal districts, buildings and estates, a place inside an organisation name or used as an adjective (`Wiener`), and mythological or allegorical places. None of these is marked in this stage.
- Attribute `ref`: holds the GND and, where known, GeoNames, separated by a space, as `http://d-nb.info/gnd/4066009-6 http://www.geonames.org/2761367` for Wien. The GeoNames id is taken from the `sameAs` of the GND record at lobid-gnd, which gives it as `https://sws.geonames.org/ID`, and written in the form of the holdings. The holdings have no place index and only one written rule, GeoNames, so both links are kept until SZD decides. A place without a GND record gets GeoNames alone. Of a geographic record and the record of the administrative body, the geographic one is chosen unless the body is meant. A place that cannot be identified stays without `@ref` and counts as open work.
  - Register: the GND and GeoNames
- Example: `Nizza` (`o_szd.1222`, line 36)
- Borderline: `Amerika` for the United States. Decision: linked to the United States, and the doubt goes into the record of the decision.
- Decided by: the operator, 2026-10-31

### `date`

- Guidelines: https://tei-c.org/Vault/P5/4.11.0/doc/tei-p5-doc/en/html/ref-date.html
- Meaning here: Marks a date expression without a preceding preposition or article (`am`, `im`, `le`). A noun that carries the month stays with it (`mois d'Octobre`).
- Applies to: full, incomplete and relative dates, spans and seasons. One of the five date attributes is required, and a date that cannot be inferred stays without a value and counts as open work.
- Does not apply to: times of day, durations, adjectives such as `heutig`, event names such as `D-Day`, and the placeholders of printed forms such as `Datum des Poststempels`.
- Attribute `when`: the ISO 8601 value of a single date (`1931`, `1931-05`, `1931-05-10`). A two-digit year is written out (`'31` as `1931`).
- Attribute `from`: the beginning of a span.
- Attribute `to`: the end of a span.
- Attribute `notBefore`: the beginning of a window. A season is a window of its meteorological months (spring March to May, summer June to August, autumn September to November, winter December to February).
- Attribute `notAfter`: the end of a window.
- Attribute `cert`: marks a value inferred from the date of the letter. These rules use only `low`, and the other values of the TEI have no rule yet.
  - Value `low`: the text leaves the date incomplete or relative (`am 10.`, `8.Oktober`, `Montag`, `gestern`), or the year of a season is inferred.
  - Value `medium`: no rule yet
  - Value `high`: no rule yet
  - Value `unknown`: no rule yet
- Example: `4.Januar 1935` (`o_szd.1222`, line 36), written `<date when="1935-01-04">4.Januar 1935</date>`.
- Example: `10.` in `am 10. mit dem Conte` (`o_szd.1222`, line 42), written `<date when="1935-01-10" cert="low">10.</date>`.
- Decided by: the operator, 2026-10-31

### `del`

- Guidelines: https://tei-c.org/Vault/P5/4.11.0/doc/tei-p5-doc/en/html/ref-del.html
- Meaning here: Marks text struck out or overwritten in the source.
- Applies to: the HTR marker `~~…~~`, whose content is kept. A marker that runs over a line break is resolved by hand in the XML view.
- Attribute `rend`: how the deletion was made. No rule yet says when it is recorded.
  - Value `strikethrough`: struck through
  - Value `overwritten`: written over
  - Value `erased`: erased
- Attribute `hand`: the hand that made the deletion. No rule yet.
- Example: `H~~amb~~[?]` (`o_szd.1222`, line 57), where `amb` becomes `del`.
- Decided by: taken from the marker convention of the HTR pipeline (szd-htr). When the attributes are filled is not decided yet.

### `unclear`

- Guidelines: https://tei-c.org/Vault/P5/4.11.0/doc/tei-p5-doc/en/html/ref-unclear.html
- Meaning here: Marks a word the transcription reads with doubt.
- Applies to: the word before the HTR marker `[?]`.
- Does not apply to: a `[?]` standing alone for an unreadable word and `[?n?]` for several. They have no encoding rule yet and stay open work.
- Attribute `reason`: why the reading is doubtful. No rule yet says when it is recorded.
  - Value `illegible`: cannot be read with certainty
  - Value `faded`: faded writing
  - Value `damage`: damaged carrier
- Attribute `cert`: the certainty of the reading. No rule yet.
  - Value `low`: no rule yet
  - Value `medium`: no rule yet
  - Value `high`: no rule yet
  - Value `unknown`: no rule yet
- Example: `gleichwertig[?]` (`o_szd.1222`, line 60)
- Decided by: taken from the marker convention of the HTR pipeline (szd-htr). When the attributes are filled is not decided yet.

### `add`

- Guidelines: https://tei-c.org/Vault/P5/4.11.0/doc/tei-p5-doc/en/html/ref-add.html
- Meaning here: Marks text added in the source, such as a word written above the line.
- Applies to: the HTR marker `{…}`, whose content is kept.
- Attribute `place`: where the addition stands. No rule yet says when it is recorded.
  - Value `above`: above the line
  - Value `below`: below the line
  - Value `margin`: in the margin
  - Value `inline`: in the line
- Attribute `hand`: the hand that made the addition. No rule yet.
- Example: `{sende ich selbst}` (`o_szd.1222`, line 59)
- Decided by: taken from the marker convention of the HTR pipeline (szd-htr). When the attributes are filled is not decided yet.

### `dateline`

- Guidelines: https://tei-c.org/Vault/P5/4.11.0/doc/tei-p5-doc/en/html/ref-dateline.html
- Meaning here: Marks the paragraph that names where and when the letter was written, as a part inside [`opener`](https://tei-c.org/Vault/P5/4.11.0/doc/tei-p5-doc/en/html/ref-opener.html).
- Applies to: a whole paragraph, under the rules for [letter parts](#letter-parts).
- Example: `Hotel Westminster` and `Nizza, den 4.Januar 1935.` on one line (`o_szd.1222`, first paragraph). The hotel stands inside the `dateline`, and the date is marked as a `date` of its own.
- Decided by: proposed by an LLM agent and agreed by the operator, 2026-12-16

### `salute`

- Guidelines: https://tei-c.org/Vault/P5/4.11.0/doc/tei-p5-doc/en/html/ref-salute.html
- Meaning here: Marks the salutation inside `opener` and the closing formula inside [`closer`](https://tei-c.org/Vault/P5/4.11.0/doc/tei-p5-doc/en/html/ref-closer.html). The registry holds one action for each, with the same element and a different parent.
- Applies to: the whole paragraph that addresses the recipient or holds the greeting, under the rules for [letter parts](#letter-parts). A name in it is marked as a person.
- Example: `Liebe Frau Meingast!` (`o_szd.1222`), the salutation
- Example: `Mit besten Grüssen Ihr` (`o_szd.1222`), the closing formula
- Decided by: proposed by an LLM agent and agreed by the operator, 2026-12-16

### `signed`

- Guidelines: https://tei-c.org/Vault/P5/4.11.0/doc/tei-p5-doc/en/html/ref-signed.html
- Meaning here: Marks the paragraph with the name of the writer, as a part inside `closer`.
- Applies to: a whole paragraph, under the rules for [letter parts](#letter-parts). The name in it is marked as a person, and an HTR marker in it stays open work.
- Example: `Stefan[?]` (`o_szd.1222`, line 91)
- Example: `Stefan Zweig` (`o_szd.1079`)
- Decided by: proposed by an LLM agent and agreed by the operator, 2026-12-16

## Letter parts

The opening and closing formulas of a letter are marked as parts that take the place of a whole paragraph. The HTR output writes each of them as a paragraph of its own, and the editor turns the tags of that paragraph into the tags of the part inside `opener` at the start or `closer` at the end of the division, which it creates or joins. Only the tags change, and the text keeps its `lb`, HTR markers and marks. The operator agreed to the proposal that these four parts belong to the set of the edition (recorded in the knowledge base of the core, `knowledge/design.md`, operator feedback of 2026-12-16, as a paraphrase).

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
