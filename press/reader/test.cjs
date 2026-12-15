// Run from any directory after installing Playwright in press/.
const assert = require("node:assert/strict");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const {chromium} = require("playwright");

async function check() {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM, headless:true});
  try {
    const url = pathToFileURL(path.join(__dirname, "../../editions/reader.html")).href;
    const page = await browser.newPage({offline:true, locale:"en-US", viewport:{width:1366,height:850}});
    const errors = [];
    page.on("request", r => { if (r.url() !== url) errors.push(r.url()); });
    page.on("pageerror", e => errors.push(e.message));
    page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
    page.setDefaultTimeout(5000);
    await page.goto(url);
    assert.deepEqual(errors, []);
    const show = async hash => {
      await page.evaluate(hash => { location.hash = hash; }, hash);
      await page.waitForSelector(`#rail a[href="#${hash}"][aria-current]`,{state:"attached"});
    };

    // Exercise the controls as well as the renderer.
    assert.equal(await page.inputValue("#first"), "en");
    await page.selectOption("#first", "zh");
    await page.selectOption("#other", "en");
    await page.click("#flip");
    assert.equal(await page.inputValue("#first"), "en");
    assert.equal(await page.inputValue("#other"), "zh");
    await page.click("#flip");
    await page.click("#rail a[href='#4']");
    for (const [choice, correct] of [[1,11],[2,15],[0,10]]) {
      await page.click(`[data-lesson="${choice}"]`);
      assert.equal(await page.textContent(".total b"), correct + " / 20");
    }
    await show(6);
    await page.focus("#rounds");
    await page.keyboard.press("End");
    assert.equal(await page.textContent("#won"), "95.8%");
    assert.equal(await page.textContent("#kept"), "4.2%");
    await page.keyboard.press("Home");
    assert.equal(await page.textContent("#won"), "10%");
    await show(8);
    assert.deepEqual(await page.locator(".track span").allTextContents(), ["243.2", "75.6", "169.3", "175.4"]);
    await page.locator(".ref").first().click();
    await page.waitForSelector("#note[open] a.external");
    await page.keyboard.press("Escape");
    await page.waitForSelector("#note:not([open])",{state:"attached"});
    await show(11);
    await page.locator("#p40 > a").click();
    await page.waitForSelector('#rail a[href="#10"][aria-current]');
    await page.setViewportSize({width:320,height:648});
    await page.click("#open");
    await page.click('#contents a[href="#1"]');
    await page.waitForSelector('#p0 h1');
    await page.waitForSelector('#contents:not([open])',{state:"attached"});
    await page.click("#theme");
    await page.click("#larger");
    await page.click("#smaller");
    assert.deepEqual(errors, []);

    for (const [width, dual, scale] of [[320,false,5],[390,true,0],[880,true,0],[1366,true,0]]) {
      await page.setViewportSize({width,height:800});
      const bad = await page.evaluate(({dual,scale}) => {
        const problems = [];
        const report = reason => problems.push(`${first} ${chapter}: ${reason}`);
        function geometry() {
          if (document.documentElement.scrollWidth > innerWidth + 1) report("overflow");
          for (const el of document.querySelectorAll(".track span,header,.total,.cell,.gauge,.source,.choices")) {
            if (el.scrollWidth > el.clientWidth + 2) report(`overflow ${el.className} ${el.scrollWidth}/${el.clientWidth}`);
          }
          if (/undefined|\uFFFD/.test(page.textContent)) report("missing text");
        }
        for (const lang of languages) {
          first = lang;
          other = dual ? (first === "zh" ? "en" : "zh") : "";
          size = scale;
          for (chapter = 0; chapter < 12; chapter++) {
            printChapter();
            geometry();
            if (chapter === 11) {
              const links = Array.from(page.querySelectorAll(".source"));
              if (links.length !== 40) report("source count");
              for (const row of links) {
                const n = row.id.slice(1);
                const [c,i] = row.lastElementChild.hash.slice(1).split(".");
                if (!texts[first][c][i].includes("[" + n + "]")) report("backlink " + n);
                if (row.querySelector(".external").getAttribute("href") !== refs[n][2]) report("URL " + n);
              }
              continue;
            }
            const editions = dual ? [first,other] : [first];
            for (const [col,lang] of editions.entries()) {
              const source = texts[lang][chapter];
              source.forEach((para, i) => {
                const el = document.getElementById("p"+i).children[col];
                const expected = para.replace(/^(?:#|##|>) /,"").replaceAll("**","");
                if (el.lastElementChild.textContent !== expected || el.lang !== locale(lang) ||
                    el.dir !== dir(lang)) report(`${lang} block ${i}`);
              });
            }
          }
        }
        return problems;
      },{dual,scale});
      assert.deepEqual(bad, []);
      console.log(width, dual ? "parallel" : "single", "12 languages OK");
    }
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
}

check().catch(e => { console.error(e); process.exitCode = 1; });
