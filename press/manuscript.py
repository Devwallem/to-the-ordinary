"""Build standalone Markdown reading copies, with a table of contents and linked notes."""

import argparse
import re

from reader import compile_book, root

repo = "https://github.com/Devwallem/to-the-ordinary"
groups = {
    "zh": "组别",
    "en": "Group",
    "fr": "Groupe",
    "pt": "Grupo",
    "es": "Grupo",
    "ja": "区分",
    "de": "Gruppe",
    "ar": "الفئة",
    "ru": "Группа",
    "hi": "समूह",
    "bn": "গোষ্ঠী",
    "id": "Kelompok",
}


def tabulate(lang, m, times):
    def fmt(n):
        val = f"{n:.1f}"
        return (
            val.replace(".", ",")
            if lang in ("de", "es", "fr", "pt", "ru", "id")
            else val
        )

    table = [
        "| " + " | ".join([groups[lang], *m[26:29]]) + " |",
        "| --- | ---: | ---: | ---: |",
    ]
    for group, (a, b) in zip(m[24:26], times):
        table.append(f"| {group} | {fmt(a)} | {fmt(b)} | {a + b:.0f} |")
    if lang == "zh":
        caption = "参与者平均用时乘以该组参与率。分项保留一位小数，合计先相加再取整。"
    elif lang == "ja":
        caption = (
            "各活動の参加者の平均時間に参加率を掛けた。合計は足してから四捨五入した。"
        )
    else:
        # Of the three sentences in the PDF, only the second refers to bar length.
        sentences = re.split(r"(?<=[.।])\s+", m[29])
        if len(sentences) != 3:
            raise ValueError(f"Check the table caption in {lang}")
        caption = sentences[0] + " " + sentences[-1]
    caption += ("" if lang in {"zh", "ja"} else " ") + m[30].replace("图中", "表中")
    source = "复算代码与口径" if lang == "zh" else "CSV · Python"
    return [
        "## " + m[22],
        m[23],
        "\n".join(table),
        caption + f" [{source}]({repo}/tree/main/study)",
    ]


def manuscript(lang, data):
    m = data["meta"][lang]
    chapters = data["texts"][lang]
    titles = [m[4], *[f"{n:02}" for n in range(1, 10)], m[5]]
    if lang == "zh":
        titles[1:10] = [f"第{n}章" for n in "一二三四五六七八九"]
    heads = [title + " · " + blocks[0][2:] for title, blocks in zip(titles, chapters)]
    links = [f"- [{head}](#ch{i})" for i, head in enumerate(heads)]
    links.append(f"- [{m[6]}](#refs)")
    seen = {}

    def cite(match):
        n = match[1]
        dest = "" if n in seen else f'<a id="cite{n}"></a>'
        seen.setdefault(n, i)
        return f"{dest}<sup>[〔{n}〕](#ref{n})</sup>"

    book = [
        "# " + m[0],
        "## " + m[1],
        "**Astra6.3　·　2026 年 12 月**" if lang == "zh" else "**Astra6.3 · 2026**",
        m[2],
        "## " + m[3],
        "\n".join(links),
    ]
    for i, blocks in enumerate(chapters):
        book.extend(["---", f'<a id="ch{i}"></a>', "# " + heads[i]])
        book.extend(re.sub(r"\[(\d+)\]", cite, para) for para in blocks[1:])
        if i == 8:
            book.extend(tabulate(lang, m, data["times"]))
        if i == 9:
            book.extend(
                [
                    "## " + m[13],
                    f"**{m[14]}**　{m[16]}",
                    f"**{m[15]}**　{m[17]}",
                    "\n".join("- " + q for q in m[18:21]),
                    "> " + m[21],
                    "## " + m[10],
                    m[11],
                    "> " + m[12],
                ]
            )
    book.extend(["---", '<a id="refs"></a>', "# " + m[6], m[8]])
    if set(seen) != set(data["refs"]):
        raise ValueError("Unmatched references")
    for n, (title, note, url) in data["refs"].items():
        back = "回正文" if lang == "zh" else chapters[seen[n]][0][2:]
        book.extend(
            [
                f'<a id="ref{n}"></a>',
                f"**〔{n}〕** [{title}]({url})　[↩ {back}](#cite{n})",
            ]
        )
        if lang == "zh":
            book.append(note)
    md = "\n\n".join(book) + "\n"
    targets = re.findall(r'<a id="(\w+)">', md)
    if len(targets) != len(set(targets)) or set(targets) != set(
        re.findall(r"\]\(#(\w+)\)", md)
    ):
        raise ValueError("Broken links in the manuscript")
    return md


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="Check released copies only")
    args = cli.parse_args()
    data = compile_book()
    for lang in data["meta"]:
        text = manuscript(lang, data)
        out = root / "editions" / f"to-the-ordinary-{lang}.md"
        if args.check:
            if out.read_text(encoding="utf-8") != text:
                raise SystemExit(
                    f"{out.name} differs from source. Run python manuscript.py"
                )
        else:
            out.write_text(text, encoding="utf-8")
        print(lang, len(text), "characters, links and notes checked")
