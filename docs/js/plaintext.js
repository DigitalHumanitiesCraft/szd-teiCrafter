// A TEI document from a plain-text transcription, by fixed rules and without
// a model: every line becomes a line of the body behind an lb, a blank line
// starts a paragraph, a page separator starts a page. Nothing is read into
// the text, so the transcription can be recovered from the result character
// for character, and what the transcription marks as uncertain stays open
// work for the editor. The header comes from the source configuration.

/** A line that only separates pages: a form feed, or three or more hyphens or equals signs. */
const PAGE_SEPARATOR = /^\s*(?:\f|-{3,}|={3,})\s*$/;

/** @param {string} text */
export const escapeText = (text) => text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

/**
 * The pages of a transcription, each a list of paragraphs, each a list of
 * lines. Line ends of any kind are read; a form feed inside a line also
 * separates pages. Blank lines at the edges of a page carry nothing.
 * @param {string} text
 * @returns {string[][][]}
 */
export function pagesOf(text) {
  const lines = text
    .replace(/^﻿/, "")
    .replace(/\f/g, "\n\f\n")
    .split(/\r\n|\r|\n/);
  /** @type {string[][][]} */
  const pages = [[]];
  let paragraph = /** @type {string[] | null} */ (null);
  for (const line of lines) {
    if (PAGE_SEPARATOR.test(line)) {
      pages.push([]);
      paragraph = null;
    } else if (!line.trim()) {
      paragraph = null;
    } else {
      if (!paragraph) {
        paragraph = [];
        /** @type {string[][]} */ (pages.at(-1)).push(paragraph);
      }
      paragraph.push(line);
    }
  }
  // A separator before the first or after the last line starts no empty page.
  const filled = pages.filter((p) => p.length);
  return filled.length ? filled : [[]];
}

/**
 * @param {string} text the transcription
 * @param {{
 *   header: (facts: { title: string, id: string }) => string,
 *   division?: (id: string) => string,
 *   title?: string,
 *   id?: string,
 * }} options `header` returns the teiHeader with whatever follows it before
 *   `text`, `division` the opening tag of the div that holds the body
 * @returns {string} a well-formed TEI document with LF line ends
 */
export function teiFromPlainText(text, { header, division = () => "<div>", title = "", id = "" }) {
  const body = [];
  pagesOf(text).forEach((paragraphs, index) => {
    body.push(`      <pb n="${index + 1}"/>`);
    for (const lines of paragraphs) {
      body.push("      <p>", ...lines.map((line) => `        <lb/>${escapeText(line)}`), "      </p>");
    }
  });
  return [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<TEI xmlns="http://www.tei-c.org/ns/1.0">',
    header({ title: escapeText(title.trim()), id }),
    "  <text>",
    "    <body>",
    `      ${division(id)}`,
    ...body,
    "      </div>",
    "    </body>",
    "  </text>",
    "</TEI>",
    "",
  ].join("\n");
}

/**
 * The transcription a generated document holds, for the proof that nothing
 * was lost: paragraphs separated by a blank line, pages by a form feed line.
 * @param {string} xml a document as teiFromPlainText writes it
 */
export function plainTextOf(xml) {
  const body = /<body>([\s\S]*)<\/body>/.exec(xml)?.[1] ?? "";
  const out = [];
  for (const line of body.split("\n")) {
    const lb = /^\s*<lb\/>(.*)$/.exec(line);
    if (lb) out.push(lb[1].replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&"));
    else if (/^\s*<pb\b/.test(line) && out.length) out.push("\f");
    else if (/^\s*<\/p>/.test(line)) out.push("");
  }
  while (out.at(-1) === "") out.pop();
  // The blank line a paragraph end leaves before a page separator is dropped.
  return out.filter((line, i) => !(line === "" && out[i + 1] === "\f")).join("\n");
}
