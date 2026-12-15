"""Typeset one or more reading editions and test the output before replacing it."""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

import pymupdf as pdf
from pypdf import PdfReader

here = Path(__file__).resolve().parent
root = here.parent
tmp = here / "tmp" / "pdfs"
meta = json.loads((root / "editions.json").read_text(encoding="utf-8"))
refs = json.loads((root / "sources.json").read_text(encoding="utf-8"))


def require(predicate, *details):
    if not predicate:
        raise ValueError(details)


def notes(lang):
    chapters = [
        (root / "chapters" / lang / f"{i:02}.md").read_text(encoding="utf-8")
        for i in range(11)
    ]
    return re.findall(r"\[(\d+)\]", "\n".join(chapters))


def inspect(lang, file):
    with pdf.open(file) as doc:
        reader = PdfReader(file)
        require(len(reader.pages) == len(doc), lang, "page count")
        require(doc.metadata["title"] == meta[lang][0], lang, "title")
        require(len([x for x in doc.get_toc() if x[0] == 1]) == 17, lang, "bookmarks")
        require(doc.metadata["author"] == "Astra6.3", lang, "PDF author")
        dedication = "".join(doc[1].get_text().split())
        if lang in {"zh", "en"}:
            require(
                dedication == "Astra6.3" + "".join(meta[lang][2].split()),
                lang,
                "dedication",
            )
        urls, destinations = set(), {}
        for page in doc:
            visible = "".join(page.get_text().split())
            require("Astra6.3" in visible, lang, page.number + 1, "byline")
            for span in page.get_texttrace():
                require(
                    not any(g[1] == 0 for g in span["chars"]),
                    lang,
                    page.number + 1,
                    "missing glyph",
                )
            for link in page.get_links():
                if "uri" in link:
                    require(link["uri"].startswith("https://"), lang, link)
                    urls.add(unquote(link["uri"]))
                else:
                    require(0 <= link.get("page", -1) < len(doc), lang, link)
                    if link.get("nameddest"):
                        destinations[link["nameddest"]] = link["page"]
        needed = {p + n for n in refs for p in ("ref", "src")} | {
            f"ch{i}" for i in range(11)
        }
        require(
            needed.issubset(destinations),
            lang,
            "missing targets",
            needed - set(destinations),
        )
        require(urls == {ref[2] for ref in refs.values()}, lang, "external links")
        require(notes(lang) == notes("zh"), lang, "note sequence")
        for n in refs:
            require(
                destinations["src" + n] < destinations["ref" + n], lang, n, "backlink"
            )
        print(
            lang,
            len(doc),
            "pages,",
            len(doc.get_toc()),
            "bookmarks,",
            len(urls),
            "sources checked",
            flush=True,
        )


def finish(lang, plates, dest):
    info = json.loads((tmp / f"{lang}.json").read_text(encoding="utf-8"))
    staged = tmp / f"{lang}-final.pdf"
    with pdf.open(tmp / f"{lang}-raw.pdf") as doc:
        require(len(doc) == info["n"] and not info["qa"], lang, info["qa"])
        for n, i in [(0, 0), (1, 1), (len(doc) - 1, 2)]:
            page = doc[n]
            page.show_pdf_page(page.rect, plates, i, overlay=False)
            page.insert_link(
                {
                    "kind": pdf.LINK_GOTO,
                    "from": page.rect,
                    "page": 3 if n == 1 else 2,
                    "to": pdf.Point(0, 0),
                }
            )
        titles = []
        for head, pg in info["outline"]:
            titles.append([1, head, pg, 0.0])
            end = next((p for _, p in info["outline"] if p > pg), len(doc) + 1)
            for _, sub, loc, y in info["subheads"]:
                if pg <= loc < end:
                    titles.append([2, sub, loc, float(max(0, y - 30))])
        doc.set_toc(titles, collapse=1)
        m = meta[lang]
        doc.set_metadata(
            {
                "title": m[0],
                "author": "Astra6.3",
                "subject": m[1],
                "keywords": m[9] + " · 2026",
                "creator": "Astra6.3 | To Ordinary People",
                "producer": "Astra6.3",
            }
        )
        doc.xref_set_key(doc.pdf_catalog(), "Lang", "(" + lang + ")")
        doc.xref_set_key(doc.pdf_catalog(), "PageLayout", "/OneColumn")
        doc.save(staged, garbage=4, deflate=True, use_objstms=1)
    inspect(lang, staged)
    staged.replace(dest)
    if dest.parent == root / "editions":
        with pdf.open(dest) as doc:
            doc[0].get_pixmap(matrix=pdf.Matrix(1.6, 1.6)).save(
                root / "art" / f"cover-{lang}.png"
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Inspect existing PDFs only"
    )
    parser.add_argument(
        "--proof", action="store_true", help="Write to press/tmp/proofs"
    )
    parser.add_argument(
        "languages", nargs="*", help="Codes from editions.json. Default: all"
    )
    args = parser.parse_args()
    langs = args.languages or list(meta)
    if set(langs) - set(meta):
        parser.error("Unknown language code")
    target = here / "tmp" / "proofs" if args.proof else root / "editions"

    def filename(lang):
        return target / f"to-the-ordinary-{lang}.pdf"

    if args.check:
        for lang in langs:
            inspect(lang, filename(lang))
        return
    target.mkdir(exist_ok=True, parents=True)
    tmp.mkdir(exist_ok=True, parents=True)
    os.chdir(here)
    for font in json.loads(Path("fonts.json").read_text(encoding="utf-8")):
        require(Path(f"fonts/{font}.ttf").is_file(), "Run prepare.py first")
    require(
        len(refs) == 40 and set(notes("zh")) == set(refs),
        "Check numbered sources in this edition",
    )
    subprocess.run([sys.executable, "plates.py"], check=True)
    subprocess.run(["node", "print.cjs", *langs], check=True)
    with pdf.open(tmp / "plates.pdf") as plates:
        for lang in langs:
            finish(lang, plates, filename(lang))


if __name__ == "__main__":
    main()
