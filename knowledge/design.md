---
title: Design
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
  name: Design template
  version: 0.3
  url: https://dhcraft.org/Promptotyping/templates/design.md
topics: ["[[Scholar-Centered Design]]"]
related: [specification, testing]
---

# Design

The editor is a working tool for long sessions in the source, closer to a desktop XML editor than to a publication site, and its interface gives the source and the image the space while controls stay compact. Since the takeover the interface is the one of the teiCrafter core, copied unchanged into `docs/core/`, so its design attitude, design system and interaction patterns are described in the [design of the core](https://github.com/DigitalHumanitiesCraft/teiCrafter/blob/main/knowledge/design.md). The description of the editor as it ran here before the takeover remains in this document at commit `2db102b`. This document holds what the Stefan Zweig Digital edition sets in that interface.

## Requirements of the operator on the interface

The operator's requirements of 2026-10-30 on the documents dialog, the action menu and the actions dialog concern the interface of the core. Their one home, with the status of each read in the code of the core, is the [design of the core](https://github.com/DigitalHumanitiesCraft/teiCrafter/blob/main/knowledge/design.md#requirements-carried-over-from-the-szd-editor). The verbatim quotes remain in this document at commit `2db102b`. The attributes that the actions write by default are editorial rules of this edition ([rules of the edition](specification.md#rules-of-the-edition-inside-general-requirements)).

## Design of the SZD edition

The interface is German, set by the slot `language`, since the core speaks English without it, and speaks the edition's terms. The labels and descriptions of the four collections come from the slot `collections` of `docs/edition/edition.js`, the labels, letter keys and icons of the actions from the action registry `docs/edition/actions.json`, and the mark labels and badges of the text view, such as „?“ for an uncertain reading and „Lücke“ for a gap, from the slot `textView`, and the explanations behind the (i) beside the register and GND searches from the slots `registers` and `authorities` ([specification](specification.md#what-the-edition-configures)). The counter's tooltip names the kinds of open work the edition counts, here the HTR output of szd-htr still in the text. A saved document records the pseudonymous code entered through the „Kürzel“ button (ADR-018). The footer of the published site links Digital Humanities Craft with its logo, the GitHub repository and the imprint, through the slot `footer`. The logo is a file of the edition under the rights its `NOTICE.md` states.

The edition depends on the core for every colour, layout and interaction, so a defect of the interface seen here is reported to the core and corrected there.

## Connection to the action layer

The rules for agents are in [AGENTS.md](../AGENTS.md).
