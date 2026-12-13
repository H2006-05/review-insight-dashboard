import { spawn } from 'node:child_process'
import { setTimeout as delay } from 'node:timers/promises'
import { writeFile } from 'node:fs/promises'

const outputDir = new URL('.', import.meta.url)
const chromePath = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
const chrome = spawn(chromePath, [
  '--headless=new',
  '--disable-gpu',
  '--no-first-run',
  '--no-default-browser-check',
  '--remote-debugging-port=9222',
  '--user-data-dir=D:/ziranyuyan-jimozuoye/docs/report_assets/chrome-profile',
  'about:blank',
], { stdio: 'ignore' })

let socket
try {
  let version
  for (let attempt = 0; attempt < 40; attempt += 1) {
    try {
      version = await fetch('http://127.0.0.1:9222/json/version').then((response) => response.json())
      break
    } catch {
      await delay(250)
    }
  }
  if (!version) throw new Error('Chrome DevTools endpoint did not start')

  const target = await fetch('http://127.0.0.1:9222/json/new?http://127.0.0.1:5173/', { method: 'PUT' }).then((response) => response.json())
  socket = new WebSocket(target.webSocketDebuggerUrl)
  await new Promise((resolve, reject) => {
    socket.addEventListener('open', resolve, { once: true })
    socket.addEventListener('error', reject, { once: true })
  })

  let nextId = 0
  const pending = new Map()
  socket.addEventListener('message', (event) => {
    const message = JSON.parse(event.data)
    if (!message.id) return
    const callbacks = pending.get(message.id)
    if (!callbacks) return
    pending.delete(message.id)
    if (message.error) callbacks.reject(new Error(message.error.message))
    else callbacks.resolve(message.result)
  })

  function command(method, params = {}) {
    const id = ++nextId
    return new Promise((resolve, reject) => {
      pending.set(id, { resolve, reject })
      socket.send(JSON.stringify({ id, method, params }))
    })
  }

  async function evaluate(expression) {
    const result = await command('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })
    if (result.exceptionDetails) throw new Error(result.exceptionDetails.text)
    return result.result.value
  }

  async function waitFor(expression, label) {
    for (let attempt = 0; attempt < 100; attempt += 1) {
      if (await evaluate(expression)) return
      await delay(250)
    }
    throw new Error('Timed out waiting for ' + label)
  }

  async function click(expression, label) {
    const clicked = await evaluate('(() => { const element = (' + expression + '); if (!element) return false; element.click(); return true })()')
    if (!clicked) throw new Error('Could not find ' + label)
  }

  async function screenshot(name) {
    const { data } = await command('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true })
    const path = new URL(name, outputDir)
    await writeFile(path, Buffer.from(data, 'base64'))
  }

  await command('Page.enable')
  await command('Runtime.enable')
  await command('Emulation.setDeviceMetricsOverride', { width: 1440, height: 1000, deviceScaleFactor: 1, mobile: false })
  await command('Page.navigate', { url: 'http://127.0.0.1:5173/' })
  await waitFor("document.querySelector('.sidebar') && document.body.innerText.includes('NLP 服务已就绪')", 'overview and API status')
  await delay(500)
  await screenshot('overview-live.png')

  await click("[...document.querySelectorAll('.nav-item')].find((item) => item.innerText.includes('分析工作台'))", 'analysis workspace navigation')
  await waitFor("document.body.innerText.includes('运行分析')", 'batch analysis form')
  await click("[...document.querySelectorAll('button')].find((item) => item.innerText.includes('运行分析'))", 'run analysis button')
  await waitFor("document.querySelector('.results-table tbody tr')", 'batch results')
  await delay(350)
  await screenshot('batch-result.png')
  await click("[...document.querySelectorAll('button')].find((item) => item.innerText.includes('生成分析报告'))", 'generate report button')
  await waitFor("document.querySelector('.report-preview')", 'report preview')
  await delay(350)
  await screenshot('report-result.png')

  await click("[...document.querySelectorAll('.el-tabs__item')].find((item) => item.innerText.includes('关键词提取'))", 'keyword tab')
  await waitFor("document.body.innerText.includes('提取关键词')", 'keyword form')
  await click("[...document.querySelectorAll('button')].find((item) => item.innerText.includes('提取关键词'))", 'extract keywords button')
  await waitFor("document.querySelector('.keyword-results')", 'keyword results')
  await delay(350)
  await screenshot('keyword-result.png')

  await click("[...document.querySelectorAll('.el-tabs__item')].find((item) => item.innerText.includes('情感分类'))", 'sentiment tab')
  await waitFor("document.body.innerText.includes('分析情感')", 'sentiment form')
  await click("[...document.querySelectorAll('button')].find((item) => item.innerText.includes('分析情感'))", 'classify sentiment button')
  await waitFor("document.querySelector('.sentiment-result') && document.querySelector('.evaluation-strip')", 'sentiment result and evaluation')
  await delay(350)
  await screenshot('sentiment-result.png')

  console.log('Captured overview, batch, report, keyword and sentiment screenshots.')
} finally {
  try { socket?.close() } catch {}
  chrome.kill()
}
