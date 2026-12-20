/* ==========================================================================
   p26 — LỚP TƯƠNG TÁC (anh Sơn duyệt bản mẫu 20/12/2026)
   Chỉ THÊM giao diện trên phần các trang đã vẽ: không đổi dữ liệu, công thức hay anchor.
     1. thanh tiến độ đọc + nút ↑ lên đầu trang + thông báo nhỏ (toast)
     2. Toàn cảnh: ý trong "Đọc nhanh" bấm được -> cuộn tới mục; số định giá đếm lên khi lộ ra;
        bảng lọc toàn bộ báo cáo (nhãn / ngành / tìm mã / sắp xếp / xem thêm), bấm dòng -> mở phân tích
     3. Phân tích A–F: thẻ đang đọc sáng trên thanh dính, nút mở / thu gọn tất cả
     4. thẻ & bảng có phản hồi khi rê chuột; tắt hết hiệu ứng khi máy bật "giảm chuyển động"
   Theo dõi #main bằng MutationObserver nên không phải sửa hàm vẽ trang nào.
   ========================================================================== */
(function () {
  'use strict';
  if (typeof document === 'undefined') return;
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const tat = () => window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches;

  const st = document.createElement('style');
  st.textContent = `
#nsiProg{position:fixed;top:0;left:0;height:3px;width:0;background:var(--accent);z-index:60;transition:width .1s;pointer-events:none}
#nsiTop{position:fixed;right:18px;bottom:22px;z-index:70;width:44px;height:44px;border-radius:50%;border:0;background:var(--accent);color:#fff;font-size:18px;cursor:pointer;
  box-shadow:0 8px 22px rgba(0,0,0,.22);opacity:0;transform:translateY(10px);pointer-events:none;transition:opacity .2s,transform .2s}
#nsiTop.on{opacity:1;transform:none;pointer-events:auto}
#nsiToast{position:fixed;left:50%;bottom:26px;z-index:80;transform:translate(-50%,16px);background:var(--text-primary);color:var(--bg);padding:10px 16px;border-radius:10px;font-size:13.5px;
  opacity:0;transition:opacity .2s,transform .2s;pointer-events:none;max-width:calc(100vw - 32px)}
#nsiToast.on{opacity:1;transform:translate(-50%,0)}
@media (max-width:700px){#nsiTop{bottom:calc(80px + env(safe-area-inset-bottom))}#nsiToast{bottom:calc(84px + env(safe-area-inset-bottom))}}
.card,.kpi{transition:box-shadow .2s,transform .2s,border-color .2s}
@media (hover:hover){.kpi:hover,.ptm:hover,.ptkv:hover{box-shadow:0 10px 26px rgba(15,30,60,.10)}.kpi:hover{transform:translateY(-2px)}}
tbody tr{transition:background .12s}
button:active{transform:scale(.98)}
ol.tcdn li.go{cursor:pointer;border-radius:9px;margin:0 -8px;padding:4px 30px 4px 42px;transition:background .15s}
ol.tcdn li.go::before{left:8px;top:5px}
ol.tcdn li.go::after{content:'→';position:absolute;right:10px;top:4px;color:var(--accent);opacity:0;transition:opacity .15s,transform .15s}
ol.tcdn li.go:hover{background:var(--surface-2)}ol.tcdn li.go:hover::after{opacity:1;transform:translateX(3px)}
.nsiNhay{animation:nsiNhay 1.6s ease-out}@keyframes nsiNhay{0%,35%{background:color-mix(in srgb,var(--accent) 16%,transparent)}}
.ptm[open] .bd{animation:nsiMo .25s ease-out}@keyframes nsiMo{from{opacity:0;transform:translateY(-6px)}}
.ptaf button{transition:background .15s,transform .15s,border-color .15s}
.ptaf button.dang{background:color-mix(in srgb,var(--c) 12%,var(--surface-1));border-color:var(--c)}
.nsiTog{all:unset;cursor:pointer;font-size:12.5px;color:var(--text-muted);padding:3px 8px;border-radius:7px;float:right;margin-top:-2px}
.nsiTog:hover{background:var(--surface-2);color:var(--accent)}
.tcl-tools{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:6px 0 10px}
.tcl-chip{all:unset;cursor:pointer;display:inline-flex;gap:6px;align-items:center;padding:6px 12px;border-radius:99px;border:1px solid var(--line);background:var(--surface-1);
  font-size:13px;font-weight:600;color:var(--text-secondary);transition:background .15s,border-color .15s,color .15s}
.tcl-chip:hover{border-color:var(--c)}.tcl-chip.on{background:var(--c);border-color:var(--c);color:#fff}.tcl-chip span{font-size:11.5px;opacity:.8}
.tcl-chip:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.tcl-tools select,.tcl-tools input{font:inherit;font-size:14px;padding:7px 10px;border:1px solid var(--line);border-radius:9px;background:var(--surface-1);color:var(--text-primary)}
#tcAll th{cursor:pointer}#tcAll th.on{color:var(--accent)}#tcAll tbody tr{cursor:pointer}#tcAll tbody tr:hover td{background:var(--surface-2)}
.tcl-bar{display:inline-block;height:6px;border-radius:3px;vertical-align:middle;margin-left:8px;transition:width .4s}
.tcl-more{all:unset;cursor:pointer;padding:8px 16px;border-radius:10px;border:1px solid var(--accent);color:var(--accent);font-weight:650;font-size:13.5px}
.tcl-more:hover{background:color-mix(in srgb,var(--accent) 8%,transparent)}
@media (max-width:600px){.tcl-an{display:none}.tcl-tools select,.tcl-tools input{flex:1 1 140px}}
@media (prefers-reduced-motion:reduce){#nsiProg,#nsiTop,#nsiToast,.card,.kpi,.ptaf button,.tcl-bar{transition:none!important}.nsiNhay,.ptm[open] .bd{animation:none!important}button:active{transform:none}}`;
  document.head.appendChild(st);

  /* ---------- 1. tiến độ đọc, nút lên đầu, toast ---------- */
  const prog = document.createElement('div'); prog.id = 'nsiProg';
  const top = document.createElement('button'); top.id = 'nsiTop'; top.type = 'button'; top.setAttribute('aria-label', 'Lên đầu trang'); top.textContent = '↑';
  const toast = document.createElement('div'); toast.id = 'nsiToast'; toast.setAttribute('role', 'status');
  document.body.append(prog, top, toast);
  top.onclick = () => window.scrollTo({top: 0, behavior: tat() ? 'auto' : 'smooth'});
  window.nsiToast = t => { toast.textContent = t; toast.classList.add('on'); clearTimeout(toast._t); toast._t = setTimeout(() => toast.classList.remove('on'), 2000); };
  const cuon = el => el && el.scrollIntoView({behavior: tat() ? 'auto' : 'smooth', block: 'start'});

  let dangCuon = false;
  function khiCuon() {
    dangCuon = false;
    const h = document.documentElement, max = h.scrollHeight - innerHeight;
    prog.style.width = (max > 0 ? scrollY / max * 100 : 0) + '%';
    top.classList.toggle('on', scrollY > 800);
    // A–F: thẻ nào đã qua mép trên thanh dính thì là thẻ đang đọc
    const af = $('#ptaf'); if (!af || !af.offsetParent) return;
    const moc = af.getBoundingClientRect().bottom + 40; let cur = null;
    $$('.ptm').forEach(d => { if (d.getBoundingClientRect().top < moc) cur = d.id.slice(4); });
    $$('button', af).forEach(b => b.classList.toggle('dang', b.dataset.m === cur));
  }
  addEventListener('scroll', () => { if (!dangCuon) { dangCuon = true; requestAnimationFrame(khiCuon); } }, {passive: true});
  addEventListener('resize', khiCuon, {passive: true});

  /* ---------- 2. Toàn cảnh ---------- */
  // ý Đọc nhanh -> số mục (theo thứ tự đầu mục cố định trong p25)
  const MUC = [[/đèn|nhiệt|chỉ số|phân phối/i, 1], [/p\/e|p\/b|định giá|e\/p|tiết kiệm|rẻ|đắt/i, 2], [/lãi suất|lãi huy động|tỷ giá|lạm phát|fed|vĩ mô|tín dụng/i, 3],
    [/khối ngoại|nước ngoài|mua ròng|bán ròng/i, 4], [/báo cáo|tích cực|tiêu cực|tiềm năng/i, 5], [/hàng hóa|dầu|thép|vàng|ngành/i, 6]];
  function ganDocNhanh(root) {
    $$('ol.tcdn li', root).forEach(li => {
      if (li.dataset.nsi) return; li.dataset.nsi = 1;
      const m = MUC.find(([re]) => re.test(li.textContent)); if (!m) return;
      const dich = $('#tc-' + m[1], root); if (!dich) return;
      li.classList.add('go'); li.tabIndex = 0; li.title = 'Tới mục ' + m[1];
      const di = () => { cuon(dich); const nx = dich.nextElementSibling; if (nx && !tat()) { nx.classList.remove('nsiNhay'); void nx.offsetWidth; nx.classList.add('nsiNhay'); } };
      li.onclick = e => { if (!e.target.closest('abbr,a')) di(); };
      li.onkeydown = e => { if (e.key === 'Enter') di(); };
    });
  }

  // số định giá (ô .ptkv b) đếm lên một lần khi lộ ra
  const ioDem = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(x => {
    if (!x.isIntersecting) return; ioDem.unobserve(x.target); demLen(x.target);
  }), {threshold: .4}) : null;
  function demLen(b) {
    const goc = b.textContent, m = goc.match(/^([+−-]?)(\d[\d.]*)(?:,(\d+))?(.*)$/);
    if (!m || tat()) return;
    const n = m[3] ? m[3].length : 0, v = +(m[2].replace(/\./g, '') + (m[3] ? '.' + m[3] : '')), t0 = performance.now();
    const f = t => { const k = Math.min(1, (t - t0) / 800), y = v * (1 - Math.pow(1 - k, 3));
      b.textContent = k < 1 ? m[1] + y.toLocaleString('vi-VN', {minimumFractionDigits: n, maximumFractionDigits: n}) + m[4] : goc;
      if (k < 1) requestAnimationFrame(f); };
    requestAnimationFrame(f);
  }
  function ganDem(root) {
    if (!ioDem) return;
    let g = $('#tc-2', root); while (g && !(g.classList && g.classList.contains('ptgrid'))) g = g.nextElementSibling;
    if (!g) return;
    $$('.tckpi .v, .ptkv b', g).forEach(b => { if (b.dataset.nsi) return; b.dataset.nsi = 1; ioDem.observe(b); });
  }

  // bảng lọc toàn bộ báo cáo
  const NH = () => (typeof PT_NHAN !== 'undefined' ? PT_NHAN : {});
  function ganBang(box) {
    if (!box || box.dataset.nsi || typeof ptLay !== 'function') return; box.dataset.nsi = 1;
    ptLay('phan_tich/index.json').then(idx => {
      const DS = idx.ds.filter(x => x.kh);
      const S = {nh: '', ng: '', q: '', k: 'tiem_nang', d: -1, n: 12};
      const mx = Math.max(...DS.map(x => Math.abs(x.tiem_nang || 0))) || 1;
      const dem = k => DS.filter(x => !k || x.nhan === k).length;
      const nganh = [...new Set(DS.map(x => x.nganh).filter(Boolean))].sort((a, b) => a.localeCompare(b, 'vi'));
      const COT = [['ma', 'Mã'], ['nganh', 'Ngành', 'tcl-an'], ['gia', 'Giá', 'r'], ['co_so', 'Giá trị cơ sở', 'r'], ['tiem_nang', 'Tiềm năng', 'r'], ['nhan', 'Nhãn']];
      box.innerHTML = `<div class="pth" style="margin-bottom:0">Toàn bộ ${DS.length} báo cáo — lọc, sắp xếp, bấm một dòng để mở phân tích</div>
        <div class="tcl-tools"><span id="tclChip" style="display:flex;flex-wrap:wrap;gap:6px"></span>
          <select id="tclNg" aria-label="Lọc theo ngành"><option value="">Mọi ngành</option>${nganh.map(g => `<option>${esc(g)}</option>`).join('')}</select>
          <input id="tclQ" placeholder="Tìm mã…" maxlength="8" aria-label="Tìm mã trong bảng" style="width:120px"></div>
        <div class="tblwrap" style="max-height:none"><table><thead><tr>${COT.map(([k, t, c]) =>
          `<th data-k="${k}" class="${c || ''}${k === S.k ? ' on' : ''}" ${c && c.includes('r') ? 'style="text-align:right"' : ''}>${t} <span class="ar">${k === S.k ? '↓' : '↕'}</span></th>`).join('')}</tr></thead><tbody></tbody></table></div>
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-top:10px"><span class="muted" id="tclN"></span><button class="tcl-more" id="tclMore" type="button">Xem thêm 12 mã</button></div>`;
      const chips = () => { $('#tclChip', box).innerHTML = [['', 'Tất cả', 'var(--accent)'], ...Object.entries(NH()).map(([k, v]) => [k, v[0], v[1]])].filter(([k]) => !k || dem(k))
        .map(([k, t, c]) => `<button type="button" class="tcl-chip${S.nh === k ? ' on' : ''}" data-k="${k}" style="--c:${c}">${t} <span>${dem(k)}</span></button>`).join(''); };
      const ve = () => {
        const r = DS.filter(x => (!S.nh || x.nhan === S.nh) && (!S.ng || x.nganh === S.ng) && (!S.q || x.ma.includes(S.q)))
          .sort((a, b) => { const u = a[S.k], v = b[S.k]; return (u == null) - (v == null) || (u < v ? -1 : u > v ? 1 : 0) * S.d; });
        $('tbody', box).innerHTML = r.slice(0, S.n).map(x => { const tn = x.tiem_nang, nh = NH()[x.nhan] || ['—', 'var(--text-muted)'];
          return `<tr data-m="${esc(x.ma)}"><td data-pt="1"><b>${esc(x.ma)}</b></td><td class="tcl-an muted">${esc(x.nganh || '')}</td>
            <td style="text-align:right">${ptNg(x.gia)}</td><td style="text-align:right">${x.co_so ? ptNg(x.co_so) : '—'}</td>
            <td style="text-align:right;white-space:nowrap"><b class="${tn >= 0 ? 'pos' : 'neg'}">${tn == null ? '—' : ptPc(tn, 0)}</b><span class="tcl-bar tcl-an" style="width:${tn == null ? 0 : Math.abs(tn) / mx * 64}px;background:${tn >= 0 ? 'var(--good)' : 'var(--critical)'}"></span></td>
            <td><span class="ptpill" style="background:${nh[1]};color:#fff">${nh[0]}</span></td></tr>`; }).join('')
          || '<tr><td colspan="6" class="muted">Không có mã nào khớp bộ lọc.</td></tr>';
        $('#tclN', box).textContent = `Đang hiện ${Math.min(S.n, r.length)}/${r.length} mã`;
        $('#tclMore', box).style.display = r.length > S.n ? '' : 'none';
      };
      $('#tclChip', box).onclick = e => { const b = e.target.closest('.tcl-chip'); if (!b) return; S.nh = b.dataset.k; S.n = 12; chips(); ve(); };
      $('#tclNg', box).onchange = e => { S.ng = e.target.value; S.n = 12; ve(); };
      $('#tclQ', box).oninput = e => { S.q = e.target.value.trim().toUpperCase(); S.n = 12; ve(); };
      $('#tclMore', box).onclick = () => { S.n += 12; ve(); };
      $('thead', box).onclick = e => { const th = e.target.closest('th'); if (!th) return; const k = th.dataset.k;
        S.d = S.k === k ? -S.d : (['ma', 'nganh', 'nhan'].includes(k) ? 1 : -1); S.k = k;
        $$('th', box).forEach(h => { h.classList.toggle('on', h === th); $('.ar', h).textContent = h === th ? (S.d > 0 ? '↑' : '↓') : '↕'; }); ve(); };
      $('tbody', box).onclick = e => { const tr = e.target.closest('tr[data-m]'); if (tr && typeof moPhanTich === 'function') moPhanTich(tr.dataset.m); };
      chips(); ve();
    }).catch(() => { box.remove(); });
  }

  /* ---------- 3. Phân tích A–F ---------- */
  function ganAF(root) {
    const ml = $('.ptmlist', root); if (!ml || ml.dataset.nsi) return; ml.dataset.nsi = 1;
    const b = document.createElement('button'); b.type = 'button'; b.className = 'nsiTog';
    const dat = () => { const mo = $$('.ptm', ml).every(d => d.open); b.textContent = mo ? 'Thu gọn tất cả ▴' : 'Mở tất cả ▾'; return mo; };
    b.onclick = () => { const mo = dat(); $$('.ptm', ml).forEach(d => { d.open = !mo; }); dat(); };
    ml.addEventListener('toggle', dat, true);
    ml.parentNode.insertBefore(b, ml); dat(); khiCuon();
  }

  /* ---------- theo dõi các trang vẽ ra ---------- */
  let hen = 0;
  const quet = () => { hen = 0; const m = $('#main'); if (!m) return;
    const tc = $('#pg-toancanh', m); if (tc) { ganDocNhanh(tc); ganDem(tc); ganBang($('#tcAll', tc)); }
    ganAF(m); };
  const main = $('#main');
  if (main && 'MutationObserver' in window) new MutationObserver(() => { if (!hen) hen = setTimeout(quet, 60); }).observe(main, {childList: true, subtree: true});
  setTimeout(quet, 300);
})();
