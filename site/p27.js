/* ==========================================================================
   p27 — XEM NHANH, ĐÁNH DẤU MÃ, BIỂU ĐỒ VỐN TƯƠNG TÁC (24/12/2026)
   Chỉ là lớp giao diện: đọc số đã có (D.lookup, D.candles, sổ lệnh), không tính tín hiệu, không đụng chuông.
     1. thẻ xem nhanh một mã: điện thoại = ngăn kéo từ dưới lên, máy tính = thẻ nổi khi rê chuột vào mã
     2. đánh dấu mã (☆) lưu trên máy người xem, hiện ở thanh tìm và đầu trang Theo dõi
     3. biểu đồ vốn: đổi khoảng thời gian, kéo để xem từng ngày, mỗi vạch bên dưới là một lệnh đã đóng
     4. vạch chọn trượt trên menu, số việc phải làm trên nút Chuông, phím / để tìm mã
   Hàm dùng chung để ở ngoài IIFE vì p8/p9/p10/p17 gọi tới.
   ========================================================================== */
const itChuyenDong = () => !!(window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches);
const _luu = { doc(k) { try { const v = JSON.parse(localStorage.getItem(k) || '[]'); return Array.isArray(v) ? v : []; } catch (e) { return []; } },
               ghi(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* chế độ riêng tư */ } } };
const maDanhDau = () => _luu.doc('nsi_sao').filter(s => /^[A-Z0-9]{3,4}$/.test(s));
function nhoMaVuaXem(sym) { _luu.ghi('nsi_gan', [sym, ..._luu.doc('nsi_gan').filter(x => x !== sym)].slice(0, 6)); }
const MA_QUEN = ['VNM', 'FPT', 'HPG', 'VCB', 'MWG', 'VIC', 'MBB', 'SSI'];      // khách chưa đăng nhập: gợi ý mã quen thuộc, không lộ mã đang chờ mua
const _khachXem = () => typeof laKhach === 'function' && typeof KHOA_KHACH !== 'undefined' && KHOA_KHACH && laKhach();
function maChoMua() {
  if (_khachXem()) return MA_QUEN;
  // sắp đủ trong phiên trước, rồi tới danh sách theo dõi xếp theo điểm
  const hit = ((typeof LIVE !== 'undefined' && LIVE.data && LIVE.data.hits) || []).filter(h => ['MUA', 'MUA_DO', 'SAP_DU'].includes(h.level) && !h.khong_mua).map(h => h.sym);
  const wl = ((D.watchlist || {}).members || []).filter(m => m.status === 'đạt').sort((a, b) => b.score - a.score).map(m => m.sym);
  return [...new Set([...hit, ...wl])];
}
function nhomGoiY() {
  const a = maDanhDau(), b = _luu.doc('nsi_gan').filter(x => !a.includes(x)), c = maChoMua().filter(x => !a.includes(x) && !b.includes(x));
  return [['Bạn đánh dấu', a.slice(0, 8)], ['Vừa xem', b.slice(0, 4)], [_khachXem() ? 'Mã quen thuộc' : 'Đang chờ điểm mua', c.slice(0, 5)]];
}
/* Nến nhúng trong trang là giá CHƯA điều chỉnh: ngày chia cổ tức / phát hành thêm giá tụt quá biên độ sàn.
   Gặp bước nhảy như vậy thì kéo phần trước về cùng thang, để đường nhỏ không vẽ ra một cú rơi không có thật. */
const _bien = sym => ({ HNX: .105, UPCOM: .155, HOSE: .075 })[String(((D.lookup || {})[sym] || {}).exch || '').toUpperCase()] || .155;
function nenSach(sym, n) {
  const b = (((D.candles || {})[sym] || {}).bars || []).slice(-n), bd = _bien(sym), out = b.map(x => [x[0], x[4]]); let k = 1;
  for (let i = b.length - 2; i >= 0; i--) { const r = b[i + 1][4] / b[i][4]; if (Math.abs(r - 1) > bd) k *= r; out[i][1] = b[i][4] * k; }
  out.chinh = k !== 1; return out;
}
/* % thay đổi: ưu tiên số trong phiên của bộ quét, không có thì hai phiên gần nhất của nến trong trang */
function doiGia(sym) {
  const h = ((typeof LIVE !== 'undefined' && LIVE.data && LIVE.data.hits) || []).find(x => x.sym === sym);
  if (h && h.pct != null) return +h.pct;
  const b = nenSach(sym, 2);
  return b.length > 1 && !b.chinh ? (b[1][1] / b[0][1] - 1) * 100 : null;
}
const _pc = (x, d = 2) => x == null ? '' : (x > 0 ? '+' : x < 0 ? '−' : '') + Math.abs(x).toFixed(d).replace('.', ',') + '%';
const _ngay = d => d ? d.split('-').reverse().join('/') : '';

/* ---------- đường giá nhỏ ---------- */
function duongNho(sym, n, W, H) {
  const b = nenSach(sym, n);
  if (b.length < 5) return '';
  const v = b.map(x => x[1]), lo = Math.min(...v), hi = Math.max(...v), k = hi - lo || 1;
  const X = i => i * W / (v.length - 1), Y = y => 4 + (hi - y) * (H - 8) / k;
  const d = v.map((y, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(y).toFixed(1)).join('');
  return `<svg class="dgn" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true"><path class="nen" d="${d}L${W} ${H}L0 ${H}Z"/><path class="net" d="${d}" vector-effect="non-scaling-stroke"/></svg>`;
}

/* ---------- 1. thẻ xem nhanh ---------- */
function nutSao(sym) {
  const co = maDanhDau().includes(sym);
  return `<button type="button" class="sao${co ? ' co' : ''}" data-sao="${esc(sym)}" aria-pressed="${co}" aria-label="${co ? 'Bỏ đánh dấu' : 'Đánh dấu'} ${esc(sym)}">
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m12 3.6 2.6 5.3 5.8.85-4.2 4.1 1 5.8L12 16.9l-5.2 2.75 1-5.8-4.2-4.1 5.8-.85Z"/></svg></button>`;
}
function theMa(sym) {
  const x = (D.lookup || {})[sym] || {}, gia = typeof giaMoiNhat === 'function' ? giaMoiNhat(sym) : x.price, p = doiGia(sym);
  const cam = (typeof danhMuc === 'function' ? danhMuc() : []).find(y => y.sym === sym);
  const b = nenSach(sym, 60);
  const o = (t, v) => v == null || v === '' ? '' : `<div><dt>${t}</dt><dd>${v}</dd></div>`;
  return `<div class="tmdau">${typeof logoMa === 'function' ? logoMa(sym, 40) : ''}
      <div class="tmten"><b>${esc(sym)}</b><span>${esc(x.name || '')}</span></div>${nutSao(sym)}</div>
    <div class="tmgia"><b>${gia ? dec(gia) : '—'}</b>${p == null ? '' : `<span class="${p >= 0 ? 'pos' : 'neg'}">${_pc(p)}</span>`}
      <span class="muted tmngay">${b.length ? (b.chinh ? '60 phiên, giá điều chỉnh' : '60 phiên gần nhất') : 'nghìn đồng'}</span></div>
    ${b.length ? `<div class="tmbd" data-sym="${esc(sym)}">${duongNho(sym, 60, 340, 92)}<i></i></div>` : ''}
    ${cam ? `<div class="ctstate"><b>Hệ thống đang cầm</b> <span class="muted">— mua ${_ngay(cam.entry)}${cam.pnl == null ? '' : `, hiện <b class="${cam.pnl >= 0 ? 'pos' : 'neg'}">${_pc(+cam.pnl)}</b>`}</span></div>`
      : (typeof dongTrangThaiMa === 'function' ? dongTrangThaiMa(sym) : '')}
    <dl class="tmso">${o('Điểm chất lượng', x.score != null ? dec(x.score, 1) + '/100' : null)}${o('Sức mạnh giá', x.rs != null ? dec(x.rs, 0) + '/99' : null)}${o('Thanh khoản', x.gtgd != null ? dec(x.gtgd, 1) + ' tỷ' : null)}</dl>
    <button type="button" class="btn tmmo" data-mo="${esc(sym)}">Mở biểu đồ và phân tích</button>`;
}
function ganTheMa(goc) {     // kéo trên đường giá nhỏ để xem giá từng ngày
  goc.querySelectorAll('.tmbd').forEach(o => {
    const b = nenSach(o.dataset.sym, 60), v = b.map(x => x[1]), lo = Math.min(...v), hi = Math.max(...v), vach = o.querySelector('i');
    const nhan = goc.querySelector('.tmngay'), cu = nhan.textContent;
    const di = e => { const r = o.getBoundingClientRect(), i = Math.max(0, Math.min(v.length - 1, Math.round((e.clientX - r.left) / r.width * (v.length - 1))));
      vach.style.opacity = 1; vach.style.transform = `translate(${i / (v.length - 1) * r.width}px,${(4 + (hi - v[i]) * 84 / ((hi - lo) || 1)) / 92 * r.height}px)`;
      nhan.textContent = `${_ngay(b[i][0])}: ${dec(v[i])}`; };
    o.addEventListener('pointerdown', di); o.addEventListener('pointermove', di);
    const het = () => { vach.style.opacity = 0; nhan.textContent = cu; };
    o.addEventListener('pointerleave', het); o.addEventListener('pointercancel', het);
  });
}
function moMa(sym) { dongXemNhanh(); try { openChart(sym); if (typeof nsiChonMa === 'function') nsiChonMa(sym, 'trang'); } catch (e) {} }

/* kéo một ngăn xuống để đóng. Chỉ bắt đầu kéo khi ngăn đang ở đầu nội dung, để cuộn bên trong vẫn chạy. */
function keoDong(hop, dong) {
  let y0 = null, dy = 0, t0 = 0;
  hop.addEventListener('touchstart', e => { y0 = hop.scrollTop <= 0 && !e.target.closest('.tmbd') ? e.touches[0].clientY : null; dy = 0; t0 = Date.now(); }, { passive: true });
  hop.addEventListener('touchmove', e => {
    if (y0 == null) return;
    dy = e.touches[0].clientY - y0;
    if (dy <= 0) { hop.style.transform = ''; return; }
    if (e.cancelable) e.preventDefault();
    hop.style.transition = 'none'; hop.style.transform = `translateY(${dy}px)`;
  }, { passive: false });
  const tha = () => { if (y0 == null) return; hop.style.transition = ''; hop.style.transform = '';
    if (dy > 90 || (dy > 30 && dy / (Date.now() - t0) > .5)) dong(); y0 = null; };
  hop.addEventListener('touchend', tha); hop.addEventListener('touchcancel', tha);
}
let _xn = null, _xnTruoc = null;
function xemNhanh(sym) {
  if (!_xn) {
    _xn = document.createElement('div'); _xn.id = 'theMa'; _xn.className = 'xn';
    _xn.innerHTML = '<div class="xn-nen"></div><div class="xn-hop" role="dialog" aria-modal="true" aria-label="Xem nhanh mã" tabindex="-1"><div class="dngan-keo"></div><div class="xn-trong"></div></div>';
    document.body.appendChild(_xn);
    _xn.querySelector('.xn-nen').onclick = dongXemNhanh;
    keoDong(_xn.querySelector('.xn-hop'), dongXemNhanh);
  }
  nhoMaVuaXem(sym);
  const t = _xn.querySelector('.xn-trong'); t.innerHTML = theMa(sym) + '<button type="button" class="xn-dong" data-xndong="1">Đóng</button>'; ganTheMa(t);
  _xnTruoc = document.activeElement;
  void _xn.offsetWidth; _xn.classList.add('on'); document.body.style.overflow = 'hidden';
  _xn.querySelector('.xn-hop').focus({ preventScroll: true });
}
function dongXemNhanh() {
  anTheNoi();
  if (!_xn || !_xn.classList.contains('on')) return;
  _xn.classList.remove('on'); document.body.style.overflow = '';
  if (_xnTruoc && _xnTruoc.focus) _xnTruoc.focus({ preventScroll: true });
}
/* máy tính: rê chuột vào mã 0,35 giây -> thẻ nổi cạnh mã; bấm vẫn mở Chi tiết mã như cũ */
let _tn = null, _tnHen = 0;
function anTheNoi() { clearTimeout(_tnHen); if (_tn) _tn.classList.remove('on'); }
function hienTheNoi(o) {
  if (!o.isConnected || !(D.lookup || {})[o.dataset.ma]) return;
  if (!_tn) { _tn = document.createElement('div'); _tn.className = 'tnoi'; document.body.appendChild(_tn);
    _tn.onmouseenter = () => clearTimeout(_tnHen); _tn.onmouseleave = () => { _tnHen = setTimeout(anTheNoi, 120); }; }
  _tn.innerHTML = theMa(o.dataset.ma); ganTheMa(_tn);
  const r = o.getBoundingClientRect(), w = 372, h = _tn.offsetHeight;
  _tn.style.left = Math.max(12, Math.min(innerWidth - w - 12, r.right + 14)) + 'px';
  _tn.style.top = Math.max(12, Math.min(innerHeight - h - 12, r.top - 40)) + 'px';
  _tn.classList.add('on');
}

/* ---------- 2. đánh dấu mã ---------- */
function khoiDanhDau() {
  const ds = maDanhDau().filter(s => (D.lookup || {})[s]);
  if (!ds.length) return '';
  return `<h2>Mã bạn đánh dấu (${ds.length})</h2><div class="dd">${ds.map(s => { const p = doiGia(s), x = D.lookup[s];
    return `<div class="ddo" role="button" tabindex="0" data-xem="${esc(s)}"><div><b>${esc(s)}</b><span class="lkbadge ${x.state}">${esc(x.label)}</span></div>
      <div class="ddg"><b>${dec(giaMoiNhat(s) || x.price)}</b>${p == null ? '' : `<span class="${p >= 0 ? 'pos' : 'neg'}">${_pc(p)}</span>`}</div>${duongNho(s, 60, 160, 34)}</div>`; }).join('')}</div>
    <p class="muted" style="margin:8px 0 0">Danh sách này chỉ lưu trên máy bạn đang dùng.</p>`;
}
function doiSao(sym) {
  const a = maDanhDau(), co = a.includes(sym);
  _luu.ghi('nsi_sao', co ? a.filter(x => x !== sym) : [sym, ...a].slice(0, 40));
  document.querySelectorAll('[data-sao]').forEach(b => { if (b.dataset.sao !== sym) return;
    b.classList.toggle('co', !co); b.setAttribute('aria-pressed', !co); b.setAttribute('aria-label', (co ? 'Đánh dấu ' : 'Bỏ đánh dấu ') + sym); });
  if (typeof window.nsiToast === 'function') window.nsiToast(co ? `Đã bỏ đánh dấu ${sym}` : `Đã đánh dấu ${sym}, xem lại ở trang Theo dõi`);
  veMaNhanh(); const k = document.getElementById('danhDau'); if (k) k.innerHTML = khoiDanhDau();
}
/* dải mã bấm nhanh cạnh ô tìm */
function veMaNhanh() {
  const o = document.getElementById('lkNhanh'); if (!o) return;
  const a = maDanhDau(), L = D.lookup || {};
  const ds = [...new Set([...a, ...maChoMua()])].filter(s => L[s]).slice(0, 10);
  const h = ds.map(s => { const p = doiGia(s);
    return `<button type="button" data-xem="${esc(s)}">${a.includes(s) ? '<i>★</i>' : ''}<b>${esc(s)}</b>${p == null ? '' : `<span class="${p >= 0 ? 'pos' : 'neg'}">${_pc(p, 1)}</span>`}</button>`; }).join('');
  if (o._h !== h) { o._h = h; o.innerHTML = h; }
}

/* ---------- 3. biểu đồ vốn ---------- */
function bieuDoVon(host, dl) {
  const { ngay, bot, vni } = dl, N = ngay.length;
  const viTri = {}; ngay.forEach((d, i) => { viTri[d] = i; });
  const LENH = dl.lenh.filter(t => viTri[t.exit] != null).map(t => ({ i: viTri[t.exit], t }));
  const KY = [['Tất cả', N], ['1 năm', 250], ['6 tháng', 125], ['3 tháng', 63]].filter(([, n], k) => !k || n < N);
  host.innerHTML = `<div class="bvdau"><div class="bvso" aria-live="off"></div>
      <div class="seg bvky" role="group" aria-label="Khoảng thời gian">${KY.map(([t, n], k) => `<button type="button" data-n="${n}" aria-pressed="${!k}"${k ? '' : ' class="on"'}>${t}</button>`).join('')}</div></div>
    <div class="bvkhung cham" tabindex="0" role="img"></div>
    <div class="bvlenh"></div>`;
  const $ = s => host.querySelector(s), khung = $('.bvkhung'), so = $('.bvso'), dong = $('.bvlenh');
  let S = null, W = 0, H = 0, P, chon = null, rf = 0;
  const NS = 'http://www.w3.org/2000/svg', mk = (t, a, c) => { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); if (c) c.appendChild(e); return e; };
  const dich = a => {        // miền trục cho khoảng bắt đầu ở phiên a
    let lo = 1e9, hi = -1e9;
    for (let i = a; i < N; i++) { const x = bot[i] / bot[a], y = vni[i] / vni[a]; lo = Math.min(lo, x, y); hi = Math.max(hi, x, y); }
    const d = (hi - lo) * .07 || .02; return { a, lo: lo - d, hi: hi + d, gb: bot[a], gv: vni[a] };
  };
  const X = i => P.l + (i - S.a) * (W - P.l - P.r) / (N - 1 - S.a || 1), Y = v => P.t + (S.hi - v) * (P.day - P.t) / (S.hi - S.lo);
  let E = {};
  function dung() {
    W = Math.max(280, khung.clientWidth); const hep = W < 560; H = hep ? 318 : 380;
    P = { l: 6, r: hep ? 46 : 58, t: 12, day: H - 88 };
    khung.innerHTML = ''; const svg = mk('svg', { viewBox: `0 0 ${W} ${H}` }, khung); svg.style.height = H + 'px';
    E = { luoi: mk('g', {}, svg), nen: mk('path', { class: 'bvn' }, svg), v: mk('path', { class: 'bvv' }, svg), b: mk('path', { class: 'bvb' }, svg), vach: mk('g', {}, svg),
      cot: mk('line', { class: 'bvc', y1: P.t, y2: H - 22 }, svg), db: mk('circle', { r: 5, class: 'bvdb' }, svg), dv: mk('circle', { r: 4, class: 'bvdv' }, svg) };
    ve();
  }
  function ve() {
    const a0 = Math.max(0, Math.floor(S.a)), buoc = Math.max(1, Math.floor((N - a0) / (W * 1.2)));
    let db = '', dv = ''; const them = i => { const k = db ? 'L' : 'M', x = X(i).toFixed(1); db += k + x + ' ' + Y(bot[i] / S.gb).toFixed(1); dv += k + x + ' ' + Y(vni[i] / S.gv).toFixed(1); };
    for (let i = a0; i < N - 1; i += buoc) them(i); them(N - 1);
    E.b.setAttribute('d', db); E.v.setAttribute('d', dv); E.nen.setAttribute('d', `${db}L${X(N - 1)} ${P.day}L${X(a0)} ${P.day}Z`);
    // lưới: mốc tròn theo %, nhãn bên phải để không đè đường
    const kh = (S.hi - S.lo) * 100, b = [1, 2, 5, 10, 20, 25, 50, 100, 200, 500].find(x => kh / x <= 5) || 1000; let g = '';
    for (let p = Math.ceil((S.lo - 1) * 100 / b) * b; p <= (S.hi - 1) * 100; p += b) { const y = Y(1 + p / 100).toFixed(1);
      g += `<line x1="${P.l}" x2="${W - P.r}" y1="${y}" y2="${y}" class="${p ? '' : 'khong'}"/><text x="${W - P.r + 7}" y="${+y + 4}">${p > 0 ? '+' : p < 0 ? '−' : ''}${Math.abs(p)}%</text>`; }
    // nhãn thời gian: theo năm khi khoảng dài, theo tháng khi khoảng ngắn
    const nam = N - a0 > 300; let tr = '', xc = -99;
    for (let i = a0 + 1; i < N; i++) { const k = nam ? ngay[i].slice(0, 4) : ngay[i].slice(0, 7); if (k !== (nam ? ngay[i - 1].slice(0, 4) : ngay[i - 1].slice(0, 7))) { const x = X(i);
      if (x - xc > (nam ? 40 : 44) && x < W - P.r - 14) { g += `<text class="tg" x="${Math.max(x, 16).toFixed(1)}" y="${H - 5}">${nam ? k : 'T' + (+k.slice(5))}</text>`; xc = x; } } }
    E.luoi.innerHTML = g;
    // mỗi vạch = một lệnh đã đóng, cao thấp theo mức lãi/lỗ (căn bậc hai để lệnh lớn không nuốt lệnh nhỏ)
    const y0 = P.day + 38, day = Math.max(1.6, Math.min(5, (W - P.l - P.r) / (N - a0) * .8)); let vh = `<line class="nen0" x1="${P.l}" x2="${W - P.r}" y1="${y0}" y2="${y0}"/>`;
    const xoa = W - P.r;
    LENH.forEach(({ i, t }, k) => { if (i < S.a) return; const p = t.pnl_pct, h = Math.min(26, 3.2 * Math.sqrt(Math.abs(p))), lai = p > 0;
      vh += `<rect data-k="${k}" class="${lai ? 'lai' : 'lo'}" x="${Math.min(xoa - day, X(i) - day / 2).toFixed(1)}" y="${(lai ? y0 - h : y0).toFixed(1)}" width="${day.toFixed(1)}" height="${h.toFixed(1)}" rx="1"/>`; });
    E.vach.innerHTML = vh; if (chon != null) hien(chon); else nghi();
  }
  const cau = (d1, d2, b, v) => `<div class="bvng">${d1} – ${d2}</div><div class="bvhai"><span class="h1"><i></i>Hệ thống <b>${_pc(b, 1)}</b></span><span class="h2"><i></i>VN-Index <b>${_pc(v, 1)}</b></span></div>`;
  const tu = () => Math.round(S.a);
  function nghi() {
    chon = null; ['cot', 'db', 'dv'].forEach(k => E[k].setAttribute('opacity', 0)); E.vach.querySelectorAll('.dang').forEach(e => e.classList.remove('dang')); E.vach.classList.remove('mo');
    const a = tu(), b = (bot[N - 1] / bot[a] - 1) * 100, v = (vni[N - 1] / vni[a] - 1) * 100;
    so.innerHTML = cau(_ngay(ngay[a]), _ngay(ngay[N - 1]), b, v);
    const n = LENH.filter(x => x.i >= S.a).length;
    dong.innerHTML = `<span class="muted">Mỗi vạch là một lệnh đã đóng (${n} lệnh): lên là lãi, xuống là lỗ. ${matchMedia('(hover:hover)').matches ? 'Rê chuột' : 'Chạm và kéo'} trên biểu đồ để xem từng ngày.</span>`;
    khung.setAttribute('aria-label', `Đường vốn từ ${_ngay(ngay[a])} đến ${_ngay(ngay[N - 1])}: hệ thống ${_pc(b, 1)}, VN-Index ${_pc(v, 1)}. Dùng phím mũi tên trái phải để xem từng phiên.`);
  }
  function hien(i) {
    const a = tu(); i = Math.max(a, Math.min(N - 1, i)); chon = i; const x = X(i);
    E.cot.setAttribute('x1', x); E.cot.setAttribute('x2', x); E.cot.setAttribute('opacity', 1);
    [['db', bot[i] / S.gb], ['dv', vni[i] / S.gv]].forEach(([k, v]) => { E[k].setAttribute('cx', x); E[k].setAttribute('cy', Y(v)); E[k].setAttribute('opacity', 1); });
    so.innerHTML = cau(_ngay(ngay[a]), _ngay(ngay[i]), (bot[i] / bot[a] - 1) * 100, (vni[i] / vni[a] - 1) * 100);
    const L = LENH.map((l, k) => ({ l, k })).filter(z => z.l.i === i);
    E.vach.classList.toggle('mo', !!L.length); const ks = new Set(L.map(z => String(z.k)));
    E.vach.querySelectorAll('rect').forEach(e => e.classList.toggle('dang', ks.has(e.dataset.k)));
    dong.innerHTML = L.length ? L.slice(0, 3).map(({ l: { t } }) => `<span class="bvl">Bán <b class="sym">${esc(t.sym)}</b> <b class="${t.pnl_pct > 0 ? 'pos' : 'neg'}">${_pc(t.pnl_pct)}</b> <span class="muted">giữ ${t.held} phiên</span></span>`).join('') + (L.length > 3 ? `<span class="muted">và ${L.length - 3} lệnh khác</span>` : '')
      : '<span class="muted">Phiên này không đóng lệnh nào.</span>';
  }
  // con trỏ gần một vạch lệnh (≤ 7px) thì bắt vào lệnh đó, để ngón tay cũng chọn trúng
  const tim = e => { const r = khung.getBoundingClientRect(), px = (e.clientX - r.left) / r.width * W, py = (e.clientY - r.top) / r.height * H;
    let i = Math.round(S.a + (px - P.l) * (N - 1 - S.a) / (W - P.l - P.r)); const tam = py > P.day ? 14 : 4;
    let g = null; LENH.forEach(l => { if (l.i < S.a) return; const d = Math.abs(X(l.i) - px); if (d <= tam && (!g || d < g.d)) g = { d, i: l.i }; });
    return g ? g.i : i; };
  let ti = null; const xep = e => { ti = tim(e); if (!rf) rf = requestAnimationFrame(() => { rf = 0; if (ti !== chon) hien(ti); }); };
  khung.addEventListener('pointerdown', xep); khung.addEventListener('pointermove', xep);
  khung.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') { cancelAnimationFrame(rf); rf = 0; nghi(); } });   // ngón tay nhấc lên: giữ số để còn bấm vào mã
  khung.addEventListener('keydown', e => { const b = { ArrowLeft: -1, ArrowRight: 1, PageUp: -20, PageDown: 20 }[e.key]; if (b) { e.preventDefault(); hien((chon == null ? N - 1 : chon) + b); } else if (e.key === 'Escape') nghi(); });
  khung.addEventListener('blur', () => { if (!host.matches(':hover')) nghi(); });
  let chay = 0;
  host.querySelectorAll('.bvky button').forEach(bt => { bt.onclick = () => {
    host.querySelectorAll('.bvky button').forEach(o => { o.classList.toggle('on', o === bt); o.setAttribute('aria-pressed', o === bt); });
    const d = dich(Math.max(0, N - +bt.dataset.n)), s = Object.assign({}, S), t0 = performance.now(); chon = null; cancelAnimationFrame(chay);
    if (itChuyenDong()) { S = d; ve(); return; }
    const f = t => { const k = Math.min(1, (t - t0) / 420), e = 1 - Math.pow(1 - k, 3); if (k >= 1) { S = d; ve(); return; }
      S = {}; for (const q in d) S[q] = s[q] + (d[q] - s[q]) * e; ve(); chay = requestAnimationFrame(f); };
    chay = requestAnimationFrame(f); }; });
  S = dich(0); dung();
  if ('ResizeObserver' in window) { let w0 = khung.clientWidth; new ResizeObserver(() => { const w = khung.clientWidth; if (w && Math.abs(w - w0) > 2) { w0 = w; dung(); } }).observe(khung); }
}

/* ---------- 4. menu, nút Chuông, phím tắt ---------- */
function sauDoiTrang(id) {
  const tabs = document.getElementById('tabs'); if (!tabs) return;
  let v = tabs.querySelector('.vachon'); if (!v) { v = document.createElement('span'); v.className = 'vachon'; v.setAttribute('aria-hidden', 'true'); tabs.appendChild(v);
    // chữ tải xong, huy hiệu hiện ra, cửa sổ đổi cỡ đều làm nút xê dịch: đo lại, không thì sáng hai chỗ
    if ('ResizeObserver' in window) { const ro = new ResizeObserver(() => datVachon(tabs, v)); ro.observe(tabs); tabs.querySelectorAll('button').forEach(o => ro.observe(o)); } }
  datVachon(tabs, v);
  anTheNoi(); requestAnimationFrame(doDinh);
}
function datVachon(tabs, v) {
  const b = tabs.querySelector('button.on');
  if (b && b.offsetWidth) { v.style.width = b.offsetWidth + 'px'; v.style.transform = `translateX(${b.offsetLeft}px)`; v.style.opacity = 1; } else v.style.opacity = 0;
}
function doDinh() {      // chiều cao phần dính trên đầu, để nhảy tới mục không bị che
  const h = document.querySelector('header.top'), l = document.querySelector('.lookbar'); if (!h) return;
  document.documentElement.style.setProperty('--dinh', Math.round(h.offsetHeight + (l && getComputedStyle(l).position === 'sticky' ? l.offsetHeight : 0)) + 'px');
}
(function () {
  'use strict';
  if (typeof document === 'undefined') return;
  { const i = document.getElementById('lkIn'); if (i && matchMedia('(max-width:700px)').matches) i.placeholder = 'Tìm mã'; }
  // số việc phải làm hôm nay (bán + mua) trên nút Chuông: lấy từ chính thanh trên đỉnh, không tính lại
  const huyHieu = () => {
    const el = document.getElementById('liveBar'); if (!el) return;
    const m = /(?:alert|heads)/.test(el.className) ? (el.textContent.match(/(\d+) mã (?:phải BÁN|đủ điểm mua|MUA)/i) || [])[1] : null;
    document.querySelectorAll('.dnav [data-di="chuong"] .ic,#tabs [data-id="chuong"]').forEach(o => { let s = o.querySelector('.hh');
      if (!m) { if (s) s.remove(); return; } if (!s) { s = document.createElement('span'); s.className = 'hh'; o.appendChild(s); } if (s.textContent !== m) s.textContent = m; });
  };
  const bar = document.getElementById('liveBar');
  if (bar) new MutationObserver(() => { huyHieu(); veMaNhanh(); }).observe(bar, { childList: true, attributes: true });
  const dau = () => { veMaNhanh(); huyHieu(); const b = document.querySelector('#tabs button.on'); if (b) sauDoiTrang(b.dataset.id); };
  setTimeout(dau, 0); window.addEventListener('load', () => setTimeout(dau, 120)); window.addEventListener('resize', dau);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(dau);
  setInterval(() => { if (!document.hidden) veMaNhanh(); }, 15000);

  document.addEventListener('click', e => {
    const t = e.target.closest && e.target.closest('[data-sao],[data-mo],[data-xem],[data-xndong],[data-muc]'); if (!t) return;
    if (t.dataset.sao) { e.stopPropagation(); doiSao(t.dataset.sao); }
    else if (t.dataset.mo) moMa(t.dataset.mo);
    else if (t.dataset.xndong) dongXemNhanh();
    else if (t.dataset.muc) { const o = document.getElementById(t.dataset.muc); if (o) o.scrollIntoView({ behavior: itChuyenDong() ? 'auto' : 'smooth', block: 'start' }); }
    else if (t.dataset.xem) { if (matchMedia('(max-width:700px)').matches) xemNhanh(t.dataset.xem); else moMa(t.dataset.xem); }
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') dongXemNhanh();
    if (e.key === 'Enter' && e.target.matches && e.target.matches('.ddo')) e.target.click();
    if (e.key === '/' && !e.ctrlKey && !e.metaKey && !/^(INPUT|SELECT|TEXTAREA)$/.test((e.target || {}).tagName || '')) { const i = document.getElementById('lkIn'); if (i) { e.preventDefault(); if (GON && _rong()) moTim(); else i.focus(); } }
    // giữ phím Tab trong ngăn khi đang mở
    if (e.key === 'Tab' && _xn && _xn.classList.contains('on')) { const f = [..._xn.querySelectorAll('button')], a = document.activeElement;
      if (e.shiftKey && (a === f[0] || !f.includes(a))) { e.preventDefault(); f[f.length - 1].focus(); } else if (!e.shiftKey && a === f[f.length - 1]) { e.preventDefault(); f[0].focus(); } }
  });
  if (window.matchMedia && matchMedia('(hover:hover) and (min-width:701px)').matches) {
    document.addEventListener('mouseover', e => { const o = e.target.closest && e.target.closest('[data-ma]');
      if (!o || o.dataset.ma === '-' || (_tn && _tn.contains(o))) return; clearTimeout(_tnHen); _tnHen = setTimeout(() => hienTheNoi(o), 350); });
    document.addEventListener('mouseout', e => { const o = e.target.closest && e.target.closest('[data-ma]'); if (o && !o.contains(e.relatedTarget)) { clearTimeout(_tnHen); _tnHen = setTimeout(anTheNoi, 180); } });
    window.addEventListener('scroll', anTheNoi, { passive: true });
  }
  // dải mục trên Toàn cảnh: sáng mục đang đọc
  let ho = 0; window.addEventListener('scroll', () => { if (ho) return; ho = requestAnimationFrame(() => { ho = 0; const n = document.getElementById('tcNhay'); if (!n || !n.offsetParent) return;
    const moc = n.getBoundingClientRect().bottom + 60; let cur = null; const bs = [...n.children]; bs.forEach(b => { const o = document.getElementById(b.dataset.muc); if (o && o.getBoundingClientRect().top < moc) cur = b; });
    bs.forEach(b => { const on = b === cur; if (on !== b.classList.contains('on')) { b.classList.toggle('on', on); if (on) n.scrollTo({ left: b.offsetLeft - n.clientWidth / 2 + b.offsetWidth / 2, behavior: itChuyenDong() ? 'auto' : 'smooth' }); } }); }); }, { passive: true });
})();
