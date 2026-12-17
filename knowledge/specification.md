---
title: Specification
project:
  name: teiCrafter SZD
  repository: https://github.com/DigitalHumanitiesCraft/szd-teiCrafter
status: draft
language: en
created: 2026-10-30
updated: 2026-12-17
authors: [Christopher Pollin]
generated-with: Claude Code (Claude Opus 5.5)
method:
  name: Promptotyping
  url: https://lisa.gerda-henkel-stiftung.de/digitale_geschichte_pollin
template:
  name: Specification template
  version: 0.3
  url: https://dhcraft.org/Promptotyping/templates/specification.md
topics: ["[[Requirements Engineering]]", "[[Decision Records]]", "[[User Stories]]"]
related: [project, data, annotation, design, testing, plan]
---


# Specification

The editor serves one task chain, opening a document of the Stefan Zweig Digital holdings, correcting and annotating its TEI beside the facsimile, checking it and saving it into the repository. Since the takeover of the teiCrafter core this repository runs the editor as an edition on a copy of the core under `docs/core/`, and what the editor does in general is specified by the core. This document holds what belongs to the Stefan Zweig Digital edition, the rules of the edition that general requirements name, and the decisions taken in this repository, including those the core has carried since the takeover.

## Requirements general to the editor

The general requirements of this editor, FR-01 to FR-26 without the requirements of the edition, NFR-01 to NFR-05, the data safety guarantees and the scope of functions, were replaced at the takeover by the requirements of the core, whose text stands in the [specification of the core](https://github.com/DigitalHumanitiesCraft/teiCrafter/blob/main/knowledge/specification.md). Code comments of the core, the evidence of this repository and earlier journal entries cite the old identifiers, so each stays citable through the table below, and its old text remains in this document at commit `2db102b`.

### Takeover of the general requirements

| Here | Core |
| --- | --- |
| FR-01 | TC-FID-03, TC-FID-05, TC-EDT-01 |
| FR-02 | TC-VAL-01 |
| FR-03 | TC-VAL-02, TC-VAL-04, TC-VAL-05 |
| FR-04, FR-05 | TC-FAC-01 |
| FR-07 | TC-SAV-01, TC-SAV-05, TC-SAV-07, TC-NFR-02 |
| FR-08, FR-17, FR-18 | Interface of the core, without a requirement of its own |
| FR-09 | TC-EDT-02, TC-EDT-03 |
| FR-10 | TC-EDN-05, TC-VAL-06 |
| FR-11, FR-12 | TC-TEAM-01 |
| FR-13 | TC-SAV-06 |
| FR-14 | Document list of the core, interface without a requirement of its own |
| FR-15, FR-16 | TC-SAV-04, TC-VAL-03 |
| FR-19, FR-20 | TC-EDT-01, TC-EDT-05 |
| FR-21 | TC-EDT-07 |
| FR-24 | TC-EDT-02 |
| FR-26 | TC-PRO-01 |
| NFR-01 | TC-NFR-01 |
| NFR-02 | TC-SEC-01, TC-SEC-05 |
| NFR-03 | TC-FID-01, TC-FID-02 |
| NFR-04 | TC-NFR-05 |
| NFR-05 | TC-NFR-04 |
| Data safety guarantees | TC-FID-01 to TC-FID-06, TC-SAV-02 to TC-SAV-07, TC-SEC-02 |
| ADR-001, ADR-003 | TC-NFR-01, TC-SEC-05 |
| ADR-002, ADR-013 | TC-EDN-01, TC-EDN-02, TC-EDT-02 |
| ADR-004 | TC-TEAM-01 |
| ADR-008, ADR-011 | TC-SAV-01, TC-SAV-04 |
| ADR-012 | TC-EDT-01 |
| ADR-014 | TC-VAL-02 |
| ADR-016 | TC-PRO-01 |
| ADR-018 | TC-EDN-05 |

## Decisions general to the editor

These decisions were taken in this repository before the takeover, and the core has carried them since then under the identifiers the table above names. Their records stay here as the account of how and by whom each was taken. Paths in them name the editor as it stood at commit `2db102b`, whose modules now live in `docs/core/js/` with changed names and responsibilities, described in the [architecture of the core](https://github.com/DigitalHumanitiesCraft/teiCrafter/blob/main/knowledge/architecture.md).


### ADR-001 Static site without a build step

Context. Project partners should run and host the editor without a toolchain, and the tool sits next to their research data.

Choice. Plain HTML, CSS and ES modules, with libraries vendored into `docs/vendor/`.

Rationale. A static site works from any web server and on GitHub or GitLab Pages, and stays maintainable without Node.

Effect. The application runs by serving its folder, which since 2026-11-06 is `docs/` rather than the repository root (ADR-017). The browser check needs Node and Playwright, which are limited to `test/`.

### ADR-002 Generic modules and one source configuration

Context. The editor is meant as a derivation of teiCrafter that other editions can repeat.

Choice. All edition-specific knowledge lives in `docs/js/source.js` and the data it points to, `docs/data/actions.json` among them. The source configuration holds the product name and storage key, the collections, the IIIF manifest rule, the element suggestions, the ordered list of schemas, the person index with its reference forms, the place references, the text view settings and the definition of open work. The other modules know no edition and name neither product nor element names of the edition.

Rationale. A derivation for another edition replaces one file and the registry, and the generic modules can later move into the teiCrafter base.

Effect. The teiCrafter core imported this cut at `2db102b` and turned the source configuration into the edition folder of its edition contract. In this repository the edition is `docs/edition/edition.js` with the files it names ([what the edition configures](#what-the-edition-configures)), and the module map of the editor is the architecture of the core.

### ADR-003 CodeMirror 6 as a vendored bundle

Context. A textarea with a coloured layer behind it could not support underlined errors, suggestions, folding or selection actions at reasonable cost. Working in the source should feel like a desktop XML editor.

Choice. CodeMirror 6, bundled once with esbuild into `docs/vendor/codemirror/codemirror.js`, with the recipe in `docs/vendor/codemirror/build/`.

Rationale. CodeMirror 6 provides these functions, is MIT-licensed, and the teiCrafter base already uses it. Bundling keeps ADR-001 intact. A later move to Vite changes import paths only, because the editor configuration stays the same.

Effect. Editing, diagnostics and suggestions work. Colours inside the editor come from its theme in `docs/js/editor.js`, because CodeMirror's unlayered base styles override the layered application CSS.

Rejected. Monaco is heavier and weak on narrow screens. Ace and CodeMirror 5 are older technology. Structured editors such as Xonomy serve clicking more than typing.

### ADR-004 Git repository as backend

Context. Partners need to share edited files without a server of their own.

Choice. Editor and research data live in one repository. Saving writes into the file opened from the local clone, and the team divides documents and exchanges them by commit and push.

Rationale. Git versions every change, needs no infrastructure beyond GitHub or a self-hosted GitLab, and keeps the data in plain TEI.

Effect. Simultaneous editing of one file is not supported, which the team handles by dividing documents. Research data under `docs/data/` is exempt from line-ending conversion in `.gitattributes`, and the editor saves with the line endings of the opened file, so a commit shows only the edits on any platform. This follows the byte-fidelity rule of the teiCrafter base. How new line breaks, mixed endings and a byte order mark are handled since 2026-10-30 is stated under [data safety guarantees](#requirements-general-to-the-editor).

### ADR-008 Saving is always possible and the state is visible

Context. The teiCrafter base and the Wenzelsbibel derivation write only valid TEI. An editor who must stop in the middle of a correction would then lose the work or keep it outside the repository.

Choice. Operator, 2026-10-30: „Man muss schon immer speichern können, aber es muss irgendwie klar sein, was gültig ist. Wir müssen uns irgendwie visuell überlegen, dass man den Status vielleicht anzeigt.“ Saving never refuses. The state of the document, from not well-formed through well-formed, valid and free of open work to accepted, is shown in the editor, named in the save confirmation and listed per document on the project page.

Rationale. Interrupted work belongs in the repository, where Git keeps it. Visibility instead of a gate keeps the distinction between unfinished and finished files.

Effect. This departs deliberately from the fail-closed gate of the base. The derivation contract records it as a case, and on 2026-12-14 the core adopted saving in every state with a visible working state. Since 2026-10-30 a download, which cannot be confirmed, leaves the text marked unsaved (FR-07).

### ADR-011 The working state lives in revisionDesc

Context. ADR-006 distinguishes documents in progress from accepted ones, and ADR-008 requires the state to be visible.

Choice. Taken by the session as a reversible default on 2026-10-30, open to the operator's confirmation. `revisionDesc/@status` carries `draft` or `approved`, and acceptance adds a `change` naming who accepted and when. The checked state between them is computed by the editor and not stored.

Rationale. The state travels with the file, and Git shows an acceptance as a diff of the document itself, so no second list has to be kept in step.

Effect. Built with FR-16, where a missing `revisionDesc` counts as `draft` and acceptance creates it. The original date-only change can now include a pseudonymous editor (ADR-018). The document index reads the status with `storedStatus` from `docs/js/state.js`, as the editor does, so the list shows accepted documents without opening them. Writing `draft` back when a text changed since its acceptance is saved (FR-15) was taken by the session as a reversible default on 2026-10-31 after the operator asked to implement the review's proposals, so the stored status never outlives the text it was given to. A dated `change` for the withdrawal is not written.

### ADR-012 The text view hides markup on the same editor state

Context. The operator asked for a reading view without visible XML, and the plan named three options, hiding tags inside the code editor, a separate rendered view, and a structured editor. The operator answered on 2026-10-30 on the open points. On the first view: „Nein, XML zuerst“. On lines: „Ja, bei HTR möchte man schon die Zeilen haben. Sollte man nicht umschalten können und einfach beides haben können? ... Wenn ich Lines explizit annotiert habe, dann brauche ich die Lines. Wenn ich die nicht habe, dann brauche ich eher fließende.“ On places: „Nein, gleich mit“.

Choice. The text view is a presentation of the one CodeMirror state. A state field computes hidden ranges, which are drawn as replaced and treated as atomic, line classes for blocks and page lines, and marks for annotated passages and open work. A transaction filter lets through application edits (user event `app`), undo and redo, checks typing, pasting, dropping, replacing and deleting by the rules under [data safety guarantees](#requirements-general-to-the-editor), and refuses every other command. The mechanism lives in `docs/js/textview.js`, configured by `source.textView` in `docs/js/source.js` with the shown root element, the line, page and block elements, the mark labels and the badges, so the teiCrafter base and the Wenzelsbibel derivation can take it over. The answers above set the defaults of FR-19 and FR-20 and the place action of FR-22.

Rationale. One state keeps one text, one undo history and byte-exact saving without a conversion in either direction, so the data safety guarantees need no second proof. A rendered view would have needed a mapping back to the source for every edit.

Effect. Built with FR-19 to FR-22, unit tests on a state without a page and browser cases for annotation, undo across the switch, refusal, CRLF, layout and the malformed case.

### ADR-013 Annotation actions as data

Context. The operator decided on 2026-10-30 that the actions become a registry, so that a project can see and switch them and a later project ODD can be compared with them, and added the date action.

Choice. `docs/data/actions.json` lists per action its id, label, letter key, icon, element, attributes with their value lists, dialog (none, person, organisation, place or date), authority lookup, views, a suggest pattern and the HTR marker it resolves, as plain names, lists and patterns written as strings, without executable code. `docs/js/actions.js` reads and checks the registry, derives the open-work detectors, strips markers and writes elements and attributes. `docs/js/schema.js` reads element and attribute names, including attribute classes, from the RELAX NG text of the schema chosen from `source.schemas` (ADR-014), today TEI All, and an action the schema does not know is refused at load with its reason. The settings view of FR-24 edits switch, label and key and saves the file through the guarded path. The registry stays independent of any one schema, so a catalogue generated from the project ODD can later be compared with it name by name.

Rationale. A derivation changes its actions without code, the menu, dialogs, F8 notes and document index read one source, and refusing unknown markup at load keeps an action from writing what validation would reject.

Effect. `source.wraps` and `source.openWork` gave way to `openWorkFor(actions)` in `docs/js/source.js`, which the editor, the document index tool and the tests use. A switched-off action leaves its markers counted as open work, and F8 names the switch. The mark card takes its title, the attributes it shows and its dialog from the action that writes the element, and the place dialog writes through `wrap` like every other action.

### ADR-014 The strictest available schema, TEI All as the fallback

Context. The first validation of a session froze the editor for several seconds. A measurement on 2026-10-31 showed that the time went into compiling TEI All, a RELAX NG of about one megabyte, while validating a letter against the compiled schema took a fraction of a second. TEI All also allows almost everything, so a document valid against it says little about the edition's rules.

Choice. Operator, 2026-10-31: „Mit einem kleineren Schema könnten wir hier die Ladezeit verkürzen, weil wir nur das Schema verwenden, das man sozusagen verwenden möchte. Je strenger ein Schema ist, desto besser. Also TEI All wäre eigentlich der Fallback.“ `source.schemas` lists the schemas strictest first, and the editor validates against the first one that loads. The project schema is the RELAX NG generated from the ODD, and the ODD itself stays in SZD-split as source and documentation, since validation needs only the generated schema. TEI All is the last entry, marked as fallback. Validation and the compilation of the schema run in a module worker, which the editor asks to prepare the schema as soon as it starts.

Rationale. A strict schema is smaller, so it compiles faster, and it rejects what the edition does not allow. The worker keeps the interface responsive whatever the schema costs, and preparing it at start means the first validation usually finds it ready. The action registry is checked against the same schema, so an action the project schema forbids is refused.

Effect. Until SZD-split provides the ODD, the list holds TEI All alone and every valid result says that it was checked against the fallback. Constraints of the ODD that RELAX NG cannot express, such as Schematron rules, would need a separate check. Whether acceptance should require the project schema once it exists is open in [plan](plan.md#open-decisions-and-dependencies). The core decided on 2026-12-14 that every entry of its schema set runs, with a setting that marks an entry as fallback.

### ADR-016 Proposals are reviewed one by one, with the review recorded in @resp

Context. ADR-015 left open how the editor shows that an annotation came from an agent and how a person decides it. Research on 2026-10-31 compared the provenance contract of zbz-ocr-tei (decision E131 there, activities in `@resp` pointing to `respStmt`, verification bound to a person), the TEI Guidelines on `@resp`, `@cert` and `respStmt`, the proposal layer of the teiCrafter base and the review of suggestions in INCEpTION and Recogito.

Choice. Operator, 2026-10-31, accepting the recommendations. Proposals stay outside the text until a person decides each one. Accepting writes the markup with `@resp="#resp-agent-annotation #resp-editor-review"`, and the two roles are declared as `respStmt` in `titleStmt` on the first acceptance. There is one shared review role. A proposal that a person changes before accepting becomes the person's own annotation without `@resp`. A review is dated only in the review log, which the person saves beside the proposal file, next to the working copies. `@cert` keeps its meaning of an inferred date, and run metadata, the basis of each proposal and rejected proposals stay out of the TEI.

Rationale. Activities in `@resp` say who did what without an ordinal confidence scale, and they match the sister project, so both editions speak the same provenance language. Keeping proposals out of the text until accepted means a saved file never holds an undecided agent annotation, and a review cannot be claimed by the producer, since the editor alone writes the review role.

Effect. The header gains declarations in a part that SZD-split owns (ADR-010), so the project ODD has to allow `@resp` and `respStmt` there, and a Schematron rule should check that every `@resp` token resolves, since RELAX NG does not. The SZD agents identify persons and places themselves, unlike the closed candidate lists of zbz-ocr-tei, so the person's review is the only safeguard on an identification, and the card shows the producer's basis for it. The browser already checks local role targets independently of Schematron.

### ADR-018 A pseudonymous editor is recorded in the file on saving

Context. The operator asked on 2026-11-06 that a saved document shows who worked on it, pseudonymised. Git records the committer, but under the identity configured in each Git client, which is often a real name, and only for whole commits.

Choice. Operator request, form chosen in the session of 2026-11-06. Each browser holds a short code chosen by its user, such as `E01`, entered in a dialog on the first save or acceptance, changed later through the button „Kürzel“ in the header, and never a real name; the mapping from code to person stays with the project team. With a code set, saving declares it once as `<respStmt xml:id="editor-E01">` in `titleStmt` and adds one `<change when="…" who="#editor-E01">` per editor and day to `revisionDesc`, and an acceptance names the same `@who`. Without a code nothing is recorded. The working state in `revisionDesc/@status` is untouched by the work record (ADR-011).

Rationale. The record travels with the file into Git and into the edition, independent of the Git client, and the day granularity keeps the history readable while the Git diff shows what changed. A code restricted to letters, digits, hyphen and underscore is a valid part of an `xml:id` and cannot carry markup.

Effect. The declaration text and the identifier prefix live in `editorRecord` of `docs/js/source.js`, the edits in `workChangeEdits` of `docs/js/state.js`, and the browser check proves that saving changes nothing else and that a second save on the same day adds nothing. Who is behind a code, and whether a code is recorded per annotation as well, stay with the project. Git commits keep the identity of the Git client; a pseudonymous Git identity is a setting in that client.

## Requirements of the SZD edition

### Functional requirements of the edition

- FR-06: A marked name becomes `<persName ref="…">` pointing to the entry of the Stefan Zweig Digital person index, found while typing, or to the GND for persons outside the index (ADR-007), or marked without a reference as open work. Acceptance criterion: the saved file differs from the original only by the inserted elements.
- FR-22: The action Ort marks a selection as `placeName`. Where the registry configures a lookup, the dialog searches the GND type PlaceOrGeographicName through lobid-gnd on request. A chosen GND identifier becomes `@ref`, together with the GeoNames identifier the GND record links in `sameAs`, separated by a space, and without one the place is marked without `@ref` and shown as „noch nicht verknüpft“. Acceptance criterion: „Nizza“ without identifier becomes `<placeName>Nizza</placeName>`, „Berlin“ with a GND hit becomes `<placeName ref="http://d-nb.info/gnd/4005728-8">Berlin</placeName>`, and the saved file differs from the original by exactly these elements.
- FR-23: The action Datum wraps a selection in `date` after a dialog that proposes an ISO value read from German, English, French and Roman forms such as „4.Januar 1935“, „June 6th. 1944“, „10 Juillet 1939“, „18.VI.1930“, „Mai 1924“ and „4.1.1935“, and completes incomplete and relative forms such as „am 10.“, „27.6.44“ or „im Herbst“ from the date of the document named in its title, proposed as inferred, in one of three forms, exact or partial (`@when`), range (`@from`, `@to`) and uncertain span (`@notBefore`, `@notAfter`). A date inferred rather than read is marked `@cert="low"` where the action declares `@cert`. Words around the date are offered for trimming, though not pre-selected when digits are left outside, an unreadable selection opens with an empty field, and only values of the form YYYY, YYYY-MM or YYYY-MM-DD that exist in the calendar are written. Acceptance criterion: „den 4.Januar 1935.“ proposes `1935-01-04` for the part „4.Januar 1935“, `1935-13` is refused with a reason, and the saved letter stays valid against TEI All.
- FR-25: The action Organisation marks a selection as `orgName`, linked to the entry of the Stefan Zweig Digital organisation index found while typing, written as the GND of the entry or as the index URI for an entry without one, or to the GND type CorporateBody for bodies outside the index. Acceptance criterion: „Viking Press“ in the example letter offers the index entry first and becomes `<orgName ref="http://d-nb.info/gnd/10102943-3">Viking Press</orgName>`.

### Rules of the edition inside general requirements

These rules belong to the Stefan Zweig Digital edition, although the general requirements and decisions above name them. They stay here when the general half is replaced.

- FR-09. The registry `docs/edition/actions.json` holds the actions Person, Ort, Organisation, Datum, Streichung, Unsicher and Ergänzung. The HTR markers of szd-htr resolve as `~~x~~` to `<del>x</del>`, `x[?]` to `<unclear>x</unclear>` and `{x}` to `<add>x</add>`, and a name across a line break becomes one `persName` holding the `lb`.
- FR-10. Open work in this edition is the HTR markers of the wraps, the three kinds without an encoding rule yet, a standalone `[?]` or `[?n?]`, a gap `[...]` or `[...n...]` and a bracketed HTR remark such as `[Randnotiz links:]`, every `~~`, `{` or `}` the wraps leave unresolved, every person, organisation or place without `@ref` and every date without a value ([annotation](annotation.md)).
- FR-21. Persons carry a blue underline, places a double underline, dates a thin underline, deletions a strike, additions are raised, unclear readings a dotted underline and open work an orange dashed underline with a badge „?“ for an uncertain reading and „Lücke“ for a gap. The card names the identity from the person index of Stefan Zweig Digital or the GND, or „noch nicht verknüpft“.
- ADR-012. The operator's answers of 2026-10-30 set the defaults of this edition, XML first, lines where a document has `lb` and flowing text where it has none, and the place action from the start. The editorial rules for places stay with the SZD team and the operator.
- ADR-013. Which attributes the actions write by default, such as `add/@place`, `del/@rend`, `unclear/@reason` and the normalisation of dates, are editorial rules for the ODD of the edition and undecided.
- ADR-016. Accepting writes `@resp="#resp-agent-annotation #resp-editor-review"` and declares both roles as `respStmt` in `titleStmt`. The header part belongs to SZD-split (ADR-010), so the project ODD has to allow `@resp` and `respStmt` there, and a Schematron rule should check that every `@resp` token resolves. The SZD agents identify persons and places themselves, so the person's review is the only safeguard on an identification.
- ADR-018. The code is entered in a dialog on the first save or acceptance and declared as `<respStmt xml:id="editor-E01">`, with the prefix and the declaration text in `editorRecord` of the edition. The mapping from code to person stays with the SZD team.

### What the edition configures

The edition is the folder `docs/edition/` beside the documents in `docs/data/`, filled by the slots of the core's edition contract (`docs/core/edition.schema.json`). `docs/edition/edition.js` sets the language of the interface to German, since the core speaks English without the slot, the name, product name and storage key, the footer links of the published site, the document index, the four collections (ADR-009), the split of title and shelf mark, the IIIF manifest rule for GAMS objects, the date of a document from its title, the element suggestions, the schema list with TEI All of the core as fallback (ADR-014), the person and organisation registers with their reference forms (ADR-007), the GND and GeoNames lookups, each register and lookup with the German explanation the editor shows behind an (i) beside its search, the menu entry for any other element of the schema (`otherElements`), new documents from `docs/edition/template.tei.xml` with title, shelf mark and object id (`newDocument`), the text view settings, the definition of open work from the HTR markers of szd-htr (FR-10, [data](data.md#model)), the editor record (ADR-018) and the roles of the review (ADR-016). `docs/edition/lobid.js` holds the GND search through lobid-gnd and `docs/edition/gnd.js` the form of a GND identifier. The action registry `docs/edition/actions.json` holds the actions Person, Ort, Organisation, Datum, Streichung, Unsicher and Ergänzung and the letter parts Ort und Datum, Anrede, Gruß and Unterschrift in the registry form of the core (ADR-013), with the four values of `@cert` named in German for Datum and Unsicher, and their rules are in [annotation](annotation.md). The registers lie in `docs/edition/register/` and the logo of the footer in `docs/edition/`, each with its `NOTICE.md`.

The copy of the core under `docs/core/` and `docs/index.html`, the start page of the core, are never changed here. A newer core replaces both through `node tools/take-over-core.mjs PATH/TO/teiCrafter` ([plan](plan.md#taking-over-a-newer-core)).

### Epics and user stories

#### Epic 1: correcting and annotating a letter

##### Annotating a person

*As an editor who works through a machine-transcribed letter, I want to mark a name and link it to the person index of the edition, so that the person is identified in the TEI without typing markup.*

Validation: assumption (proxy: operator), effect observed in the operator's test on 2026-10-30, resolution by a project partner working on real letters.

Derivation:
- Requirement FR-06
- Interaction pattern [design](https://github.com/DigitalHumanitiesCraft/teiCrafter/blob/main/knowledge/design.md)
- Term [GND](INDEX.md#gnd)

##### Interrupting work at any point

*As an editor who has to stop in the middle of a document, I want to save it in whatever state it is and see clearly whether it is well-formed, valid and finished, so that I never lose work and nobody mistakes an unfinished file for a finished one.*

Validation: operator, 2026-10-30.

Derivation:
- Requirements FR-02, FR-03, FR-07, FR-15, FR-16
- Decisions [ADR-006](#adr-006-definition-of-done-and-two-working-states), [ADR-008](#adr-008-saving-is-always-possible-and-the-state-is-visible)

#### Epic 2: working with the team through Git

##### Dividing documents

*As a member of an edition team, I want to open a file from my clone, edit it and save it in place, so that I can commit and push my share while others work on other files.*

Validation: assumption (proxy: operator), stated as a requirement on 2026-10-30.

Derivation:
- Requirements FR-07, FR-14, NFR-01, NFR-03
- Decision [ADR-004](#adr-004-git-repository-as-backend)

### Person dialog

Purpose. Choosing the identity of a marked person (FR-06).

Data. The person index of Stefan Zweig Digital as a local file, and on request live results from lobid-gnd.

Interaction. The query is the selection without forms of address and HTR marker syntax. Typing searches the index at once, a button asks the GND as well, arrow keys move through both lists, a chosen result or a typed index or GND identifier fills the field, a preview shows the resulting markup, and applying inserts it.

Limits. Persons in neither the index nor the GND cannot be annotated with an identifier.

## Decisions of the SZD edition

### ADR-005 GND URIs in persName/@ref

Status. Superseded by [ADR-007](#adr-007-the-person-index-of-stefan-zweig-digital-as-the-person-source) on 2026-10-30. It wrote `https://d-nb.info/gnd/ID` found through lobid-gnd. What survives is the reason for the live request: a lookup goes to lobid.org only when the user searches, because looking up an identity is the editing act itself.

### ADR-006 Definition of done and two working states

Context. The project list, the save display and a later project rule set all need to know when a document counts as finished. The operator answered for letters, and the rule applies to every collection.

Choice. Operator, 2026-10-30: „Ein Brief ist fertig, wenn er formal wohlgeformt, gültig und genau ist und wenn er abgespeichert ist, also quasi abgenommen ist.“ A letter is either in progress or accepted. Well-formed, valid against TEI All and free of open HTR spots are machine-checkable conditions. Accuracy against the facsimile is a human judgement, and acceptance is the act that records it.

Rationale. Two states reflect the working status without a workflow engine, and the machine conditions let the editor offer acceptance only when they hold.

Effect. ADR-011 places the state in `revisionDesc`, and the editor offers acceptance only when the machine conditions hold (FR-16). Who may accept is open in [plan](plan.md#open-decisions-and-dependencies). The [local reference check](testing.md#local-references) contributes to readiness, not to the permission to save.

### ADR-007 The person index of Stefan Zweig Digital as the person source

Context. ADR-005 wrote GND URIs directly. The question who owns a person's identity was answered by research on 2026-10-30: Stefan Zweig Digital keeps its own person index (`o:szd.personen`, CC BY 4.0) with index identifiers, GND and Wikidata links, life dates and name variants, and its holdings point to it as `#SZDPER.n`. A check on 2026-10-31 corrected the full URI first recorded here: `persName/@ref` in the holdings carries only `#SZDPER.n` or a GND URI, and the GAMS RDF transform appends `@ref` to the index URI.

Choice. Annotation points to the index entry. The GND is the fallback for persons outside the index, written as `http://d-nb.info/gnd/ID` like the holdings. The index is prebuilt into `docs/edition/register/szd-persons.json` by `tools/build-person-index.mjs` and searched while typing, with forms of address ignored.

Rationale. The edition's own register carries persons without a GND record, corrects a wrong GND link in one place and is the form the Stefan Zweig Digital views resolve. A project register of our own would duplicate it. This supersedes ADR-005.

Effect. All three persons of the example letter, including the addressee whose GND search had failed on "Frau Meingast", are found in the index.

### ADR-009 Collections of the Stefan Zweig Digital holdings, one edition per derivation

Context. The operator asked for collections whose objects show their state and can be switched, and first considered a medieval manuscript as a second collection.

Choice. Operator, 2026-10-30: the SZD editor is developed as the real editor for the project and part of the Stefan Zweig Digital strategy, so editions are not mixed. Its collections follow the holdings, namely correspondence, life documents, works and the essay files, each with its own TEI profile. A medieval source becomes a derivation of its own when it is taken up.

Rationale. One source configuration per edition keeps ADR-002 intact, and the differing TEI profiles of the holdings already test the collection model.

Effect. Each collection is one folder under `docs/data/` (`korrespondenzen`, `lebensdokumente`, `werke`, `aufsatzablage`), and the document list groups by it. The example letter `o_szd.1222` stays at the root of `docs/data/`, where the checks open it through `?doc=`, and the working set records it under correspondence.

### ADR-010 Authority by part, starting from a working set

Context. szd-htr produces machine TEI for the four collections. Correcting it in a second place raises the question which copy is authoritative and how much enters the editor at first. SZD-split, the data repository of Stefan Zweig Digital, already holds the catalogue description of the same objects.

Choice. The import scope was taken by the session as a reversible default on 2026-10-30. A document imported from szd-htr is from then on corrected here, and szd-htr stays the producer of raw transcriptions without receiving corrections back. The first import is a working set of a small selection per collection, chosen for the variety of their TEI profiles. Authority is divided by part, as the operator decided on 2026-10-30 and SZD-split records in `knowledge/governance.md` (commit `d2da6db4` on its branch `gams-www-split`). SZD-split is authoritative for the TEI header and the catalogue description, this repository for the transcription body. Both parts are merged into one document and validated together against the project ODD (One Document Does it all, the TEI customisation format), which lives in SZD-split. Its generated RELAX NG schema and action catalogue are pinned in this repository, with a drift check against `docs/edition/actions.json`.

Rationale. One authoritative place per part avoids duplicate versions that drift apart, and the catalogue stays with the archive staff who curate it. A working set is enough to settle the editorial rules on cases before the whole holdings are imported.

Effect. The import and its provenance record are described in [data](data.md#sources). A rerun keeps files corrected here instead of overwriting them, and keeps the provenance row of a document whose source cannot be read this time. The imported file keeps the converter header. Header corrections belong in SZD-split. The [offline return](testing.md#offline-tei-return) builds a separate candidate with the catalogue header and checks it against TEI All. The ODD, the pinned schema and the drift check do not exist yet, so the editor checks against TEI All, the fallback of the schema list in the slot `schemas` of `docs/edition/edition.js` (ADR-014). Delivery to GAMS stays open with the [editorial work](plan.md#editorial-work-of-the-szd-team).

### ADR-015 An agentic layer beside the editor

Context. On 2026-10-31 four LLM agents, started from a coding harness, annotated working copies of letters in the background by the rules of [annotation](annotation.md), some by editing the TEI directly, some by driving the editor headless, one by proposing first and applying through the editor. They read the same files, registers and authority services the editor uses and are measured by the same checks.

Choice. Operator, 2026-10-31: „Wir haben jetzt dieses Tool, und wir können über den AI Harness jetzt auch hineingehen und Agents beauftragen, die im Hintergrund die Daten updaten und uns damit die Schnittstelle erlauben. Wir haben hier einen agentischen Layer, den wir verwenden und überprüfen können. […] Das ist eine zusätzliche Funktionalität, man muss es aber nicht so verwenden.“ Agents work on the files in the repository from outside the editor, and the editor is the place where a person reviews, corrects and accepts their work. The editor needs nothing from the agents and stays fully usable without them.

Rationale. Files in Git, rules in the knowledge base and machine checks that run outside the browser give an agent the same interface a person has, so no agent integration has to be built into the editor. The editor keeps what an agent cannot provide, the reading against the facsimile and the act of acceptance (ADR-006).

Effect. Agent results stay in working copies outside `docs/data/` until a person has reviewed them ([annotation](annotation.md#producer)). How the editor shows that an annotation came from an agent, and how a person accepts or rejects it, was left open here and is decided in [ADR-016](#adr-016-proposals-are-reviewed-one-by-one-with-the-review-recorded-in-resp).

### ADR-017 The application is served from docs/

Context. The operator decided on 2026-11-06 to make the repository public and to publish the editor through GitHub Pages. Served from the repository root, Pages would also deliver the knowledge base, the frozen evidence, the tools and the tests.

Choice. Operator, 2026-11-06. The application lives in `docs/`, and GitHub Pages publishes that folder. Since the takeover it holds `docs/index.html`, the copy of the core in `docs/core/`, the edition in `docs/edition/` and the documents in `docs/data/`. `knowledge/`, `evidence/`, `tools/` and `test/` stay at the repository root.

Rationale. GitHub Pages publishes either the root or `docs/` of a branch, so the second choice keeps the published site to what a reader of the editor needs, and internal notes, review evidence and working material are never served as pages.

Effect. ADR-001 holds inside `docs/`, which is served as the site root, so paths inside the application stay relative to it, such as `data/o_szd.1222.tei.xml` in the source configuration. Tools and tests stay at the root and address the application files under `docs/`. Research data under `docs/data/` keeps its exemption from line-ending conversion (ADR-004).
