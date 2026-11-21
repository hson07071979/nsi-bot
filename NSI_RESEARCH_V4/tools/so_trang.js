// Vẽ từng trang của index.html trong jsdom (giờ đóng băng, không mạng) và in chữ của từng trang ra JSON.
// node so_trang.js <index.html> <host> <out.json> [trang1,trang2,...]
// host chứa "nsi-quantri" → vai quản trị (laQuanTri), còn lại → vai khách.
const fs = require('fs');
const { JSDOM, VirtualConsole } = require('jsdom');
const [, , IN, HOST, OUT, DS] = process.argv;
const KHACH = ['hieusuat', 'chuong', 'danhmuc', 'watchlist', 'boloc', 'bieudo', 'nganh'];
const QT = ['kiemdinh', 'tongquan', 'backtest', 'dongtien', 'hethong', 'bangchung', 'sotay', 'chandoan', 'homnay', 'cohoi', 'hieuqua'];
const pages = DS ? DS.split(',') : (/nsi-quantri/.test(HOST) ? KHACH.concat(QT) : KHACH);
const T0 = Date.parse('2026-11-22T10:00:00+07:00');   // Chủ nhật — ngoài phiên, kết quả ổn định
const vc = new VirtualConsole(); const errs = [];
vc.on('jsdomError', e => errs.push(String((e.detail && e.detail.stack) || e.stack || e).split('\n').slice(0, 2).join(' | ').slice(0, 300)));
const dom = new JSDOM(fs.readFileSync(IN, 'utf8'), {
  url: 'https://' + HOST + '/', runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc,
  beforeParse(w) {
    const RD = w.Date; let t = T0;
    class FD extends RD { constructor(...a) { if (a.length) super(...a); else super(t); } static now() { return t; } }
    w.Date = FD; w.Math.random = () => 0.42;
    w.fetch = () => Promise.reject(new Error('offline'));
    w.matchMedia = () => ({ matches: false, addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {} });
    w.scrollTo = () => {}; w.HTMLElement.prototype.scrollIntoView = () => {};
    w.HTMLCanvasElement.prototype.getContext = () => new Proxy({}, { get: () => () => ({}) });
    w.ResizeObserver = class { observe() {} disconnect() {} };
    w.IntersectionObserver = class { observe() {} disconnect() {} };
    w.Audio = class { play() { return Promise.resolve(); } };
    try { w.localStorage.clear(); } catch (e) {}
  } });
const w = dom.window;
setTimeout(() => {
  const out = {};
  for (const p of pages) {
    try { w.eval(`go(${JSON.stringify(p)})`); } catch (e) { out[p] = 'LỖI: ' + String(e).slice(0, 200); continue; }
    const n = w.document.getElementById('pg-' + p);
    out[p] = n ? (process.env.HTML ? n.innerHTML : n.textContent.replace(/\s+/g, ' ').trim()) : '(không có trang)';
  }
  const hdr = w.document.querySelector('header'); out._header = hdr ? hdr.textContent.replace(/\s+/g, ' ').trim() : '';
  fs.writeFileSync(OUT, JSON.stringify({ host: HOST, quanTri: !!w.eval('laQuanTri()'), trang: out, loi: errs }, null, 1));
  console.log(HOST, 'quản trị=' + w.eval('laQuanTri()'), 'lỗi JS=' + errs.length, Object.entries(out).map(([k, v]) => k + ':' + v.length).join(' '));
  process.exit(0);
}, 3000);
