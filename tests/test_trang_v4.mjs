// Chạy thử mọi tab của trang /port V4 với một gói dữ liệu (không trình duyệt): bắt lỗi lúc chạy, không chỉ cú pháp.
// Dùng: node tests/test_trang_v4.mjs [goi.json]  — không có gói thì dùng gói rỗng tối thiểu.
import fs from 'fs'
const html = fs.readFileSync(new URL('../port/trang_v4.html', import.meta.url), 'utf8')
const js = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(x => x[1]).join('\n').replace(/fetch\('\/port\/v4\/data'[\s\S]*$/, '')
const goi = process.argv[2] ? JSON.parse(fs.readFileSync(process.argv[2], 'utf8'))
  : { ro: { ma: [], phien_ban: 1 }, ma: {}, pheu: {}, hang_cho: [], tom_tat: { kho_bctc: {} }, mau_thuan: [], pheu_so: [], tam_soat: {}, so_v4: {} }
const el = () => ({ innerHTML: '', textContent: '', classList: { add() {}, remove() {} }, value: '', addEventListener() {}, style: {} })
const dom = {}
const $ = s => (dom[s] ||= el())
const f = new Function('document', 'window', 'D0', js + `
  D = D0; D.hang_cho_v4 = D0.hang_cho || []
  const out = {}
  for (const t of ['ho_so', 'top20', 'pitch8', 'tam_soat5', 'mau_thuan']) { TAB = t; ve(); out[t] = $('#tab').innerHTML.length }
  const m = (D.ro.ma || [])[0]; if (m) { mo(m); out.drawer = $('#drb').innerHTML.length }
  return out`)
const r = f({ querySelector: $, getElementById: id => $('#' + id), addEventListener() {} }, {}, goi)
for (const [k, v] of Object.entries(r)) if (!(v > 0)) { console.error('tab rỗng/hỏng:', k); process.exit(1) }
console.log('trang V4 ok:', JSON.stringify(r))
