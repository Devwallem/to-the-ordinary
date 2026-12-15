"""Regenerate the English front page and all twelve local reading guides."""

import argparse
import json
from html import escape
from pathlib import Path

import pymupdf as pdf

press = Path(__file__).resolve().parent
root = press.parent
repo = "https://github.com/Devwallem/to-the-ordinary"
order = ["en", "zh", "es", "fr", "ar", "ru", "hi", "bn", "pt", "id", "ja", "de"]
notes = json.loads((press / "welcome.json").read_text(encoding="utf-8"))
m = json.loads((root / "editions.json").read_text(encoding="utf-8"))
if set(notes) != set(order) or set(m) != set(order):
    raise ValueError("Check the language list")


def edition(lang):
    return f"editions/to-the-ordinary-{lang}"


def number(lang):
    with pdf.open(root / (edition(lang) + ".pdf")) as book:
        return len(book)


def title(lang, i):
    return (
        (root / f"chapters/{lang}/{i:02d}.md")
        .read_text(encoding="utf-8")
        .splitlines()[0][2:]
    )


def guide(lang, front=False):
    lead = "" if front else "../../"
    text = "chapters/en/" if front else ""
    extra = notes[lang]
    meta = m[lang]
    pages = number(lang)

    def switch(code):
        display = m[code][9]
        if code == lang:
            return f"**{display}**"
        target = "README.md" if code == "en" else f"chapters/{code}/README.md"
        return f"[{display}]({lead}{target})"

    sep = " · "
    picker = "<br>\n".join(
        sep.join(switch(x) for x in row) for row in (order[:6], order[6:])
    )
    file = lead + edition(lang)
    space = "" if lang == "ja" else " "
    actions = sep.join(
        [
            f"[**{meta[7]}**]({file}.md)",
            f"[PDF · {pages}{space}{extra['pages']}]({file}.pdf)",
            f"[{extra['pair']}]({lead}editions/reader.html)",
        ]
    )
    rows = [
        '<div align="center">',
        picker,
        f'<a href="{file}.pdf"><img src="{lead}art/cover-{lang}.png" width="198" alt="{escape(meta[0])} · Astra6.3"></a>',
        "# " + meta[0],
        f"**Astra6.3**　·　{meta[1]}",
        actions,
        "</div>",
        "> " + extra["hello"],
        extra["atEleven"],
        extra["predict"],
        "**" + extra["question"] + "**",
        "## " + extra["start"],
    ]
    paths = zip((1, 7, 9, 10), extra["paths"], strict=True)
    rows.append("\n".join(f"- [{word}]({text}{num:02d}.md)" for num, word in paths))
    rows.append("## " + meta[3])
    chapters = []
    for i in range(11):
        label = meta[4] if i == 0 else meta[5] if i == 10 else f"{i:02d}"
        chapters.append(f"- {label} · [{title(lang, i)}]({text}{i:02d}.md)")
    rows.extend(
        [
            "\n".join(chapters),
            f"[**{extra['pair']}**]({lead}editions/reader.html)　{extra['offline']}",
            f"<details>\n<summary>{escape(extra['twelve'])}</summary>",
        ]
    )
    selection = []
    for code in order:
        dest = lead + edition(code)
        selection.append(
            f"- {m[code][9]} · [{m[code][0]}]({dest}.pdf) · [Markdown]({dest}.md)"
        )
    rows.extend(
        [
            "\n".join(selection),
            "</details>",
            "## " + extra["story"],
            extra["origin"],
            extra["notes"],
            sep.join(
                [
                    f"[{meta[6]}]({lead}SOURCES.md)",
                    f"[{extra['time']}]({lead}study/README.md)",
                    f"[{extra['editor']}]({lead}EDITORIAL.md)",
                    f"[{extra['press']}]({lead}press/README.md)",
                    f"[{extra['feedback']}]({repo}/issues/new)",
                ]
            ),
        ]
    )
    return "\n\n".join(rows) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for code in [None, *order]:
        dest = (
            root / "README.md"
            if code is None
            else root / "chapters" / code / "README.md"
        )
        output = guide(code or "en", front=code is None)
        if args.check:
            if dest.read_text(encoding="utf-8") != output:
                raise ValueError(f"Rebuild {dest} with home.py")
        else:
            dest.write_text(output, encoding="utf-8")
    print("English home and 12 chapter guides, each with 11 language switches")
