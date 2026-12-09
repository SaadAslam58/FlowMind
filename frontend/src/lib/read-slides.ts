/**
 * Read the text of a PowerPoint (.pptx) file in the browser.
 *
 * A .pptx file is really a ZIP folder of XML files:
 *     ppt/slides/slide1.xml, slide2.xml, ...        the slides
 *     ppt/notesSlides/notesSlide1.xml, ...          the speaker notes
 * The text sits in <a:t> tags, grouped in paragraphs (<a:p>).
 *
 * Reading it here means a big slide deck (with pictures) never has to be uploaded;
 * only its text goes to the backend.
 */

import JSZip from "jszip";

const DRAWING_NS = "http://schemas.openxmlformats.org/drawingml/2006/main";

function slideNumber(path: string): number {
  return Number(/(\d+)\.xml$/.exec(path)?.[1] ?? 0);
}

/** Lines of text in one slide XML: one line per paragraph. */
function paragraphs(xml: string): string[] {
  const doc = new DOMParser().parseFromString(xml, "application/xml");
  const lines: string[] = [];
  for (const p of Array.from(doc.getElementsByTagNameNS(DRAWING_NS, "p"))) {
    const text = Array.from(p.getElementsByTagNameNS(DRAWING_NS, "t"))
      .map((t) => t.textContent ?? "")
      .join("")
      .trim();
    if (text) lines.push(text);
  }
  return lines;
}

export async function readSlides(file: File): Promise<{ text: string; slides: number }> {
  let zip: JSZip;
  try {
    zip = await JSZip.loadAsync(file);
  } catch {
    throw new Error("This doesn't look like a PowerPoint (.pptx) file. Old .ppt files: save as .pptx first.");
  }

  const slidePaths = Object.keys(zip.files)
    .filter((path) => /^ppt\/slides\/slide\d+\.xml$/.test(path))
    .sort((a, b) => slideNumber(a) - slideNumber(b));

  if (slidePaths.length === 0) throw new Error("No slides were found in this file.");

  const parts: string[] = [];
  for (const path of slidePaths) {
    const n = slideNumber(path);
    const lines = paragraphs(await zip.files[path].async("string"));

    const notesFile = zip.files[`ppt/notesSlides/notesSlide${n}.xml`];
    // Speaker notes, without the lone slide number PowerPoint puts in them.
    const notes = notesFile ? paragraphs(await notesFile.async("string")).filter((line) => !/^\d+$/.test(line)) : [];

    if (lines.length || notes.length) {
      parts.push(
        [`Slide ${n}:`, ...lines, ...(notes.length ? ["Speaker notes:", ...notes] : [])].join("\n"),
      );
    }
  }

  return { text: parts.join("\n\n"), slides: slidePaths.length };
}
