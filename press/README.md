# Building the book

[Read the book](../README.md) · [Time-use data](../study/README.md) · [中文](#重排阅读本)

The eleven source files for each language live under `chapters/<language>/00.md` through `10.md`. The [front matter](../editions.json), [sources](../sources.json) and [reading guides](welcome.json) supply the other text. The publishing tools do not call a translation service.

## Set up the press

Start in the repository root on macOS or Linux with Python 3.12, Node.js 22 or later, npm and curl. The first installation needs a network connection. Once the [pinned fonts](fonts.json), Chromium and packages are installed, the press can run offline.

```sh
cd press
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
npm install
npx playwright install chromium
python prepare.py
python book.py --proof en zh
```

The proof command leaves the books in the repository untouched and saves new samples to `press/tmp/proofs/`. For an existing Chromium installation, set `CHROMIUM` to the executable. A different browser build can change line breaks. Dates and internal identifiers can affect file hashes.

## Build and check

From `press/`, run the following to rebuild the books and reading guides from their sources. Omit the language codes to rebuild all twelve PDFs. The guides read the final page counts, so build them last.

```sh
python book.py
python manuscript.py
python reader.py
python home.py
```

To check the published files without replacing them, run these commands in the same directory.

```sh
python book.py --check
python manuscript.py --check
python reader.py --check
python home.py --check
node reader/test.cjs
```

- [book.py](book.py) combines the vector plates and typeset pages. It checks bylines, links, fonts and destinations. The cover images in `art/` are rendered from the finished books.
- [manuscript.py](manuscript.py) produces twelve standalone Markdown texts, each with internal links between citations and notes.
- [reader.py](reader.py) packages the offline parallel reader. [The browser test](reader/test.cjs) checks narrow and wide layouts, paragraph alignment, the three figures and source links. The reader uses the browser's preferred language when supported and defaults to English otherwise. Settings are local to the open page.
- [home.py](home.py) generates the English front page and language guides. Update [welcome.json](welcome.json) before rebuilding the guides. Each guide links to the other eleven languages.

## Editing conventions

Separate paragraphs with blank lines. Use a single hash for chapter titles, two for section headings, a greater-than sign for epigraphs, double asterisks for emphasis and numbers in square brackets for citations. Keep paragraph breaks aligned across languages. After structural changes, check figure positions in both the print and browser templates. The current layout expects eleven parts and forty sources. Update the bibliography and any numbered references in figures when changing the source order.

---

# 重排阅读本

[返回全书](../README.md) · [数据与算法](../study/README.md)

书稿只有一套。每种语言按顺序读取 `chapters/语言代码/00.md` 至 `10.md`。封面、扉页、手记与图例从 [editions.json](../editions.json) 读取，来源从 [sources.json](../sources.json) 读取。封面窗景、扉页花饰与封底星盘由本目录的矢量图脚本绘制。

## 安装与出样

下面是 macOS 或 Linux 的示例，使用 Python 3.12、Node.js 22 或更新版本、npm 与 curl。在仓库根目录执行。首次安装需要网络。准备好字体、排版依赖和浏览器后，可以离线重排。

```sh
cd press
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
npm install
npx playwright install chromium
python prepare.py
python book.py --proof zh en
```

`--proof` 将校样放在 `press/tmp/proofs/`。不带该参数时，校验通过的 PDF 会替换 `editions/` 下的对应文件。不写语言代码便处理所有语言。只检查已发布的文件时可运行 `python book.py --check`，无需浏览器和本地字体。已有兼容的 Chromium 时可设置环境变量 `CHROMIUM` 指向可执行文件。浏览器版本和字体环境都可能影响换行。发布日期、文件内部编号等也可能改变二进制校验和。

- `prepare.py` 按 [字体清单](fonts.json) 从锁定的 Google Fonts 提交取得字体，核对 SHA-256。上游许可证链接见清单。静态字重使用本地名称，字形来自 Noto 与 Cormorant Garamond。字体缓存和中间文件不会进入版本库。
- `plates.py` 用 ReportLab 制作矢量底图。`print.cjs` 用 Playwright 和 Chromium 载入本地字体与书稿，生成 PDF 和分页报告。排版时只准浏览器读取本地文件。
- `book.py` 加入底图、目录和分级书签，核对正文注号序列、书末网址、内部目标、字形和页数。校验不替代译文审读，也不确认每个外部网站一直在线。

## 修改这一本书时

排版模板使用本书的 Markdown 子集。各段间空一行，篇题用一个井号，小节用两个井号，题辞以 `> ` 开始，强调用双星号，注号用方括号和阿拉伯数字。一段为分页的最小单位。过长的段落应按语义分段。目录的页码、分级书签和来源旁的返回页码会重新生成。重排各语种正式 PDF 也会更新对应首页的封面图。

本模板为十一篇、四十条来源编排。新加文献或改动顺序时，还要同步调整 [网页来源表](../SOURCES.md)、各语种注号、时间图所引的第 31 至 33 条来源及模板中的文献分页。图中的复算结果对应 [time.csv](../study/time.csv)，更换数据时需重新计算并核对图文。页数变化后，要更新首页及各语种分章首页的页数。

`editions.json` 每个语言的数组按零起始下标分组。0–9 是标题、扉页、目录、在线阅读入口、书末定位及语言名，10–12 是手记，13–21 是回顾页，22–30 是时间利用图。外语正文、图注和手记由作者逐语种编写，排印工具不调用翻译服务。

## 单文件阅读本

在仓库根目录运行。前四条命令只用 Python 标准库。最后一条使用上文安装的 Playwright，在浏览器断网情况下检查交互与排版。

```sh
python3 press/reader.py
python3 press/reader.py --check
python3 press/manuscript.py
python3 press/manuscript.py --check
node press/reader/test.cjs
python3 press/home.py
python3 press/home.py --check
```

- 十二种语言都提供 Markdown 合卷。[中文合卷](../editions/to-the-ordinary-zh.md)将各篇串起来，包含目录、引文与回链。回链返回每条来源第一次出现的地方。阅读器对 Markdown 内嵌锚点的支持各不相同。
- [离线对读本](../editions/reader.html)须先下载，用支持 JavaScript 的现代浏览器打开。语言、字号和夜间模式可在页首切换。目录在小屏左上角，阿拉伯语在右上角。窄屏时同一段的两种文字上下排列。打开时优先使用浏览器支持的语言，找不到匹配时选用英语。关闭页面后不保存设置或选择。书中使用系统字体，阅读罕见字形或设备尚未支持的文字可用内嵌字体的 PDF。
- 正文、注释、界面和图表都在这一个 HTML 文件中。只有主动打开文献才会离开本地页面。全书按段对齐，第四章的游泳课、第六章的两种概率和第八章的时间调查使用主语言。前两个是思想试验，时间图由原始九行数据计算。
- 各语言的界面文案在 [labels.tsv](reader/labels.tsv)。若调整正文段落顺序，请同步核对 [reader.py](reader.py) 和 [app.js](reader/app.js) 里三张图的位置。校验程序逐章检查标题、题辞、正文、强调和注号是否对应，在单语与对读布局比对显示文字、目录、注释和回链。
- 英文首页及十二份分章导读由 [home.py](home.py) 生成。修改[多语文案](welcome.json)或重排 PDF 导致页数变化后，运行此程序即可更新。
