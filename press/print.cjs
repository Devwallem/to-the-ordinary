// Offline typesetting. All files read by the print engine are local.
const fs = require('node:fs')
const path = require('node:path')
const {pathToFileURL} = require('node:url')
const {chromium} = require('playwright')
const read = file => fs.readFileSync(file, 'utf8')
const metadata = JSON.parse(read('../editions.json'))
const refs = JSON.parse(read('../sources.json'))
const layout = read('layout.html')

async function build() {
  const launch = {headless:true, args:['--allow-file-access-from-files']}
  if (process.env.CHROMIUM) launch.executablePath = process.env.CHROMIUM
  const browser = await chromium.launch(launch)
  try {
    for (const lang of process.argv.slice(2)) {
      if (!Object.hasOwn(metadata, lang)) throw new Error('Unknown language ' + lang)
      const src = Array.from({length:11}, (_, i) => {
        const name = String(i).padStart(2, '0') + '.md'
        return read('../chapters/'+lang+'/'+name).trim().split(/\n\s*\n/).map(t=>t.trim())
      })
      const payload = JSON.stringify({lang, m:metadata[lang], refs, src})
      const markup = layout.replace('/*payload*/', () => payload.replace(/</g, '\\u003c'))
      const out = path.resolve('tmp/pdfs', lang)
      fs.writeFileSync(out+'.html', markup)
      const page = await browser.newPage()
      const errors = []
      await page.route('**/*', route => {
        const scheme = new URL(route.request().url()).protocol
        return scheme === 'file:' ? route.continue() : route.abort()
      })
      page.on('pageerror', e => errors.push(e.message))
      page.on('console', m => { if (m.type()==='error') errors.push(m.text()) })
      await page.goto(pathToFileURL(out+'.html').href, {waitUntil:'load'})
      const report = await page.evaluate(() => typeset())
      fs.writeFileSync(out+'.json', JSON.stringify(report,null,2))
      if (report.qa.length || errors.length) {
        throw new Error(JSON.stringify({lang, layout:report.qa, errors}))
      }
      await page.pdf({path:out+'-raw.pdf', preferCSSPageSize:true, printBackground:true,
                      outline:false, tagged:true, margin:{top:'0',left:'0',right:'0',bottom:'0'}})
      await page.close()
      console.log(lang, report.n, 'pages')
    }
  } finally {
    await browser.close()
  }
}

build().catch(error => { console.error(error); process.exitCode = 1 })
