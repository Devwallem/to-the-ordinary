"""Bind the 12 parallel texts and notes into one offline reading copy."""

import argparse
import base64
import csv
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

here = Path(__file__).resolve().parent
root = here.parent
assets = here / "reader"
dest = root / "editions" / "reader.html"


def read(path):
    return path.read_text(encoding="utf-8")


def read_labels(langs):
    with (assets / "labels.tsv").open(encoding="utf-8", newline="") as src:
        rows = csv.DictReader(src, delimiter="\t")
        if set(rows.fieldnames) != {"key", *langs}:
            raise ValueError("Language columns in labels.tsv")
        labels = {lang: {} for lang in langs}
        for row in rows:
            if None in row or not all(row.values()):
                raise ValueError(row)
            for lang in langs:
                if row["key"] in labels[lang]:
                    raise ValueError(row["key"])
                labels[lang][row["key"]] = row[lang]
    return labels


def minutes():
    data = {}
    with (root / "study" / "time.csv").open(encoding="utf-8", newline="") as src:
        for row in csv.DictReader(src):
            mean = Decimal(row["minutes_if_active"])
            rate = Decimal(row["percent_active"]) / 100
            data[row["group"], row["activity"]] = float(mean * rate)
    return [[data[g, a] for a in ("paid", "unpaid")] for g in ("M", "F")]


def analyze(src):
    def block(line):
        if "\n" in line or line.count("**") % 2:
            raise ValueError(line)
        kind = next((p for p in ["# ", "## ", "> "] if line.startswith(p)), "")
        return kind, line.count("**"), re.findall(r"\[(\d+)\]", line)

    return [[block(p) for p in chapter] for chapter in src]


def compile_book():
    meta = json.loads(read(root / "editions.json"))
    refs = json.loads(read(root / "sources.json"))
    for _, _, url in refs.values():
        parts = urlsplit(url)
        if parts.scheme != "https" or not parts.hostname:
            raise ValueError(url)
    texts = {}
    for lang in meta:
        texts[lang] = [
            re.split(r"\n\s*\n", read(root / "chapters" / lang / f"{i:02}.md").strip())
            for i in range(11)
        ]
    master = analyze(texts["zh"])
    notes = [n for ch in master for _, _, nums in ch for n in nums]
    if set(notes) != set(refs) or len(notes) != 41:
        raise ValueError("Check the sources in the book")
    for lang, text in texts.items():
        if analyze(text) != master or len(meta[lang]) != 31:
            raise ValueError(f"Review section and note alignment for {lang}")
    # These are the three paragraph breaks immediately preceding a figure.
    for ch, pos, start in [
        (4, 21, "甲班照常学"),
        (6, 10, "两场游戏"),
        (8, 24, "只看有酬劳动"),
    ]:
        if not texts["zh"][ch][pos].startswith(start):
            raise ValueError(f"Review the placement of figure {ch}")
    return {
        "meta": meta,
        "refs": refs,
        "texts": texts,
        "ui": read_labels(meta),
        "times": minutes(),
    }


def build():
    book = compile_book()
    data = json.dumps(book, ensure_ascii=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    script = read(assets / "app.js")
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    page = (
        read(assets / "page.html")
        .replace("<!--STYLE-->", read(assets / "style.css"))
        .replace("<!--SCRIPT-->", script)
        .replace("SCRIPT_HASH", digest)
        .replace("<!--BOOK-->", data)
    )
    return page.encode("utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--check", action="store_true", help="Check the released copy only"
    )
    args = cli.parse_args()
    expected = build()
    if args.check:
        if dest.read_bytes() != expected:
            raise SystemExit(
                "reader.html differs from the source. Run python reader.py"
            )
        print("Matched all texts, figures, notes and interface files")
    else:
        dest.write_bytes(expected)
        print(f"Wrote {dest.name} ({len(expected):,} bytes)")
