/* ==========================================================================
   p30 — HIỆU ỨNG (01/01/2027, anh Sơn: "bật trên Chrome không có hiệu ứng gì hết, thêm đi")
   Bộ Êm. Chỉ là lớp hiển thị: không đổi số liệu, luật hay chuông.
     1. mở một trang lần đầu: tiêu đề trồi lên, các khối bước vào lệch nhịp; mở lại thì chỉ mờ nhanh 0,16 giây
     2. khối nằm dưới màn hình hiện dần khi cuộn tới, mỗi khối một lần
     3. trang Hiệu suất: đường vốn tự chạy từ trái sang phải, vạch từng lệnh mọc lên theo; bốn số lớn đếm lên
     4. trang Bắt đầu: mũi tên "vấn đề → cách giải" tự vẽ, đường nối một ngày chạy qua từng mốc
     5. giá đổi trong phiên: ô giá nháy xanh khi lên, đỏ khi xuống (màu lãi/lỗ sẵn có)
     6. đèn thị trường đang bật thở nhẹ; bấm chuông thì hình chuông lắc
   Mọi chuyển động dùng element.animate() từ trạng thái ẩn về trạng thái THẬT: JS hỏng hay trình duyệt cũ thì nội dung vẫn hiện đủ.
   Chỉ động transform / opacity / clip-path. Máy bật "giảm chuyển động" thì không chạy gì. Đặt trước p7.
   ========================================================================== */
(function () {
  'use strict';
  if (typeof document === 'undefined' || !Element.prototype.animate) return;
  const EM = 'cubic-bezier(.2,.7,.2,1)', im = () => typeof itChuyenDong === 'function' && itChuyenDong();
  const $$ = (s, r) => [...r.querySelectorAll(s)];
  const dong = (e, k, ms, tre, ease) => { try { return e.animate(k, { duration: ms, delay: tre || 0, easing: ease || EM, fill: 'backwards' }); } catch (x) { return null; } };
  const len = (e, tre, cao, ms) => dong(e, [{ opacity: 0, transform: `translateY(${cao || 24}px)` }, { opacity: 1, transform: 'none' }], ms || 620, tre);

  const st = document.createElement('style');
  st.textContent = `
section.page.on{animation:none!important}
@media (prefers-reduced-motion:no-preference){
.bdden .on u{animation:p30tho 2.8s ease-in-out infinite}@keyframes p30tho{50%{opacity:.55}}
.bdtrang button,.bdngay .bdic{transition:transform .22s cubic-bezier(.2,.7,.2,1),background .2s,box-shadow .22s,border-color .2s}
.bdtrang .bdic svg{transition:transform .28s cubic-bezier(.3,1.4,.5,1)}
@media (hover:hover){
.bdtrang button:hover{transform:translateY(-3px);box-shadow:0 12px 28px rgba(15,30,60,.12)}.bdtrang button:hover .bdic svg{transform:scale(1.14)}
.bdngay button:hover .bdic{transform:scale(1.08)}
.kpi:hover{transform:translateY(-3px)}
.btn:hover{transform:translateY(-1px)}}
.btn:active{transform:scale(.97)}}`;
  st.textContent += `
.chm{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:10px;vertical-align:1px}.livebar.off b{flex:none}
section.page>h2::before,section.page>div>h2:not(.ptk h2)::before{top:.5em;top:calc(.5lh - 5px)}
.livebar.alert.mua{border-color:color-mix(in srgb,var(--accent) 35%,transparent);background:color-mix(in srgb,var(--accent) 13%,transparent)}.livebar.alert.mua b{color:var(--accent)}.livebar.alert.mua .ldot{background:var(--accent)}
.toastin.mua{border-color:var(--accent)}.toastin.mua .tttl{color:var(--accent)}
.bkbox summary::before{margin-right:8px}.ck{vertical-align:middle}
@media(min-width:1340px) and (max-width:1499px){body.gon.lhtren .brand{font-size:15px;gap:10px}}
@media(max-width:700px){div:has(>#sq){display:grid!important;grid-template-columns:1fr 1fr;gap:8px}div:has(>#sq)>*{width:100%;min-width:0!important;max-width:none!important;min-height:44px}#sq{grid-column:1/-1}.cbar{transition:transform .24s cubic-bezier(.2,.7,.2,1)}body.cuonxuong .cbar{transform:translateY(110%)}}\n@media(min-width:1240px){body.gon #pg-hieusuat table.lsl th,body.gon #pg-hieusuat table.lsl td{padding-left:6px;padding-right:6px}body.gon #pg-hieusuat table.lsl td.lsn{max-width:132px}}`;
  document.head.appendChild(st);

  /* số đếm lên. SỐ THẬT KHÔNG BAO GIỜ BỊ SỬA: nó chỉ ẩn trong lúc một lớp phủ đếm lên, rồi hiện lại.
     (bản nháp đầu sửa thẳng chữ, bị ngắt giữa chừng là trang đứng ở con số sai) */
  function dem(b, ms, tre) {
    const m = b.textContent.match(/^([+−-]?)(\d[\d.]*)(?:,(\d+))?(.*)$/), cha = b.parentNode; if (!m || b.children.length || !cha || !b.offsetHeight) return;
    const n = m[3] ? m[3].length : 0, v = +(m[2].replace(/\./g, '') + (m[3] ? '.' + m[3] : '')); if (!(v > 0)) return;
    if (getComputedStyle(cha).position === 'static') cha.style.position = 'relative';      // lớp phủ neo theo khối cha
    const viet = y => m[1] + y.toLocaleString('vi-VN', { minimumFractionDigits: n, maximumFractionDigits: n }) + m[4];
    const o = document.createElement(b.tagName), C = getComputedStyle(b); o.className = b.className; o.setAttribute('aria-hidden', 'true'); o.textContent = viet(0);
    o.style.cssText = `position:absolute;margin:0;pointer-events:none;white-space:nowrap;left:${b.offsetLeft}px;top:${b.offsetTop}px;font:${C.font};color:${C.color};letter-spacing:${C.letterSpacing}`;
    const het = (tre || 0) + ms, an = b.animate([{ opacity: 0 }, { opacity: 0 }], { duration: het }); cha.appendChild(o);
    const xong = () => { o.remove(); an.cancel(); }; an.onfinish = xong; setTimeout(xong, het + 60);
    const t0 = performance.now() + (tre || 0), f = t => { if (!o.isConnected) return; const k = Math.max(0, Math.min(1, (t - t0) / ms)); o.textContent = viet(v * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(f); };
    requestAnimationFrame(f);
  }

  window.nsiDem = dem;

  /* đường vốn chạy từ trái sang phải; vạch lệnh mọc theo đúng nhịp của đường */
  function duongVon(khung, ms) {
    const svg = khung.querySelector('svg'); if (!svg) return;
    const W = svg.viewBox.baseVal.width || 1000;
    const E2 = 'cubic-bezier(.45,.05,.35,1)', che = [{ clipPath: 'inset(-20px 100% -20px -10px)' }, { clipPath: 'inset(-20px -10px -20px -10px)' }];
    $$('.bvb,.bvv,.bvn', svg).forEach(e => dong(e, che, ms, 0, E2));
    $$('rect[data-k]', svg).forEach(r => { const x = +r.getAttribute('x') / W, lai = r.classList.contains('lai');
      r.style.transformBox = 'fill-box'; r.style.transformOrigin = lai ? '50% 100%' : '50% 0'; dong(r, [{ transform: 'scaleY(0)' }, { transform: 'none' }], 320, 120 + x * ms * .92); });
    $$('.bvdb,.bvdv', svg).forEach(c => { c.style.transformBox = 'fill-box'; c.style.transformOrigin = 'center'; dong(c, [{ transform: 'scale(0)' }, { transform: 'scale(1.7)', offset: .6 }, { transform: 'none' }], 460, ms - 60); });
  }

  /* các khối lớn của trang, theo thứ tự đọc: lưới thì lấy từng ô để vào lệch nhịp */
  function khoi(p) {
    const ra = []; const di = e => { if (!e.offsetHeight || /^(STYLE|SCRIPT)$/.test(e.tagName)) return;
      if (e.matches('.hero,.bdtren,.bddau,.kpis,.two,.chtren,.bontc,.bdtrang,.bdngay,.bdvi') && e.children.length < 14) [...e.children].forEach(di); else ra.push(e); };
    [...p.children].forEach(di); return ra;
  }
  const RIENG = {
    'pg-hieusuat': (p, moi) => { $$('#hkpi .val', p).forEach((b, i) => dem(b, 1100, 120 + i * 80)); const k = p.querySelector('.bvkhung'); if (k) duongVon(k, 1700); },
    'pg-batdau': p => $$('.bdnay b', p).forEach((b, i) => dem(b, 700, 250 + i * 90)),
  };
  const daMo = new Set(); let dangXem = null, io = null;
  function xemKhoi(e, tre) { tre = tre || 0;      // khối dưới màn hình: hiện khi cuộn tới
    if (e.classList.contains('bdvi') || e.closest('.bdvi')) { const i = e.querySelector('i'), b = e.querySelector('b'); len(e, tre, 14, 420); if (i) { i.style.transformOrigin = '0 50%'; dong(i, [{ transform: 'scaleX(0)' }, { transform: 'none' }], 460, tre + 180); } if (b) dong(b, [{ opacity: 0, transform: 'translateX(-14px)' }, { opacity: 1, transform: 'none' }], 460, tre + 420); return; }
    len(e, tre, 28, 640);
    const c = e.matches('.bdic') ? e : null; if (c) dong(c, [{ transform: 'scale(.6)' }, { transform: 'none' }], 420, tre, 'cubic-bezier(.3,1.4,.5,1)');
  }
  function moTrang(id) {
    const p = document.getElementById('pg-' + id); if (!p || im() || document.hidden) return;
    if (dangXem === id) return; dangXem = id;
    if (daMo.has(id)) { dong(p, [{ opacity: .35 }, { opacity: 1 }], 160); return; }
    daMo.add(id);
    const cao = innerHeight, ds = khoi(p), tren = [];
    ds.forEach(e => { if (e.getBoundingClientRect().top < cao * .92) tren.push(e); });
    tren.forEach((e, i) => { const tre = Math.min(i, 9) * 65;
      if (e.tagName === 'H1') dong(e, [{ clipPath: 'inset(0 -20px 100% -20px)', transform: 'translateY(.55em)' }, { clipPath: 'inset(-.3em -20px -.3em -20px)', transform: 'none' }], 780, tre);
      else if (e.closest('.bdvi')) xemKhoi(e, tre); else len(e, tre); });
    // khối dưới màn hình. Trang vẽ lại khi có số mới -> khối cũ mất, khối mới phải được theo dõi lại; khối đã hiện một lần thì thôi
    const da = new Set(), khoa = (e, i) => i + e.tagName + e.className; ds.forEach((e, i) => { if (tren.includes(e)) da.add(khoa(e, i)); });
    if ('IntersectionObserver' in window) {
      io = io || new IntersectionObserver(es => es.filter(x => x.isIntersecting).forEach((x, i) => { io.unobserve(x.target); if (x.target._p30) x.target._p30(); if (!im()) xemKhoi(x.target, i * 70); }), { rootMargin: '0px 0px 10px 0px' });
      const theo = () => khoi(p).slice(0, 80).forEach((e, i) => { const k = khoa(e, i); if (da.has(k) || e._p30) return; if (e.getBoundingClientRect().top < innerHeight) { da.add(k); return; } e._p30 = () => da.add(k); io.observe(e); });
      theo(); let hen = 0; new MutationObserver(() => { clearTimeout(hen); hen = setTimeout(() => { if (dangXem === id) theo(); }, 80); }).observe(p, { childList: true });
    }
    if (RIENG[p.id]) RIENG[p.id](p);
    // trang chờ tệp số liệu (Toàn cảnh, Chi tiết mã): khối tới sau cũng bước vào, một lần
    if (id === 'toancanh' || id === 'bieudo') { let hen = 0; const mo = new MutationObserver(() => { clearTimeout(hen); hen = setTimeout(() => { mo.disconnect(); if (dangXem !== id || im()) return;
      khoi(p).filter(e => !ds.includes(e) && e.getBoundingClientRect().top < innerHeight).slice(0, 10).forEach((e, i) => len(e, i * 60)); }, 60); }); mo.observe(p, { childList: true, subtree: true }); setTimeout(() => mo.disconnect(), 6000); }
  }
  // nối vào chỗ router báo đã đổi trang (sauDoiTrang của p27 vẫn chạy trước)
  const cu = typeof sauDoiTrang === 'function' ? sauDoiTrang : null;
  sauDoiTrang = function (id) { if (cu) cu(id); requestAnimationFrame(() => { if (document.body.dataset.trang === id) moTrang(id); }); };      // eslint-disable-line no-func-assign

  /* đổi khoảng thời gian ở biểu đồ vốn: chạy lại ngắn */
  document.addEventListener('click', e => {
    const t = e.target.closest && e.target.closest('button'); if (!t || im()) return;
    const c = t.querySelector('svg'); if (c && /chuông/i.test(t.textContent + (t.getAttribute('aria-label') || '')) && !t.closest('#tabs,.dnav')) { c.style.transformOrigin = '50% 10%';
      dong(c, [{ transform: 'none' }, { transform: 'rotate(16deg)' }, { transform: 'rotate(-12deg)' }, { transform: 'rotate(7deg)' }, { transform: 'none' }], 620, 0, 'ease-in-out'); }
  });

  /* điện thoại: kéo xuống đọc thì thanh gọi / Zalo lùi đi, kéo lên lại hiện. Đang ở đầu hoặc cuối trang thì luôn hiện */
  let yc = 0; addEventListener('scroll', () => { const y = scrollY, cuoi = y + innerHeight > document.documentElement.scrollHeight - 120;
    if (Math.abs(y - yc) < 8 && !cuoi) return; document.body.classList.toggle('cuonxuong', y > yc && y > 160 && !cuoi); yc = y; }, { passive: true });

  /* giá đổi: nháy ô giá của mã đó trên trang đang mở */
  const gia = {};
  setInterval(() => {
    const R = (typeof NSI !== 'undefined' && NSI.rt) || {}, doi = {}; let co = 0;
    for (const s in R) { const x = R[s] && R[s].price; if (!x) continue; if (gia[s] && gia[s] !== x) { doi[s] = x > gia[s]; co++; } gia[s] = x; }
    if (!co || document.hidden || im()) return;
    const p = document.querySelector('section.page.on'); if (!p) return;
    $$('td.sym,.lhma,.ddo .sym', p).slice(0, 200).forEach(o => { const s = (o.textContent.match(/[A-Z0-9]{3}/) || [])[0]; if (!(s in doi)) return;
      const h = o.closest('tr') || o.closest('.ddo'); if (!h) return; const so = (R[s].price / 1000).toFixed(2), kieu = [so, so.replace('.', ','), String(+so), String(+so).replace('.', ',')];
      const c = $$('td,b', h).find(x => kieu.includes(x.textContent.trim())) || null; if (!c) return;
      const m = doi[s] ? 'var(--good)' : 'var(--critical)'; dong(c, [{ backgroundColor: `color-mix(in srgb,${m} 26%,transparent)` }, { backgroundColor: 'transparent' }], 900, 0, 'ease-out'); });
  }, 1000);
})();
