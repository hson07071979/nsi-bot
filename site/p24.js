/* ==========================================================================
   p24 — TRANG PHÂN TÍCH 150 MÃ (anh Sơn chốt 10/12/2026; SPEC trong Project)
   Danh sách rổ 150 (phan_tich/index.json, máy dựng hằng ngày) + trang chi tiết từng mã
   (phan_tich/<MÃ>.json, Claude viết theo đợt: khung c Quyên + IES + lớp port NSI).
   Nhãn TÍCH CỰC / QUAN SÁT / TIÊU CỰC tính lại theo giá hôm nay so với giá trị cơ sở 12 tháng.
   Tải JSON theo yêu cầu, không nhúng vào index.html. Mở thẳng: #phantich-VNM.
   ========================================================================== */
let _ptMa = null, _ptIdx = null;
const _ptCache = {};
const PT_NHAN = {
  TICH_CUC: ['TÍCH CỰC', 'var(--good)'], QUAN_SAT: ['QUAN SÁT', 'var(--warn)'], TIEU_CUC: ['TIÊU CỰC', 'var(--critical)'],
  KHONG_DG: ['KHÔNG ĐỊNH GIÁ', 'var(--text-muted)'],
};
const ptF0 = x => x == null || !isFinite(x) ? '—' : Math.round(x).toLocaleString('vi-VN');
const ptF1 = (x, n = 1) => x == null || !isFinite(x) ? '—' : (+x).toLocaleString('vi-VN', {minimumFractionDigits: n, maximumFractionDigits: n});
const ptPc = (x, n = 1) => x == null || !isFinite(x) ? '—' : (x >= 0 ? '+' : '−') + ptF1(Math.abs(x) * 100, n) + '%';
const ptNg = x => ptF1(x / 1000, 1);                    // đồng -> nghìn đồng
const ptNhan = (tn, kdg) => kdg ? 'KHONG_DG' : tn == null ? null : (tn >= 0.15 ? 'TICH_CUC' : (tn < -0.05 ? 'TIEU_CUC' : 'QUAN_SAT'));
function ptPill(n, big) {
  if (!n) return `<span class="ptpill" style="background:var(--surface-2);color:var(--text-muted)">chưa có luận điểm</span>`;
  const [t, c] = PT_NHAN[n];
  return `<span class="ptpill${big ? ' big' : ''}" style="background:${c};color:#fff">${t}</span>`;
}
async function ptLay(url) {
  if (_ptCache[url]) return _ptCache[url];
  const r = await fetch(url + (url.includes('?') ? '&' : '?') + 'v=' + Math.floor(Date.now() / 6e5), {cache: 'no-store'});
  if (!r.ok) throw new Error(r.status);
  return (_ptCache[url] = await r.json());
}
/* Bấm mã ở bất kỳ trang nào (Watchlist, Bộ lọc, Chuông, Chi tiết mã…) -> mở phân tích mã đó.
   Chỉ áp cho ô .sym chứa đúng một mã có trong rổ 150; bỏ qua ô đã có hành động riêng (onclick, link, nút). */
let _ptRo = null;
function ptMaTu(el) {
  const o = el && el.closest && el.closest('.sym');
  if (!o || o.closest('[data-pt]') || o.closest('a,button,[onclick]') || o.hasAttribute('onclick')) return null;
  const tx = (o.firstChild && o.firstChild.nodeType === 3 ? o.firstChild.textContent : o.textContent).trim().split(/\s/)[0];
  return /^[A-Z][A-Z0-9]{2}$/.test(tx) && _ptRo && _ptRo.has(tx) ? [o, tx] : null;
}
function ptGanBam() {
  if (window._ptGan) return; window._ptGan = 1;
  ptLay('phan_tich/index.json').then(i => { _ptRo = new Set(i.ds.map(x => x.ma)); }).catch(() => {});
  const st = document.createElement('style'); st.textContent = '.sym.ptlink{cursor:pointer;text-decoration:underline dotted;text-underline-offset:3px}';
  document.head.appendChild(st);
  document.addEventListener('mouseover', ev => { const k = ptMaTu(ev.target); if (k && !k[0].classList.contains('ptlink')) { k[0].classList.add('ptlink'); k[0].title = 'Xem phân tích ' + k[1]; } });
  document.addEventListener('click', ev => { if (ev.target.closest && ev.target.closest('a,button,input,select,[onclick]')) return; const k = ptMaTu(ev.target); if (k) { ev.preventDefault(); moPhanTich(k[1]); } });
}
if (typeof document !== 'undefined') { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ptGanBam); else ptGanBam(); }

function moPhanTich(ma) { _ptMa = ma || null; if (secs.phantich) { secs.phantich.rendered = false; secs.phantich.node.innerHTML = ''; } go('phantich'); }

function ptCss() {
  if (!document.getElementById('ptcss')) {
    const st = document.createElement('style'); st.id = 'ptcss';
    st.textContent = `
.ptpill{display:inline-block;padding:2px 9px;border-radius:999px;font-size:11.5px;font-weight:700;letter-spacing:.03em;white-space:nowrap}
.ptpill.big{font-size:13px;padding:4px 12px}
.pthead{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:10px;margin-bottom:14px}
.pthead .sym{font-size:24px;font-weight:800;letter-spacing:-.01em}
.ptband{background:var(--accent);color:#fff;border-radius:10px;padding:8px 14px;font-size:12.5px;display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;margin:14px 0}
.ptgrid{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:16px}
.ptgrid2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.ptgrid>*,.ptgrid2>*{min-width:0}
.ptrec{border-radius:12px;padding:14px 16px;color:#fff}
.ptrec .t{font-size:11px;text-transform:uppercase;letter-spacing:.08em;opacity:.9}
.ptrec .v{font-size:28px;font-weight:800;letter-spacing:-.01em;margin:2px 0}
.ptld{display:grid;grid-template-columns:110px minmax(0,1fr);gap:12px;padding:12px 0;border-top:1px solid var(--line)}
.ptld .so{font-size:22px;font-weight:800;color:var(--accent);font-variant-numeric:tabular-nums}
.ptld .nh{font-size:11.5px;color:var(--text-muted)}
.ptld h4{margin:0 0 4px;font-size:14.5px}
.ptld p{margin:0;font-size:13.5px;line-height:1.55;color:var(--text-secondary)}
.ptsrc{display:inline-block;margin-left:4px;font-size:11px;color:var(--text-muted);background:var(--surface-2);border-radius:6px;padding:0 6px}
.ptkv{display:flex;justify-content:space-between;gap:8px;padding:6px 0;border-bottom:1px solid var(--line);font-size:13px}
.ptkv b{font-variant-numeric:tabular-nums}
.pth{font-size:12px;text-transform:uppercase;letter-spacing:.07em;font-weight:700;color:var(--text-secondary);margin:0 0 8px}
.ptt td,.ptt th{padding:6px 8px;border-bottom:1px solid var(--line);text-align:right}
.ptt td:first-child,.ptt th:first-child{text-align:left}
.ptnho td,.ptnho th{padding:6px 4px;font-size:12.5px}.ptnho{min-width:0!important}
.ptt th{font-size:11.5px;color:var(--text-muted);font-weight:600}
.ptcat{min-width:760px!important}.ptcat td{vertical-align:top;font-size:13px;line-height:1.45;padding:8px;white-space:normal}
.ptloai{font-size:11.5px;font-weight:700;white-space:nowrap}
.ptdk{display:flex;gap:8px;align-items:flex-start;padding:6px 0;border-bottom:1px solid var(--line);font-size:13px}
.ptdk .k{flex:0 0 auto;font-weight:800;width:18px;text-align:center}
.ptrow{cursor:pointer} .ptrow:hover td{background:var(--surface-2)}
.ptnote{font-size:11.5px;color:var(--text-muted);line-height:1.5;margin-top:6px}
.ptbar{height:8px;border-radius:5px;background:var(--surface-2);position:relative;overflow:hidden}
.ptbar i{position:absolute;left:0;top:0;bottom:0;background:var(--accent);border-radius:5px}
@media (max-width:900px){.ptgrid,.ptgrid2,.ptg1{grid-template-columns:minmax(0,1fr)!important}.ptld{grid-template-columns:1fr}}
.ptmob{display:none}@media (max-width:600px){.ptvl{display:none}.ptmob{display:flex;justify-content:space-between;font-size:12.5px;margin:2px 10px 0}}
@media print{@page{size:A4;margin:10mm}
body:has([data-pt]) header.top,body:has([data-pt]) footer,[data-pt] #ptback{display:none!important}
[data-pt]{-webkit-print-color-adjust:exact;print-color-adjust:exact;zoom:.72}
[data-pt] .card{overflow:visible!important;break-inside:avoid;padding:12px 14px}
[data-pt] .ptld,[data-pt] .ptrec,[data-pt] tr,[data-pt] svg{break-inside:avoid}
[data-pt] .pth{break-after:avoid}
[data-pt] .ptband.ptp2{break-before:page;margin-top:0!important}
[data-pt] .ptcat{min-width:0!important}[data-pt] .ptcat td{min-width:0!important}
[data-pt] .ptgrid{grid-template-columns:minmax(0,1fr) 300px!important}
[data-pt] .ptgrid2{grid-template-columns:repeat(2,minmax(0,1fr))!important}
[data-pt] .ptg1{grid-template-columns:200px minmax(0,1fr)!important}
[data-pt] .ptvl{display:block!important}[data-pt] .ptmob{display:none!important}}`;
    document.head.appendChild(st);
  }
}

function pagePhanTich(root) {
  root.setAttribute('data-pt', '1');
  ptCss();
  root.innerHTML = `<div class="muted">Đang tải phân tích…</div>`;
  ptLay('phan_tich/index.json').then(idx => {
    _ptIdx = idx;
    if (_ptMa) ptChiTiet(root, _ptMa); else ptDanhSach(root, idx);
  }).catch(e => {
    root.innerHTML = `<div class="card"><b>Chưa tải được dữ liệu phân tích.</b><div class="muted">Trang này cần mở trên web (không chạy khi mở file trên máy). Lỗi: ${esc(String(e))}</div></div>`;
  });
}

/* ---------------- danh sách rổ 150 ---------------- */
function ptDanhSach(root, idx) {
  const nganh = [...new Set(idx.ds.map(x => x.nganh).filter(Boolean))].sort((a, b) => a.localeCompare(b, 'vi'));
  root.innerHTML = `
  <h1 style="margin-bottom:4px">Phân tích chuyên sâu</h1>
  <p class="muted" style="margin-top:0">Rổ ${idx.so_ma} mã HOSE + HNX có giá trị giao dịch lớn nhất tháng ${esc(idx.thang_chot.slice(5))}/${esc(idx.thang_chot.slice(0, 4))} · giá phiên ${esc(idx.ngay.split('-').reverse().join('/'))} ·
    ${idx.so_bao_cao} mã đã có luận điểm. Nhãn tính lại mỗi ngày theo giá so với giá trị cơ sở 12 tháng: tích cực khi tiềm năng từ +15%, tiêu cực khi dưới −5%.</p>
  <div style="display:flex;gap:10px;flex-wrap:wrap;margin:10px 0 14px">
    <input id="ptq" placeholder="Tìm mã…" style="padding:7px 10px;border:1px solid var(--line);border-radius:8px;background:var(--surface-1);color:var(--text-primary);width:130px">
    <select id="ptng" style="padding:7px 10px;border:1px solid var(--line);border-radius:8px;background:var(--surface-1);color:var(--text-primary)">
      <option value="">Tất cả ngành</option>${nganh.map(n => `<option>${esc(n)}</option>`).join('')}</select>
    <div class="seg" id="ptseg"></div>
  </div>
  <div class="card" style="padding:0;overflow:auto"><table class="ptt"><thead><tr>
    <th>#</th><th style="text-align:left">Mã</th><th style="text-align:left">Ngành</th><th>Giá</th><th>±</th><th>GTGD 20 phiên (tỷ)</th><th>Vốn hóa (tỷ)</th>
    <th style="text-align:center">Nhãn</th><th>So với giá trị cơ sở</th><th style="text-align:left">Luận điểm</th></tr></thead><tbody id="ptbody"></tbody></table></div>`;
  const LOC = [['all', 'Tất cả'], ['co', 'Có luận điểm'], ['TICH_CUC', 'Tích cực'], ['QUAN_SAT', 'Quan sát'], ['TIEU_CUC', 'Tiêu cực']];
  let loc = 'all';
  const seg = root.querySelector('#ptseg');
  LOC.forEach(([k, t]) => { const b = el('button', k === loc ? 'on' : '', t); b.onclick = () => { loc = k; seg.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); ve(); }; seg.appendChild(b); });
  const ve = () => {
    const q = root.querySelector('#ptq').value.trim().toUpperCase(), ng = root.querySelector('#ptng').value;
    const rows = idx.ds.filter(x => (!q || x.ma.includes(q)) && (!ng || x.nganh === ng) &&
      (loc === 'all' || (loc === 'co' ? x.co_bao_cao : (x.co_bao_cao && ptNhan(x.tiem_nang, x.khong_dg) === loc))));
    root.querySelector('#ptbody').innerHTML = rows.map(x => `<tr class="ptrow" data-ma="${escA(x.ma)}">
      <td class="muted">${x.hang}</td><td style="text-align:left"><b>${esc(x.ma)}</b></td><td style="text-align:left" class="muted">${esc(x.nganh || '')}</td>
      <td>${ptNg(x.gia)}</td><td class="${(x.thay_doi || 0) >= 0 ? 'pos' : 'neg'}">${ptPc(x.thay_doi, 1)}</td><td>${ptF1(x.gtgd20_ty, 0)}</td><td>${ptF0(x.von_hoa_ty)}</td>
      <td style="text-align:center">${ptPill(x.co_bao_cao ? ptNhan(x.tiem_nang, x.khong_dg) : null)}</td>
      <td class="${x.tiem_nang == null ? '' : (x.tiem_nang >= 0 ? 'pos' : 'neg')}">${x.co_bao_cao && !x.khong_dg ? ptPc(x.tiem_nang) : ''}</td>
      <td style="text-align:left;max-width:420px;white-space:normal;font-size:12.5px">${esc(x.tieu_de || '')}</td></tr>`).join('') ||
      `<tr><td colspan="10" class="muted" style="text-align:center;padding:18px">Không có mã nào khớp bộ lọc.</td></tr>`;
    root.querySelectorAll('.ptrow').forEach(tr => tr.onclick = () => moPhanTich(tr.dataset.ma));
  };
  root.querySelector('#ptq').oninput = ve; root.querySelector('#ptng').onchange = ve; ve();
}

/* ---------------- biểu đồ SVG nhỏ ---------------- */
const PT_MAU = ['var(--accent)', 'var(--s2)', 'var(--s3)', 'var(--s4)'];
function ptCot(nhan, chuoi, o = {}) {           // cột nhóm hoặc chồng; có giá trị âm (lỗ) thì vẽ dưới trục 0
  const W = o.w || 520, H = o.h || 190, l = 44, b = 26, t = 14, ch = o.chong;
  const tong = nhan.map((_, i) => ch ? chuoi.reduce((s, c) => s + Math.max(0, c.gt[i] || 0), 0) : Math.max(...chuoi.map(c => c.gt[i] || 0)));
  const am = Math.min(0, ...nhan.map((_, i) => ch ? chuoi.reduce((s, c) => s + Math.min(0, c.gt[i] || 0), 0) : Math.min(...chuoi.map(c => c.gt[i] || 0))));
  const mx = (Math.max(...tong, 0) * 1.12) || 1, mn = am * 1.12, bw = (W - l - 8) / nhan.length;
  const y = v => t + (H - t - b) * (mx - v) / (mx - mn);
  let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto">`;
  for (let k = 0; k <= 4; k++) { const v = mn + (mx - mn) * k / 4; s += `<line x1="${l}" x2="${W}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/><text x="${l - 6}" y="${y(v) + 4}" font-size="10" text-anchor="end" fill="var(--text-muted)">${ptF0(v)}</text>`; }
  if (mn < 0) s += `<line x1="${l}" x2="${W}" y1="${y(0)}" y2="${y(0)}" stroke="var(--text-muted)"/>`;
  const cot = (x, w, v, mau, ten) => `<rect x="${x}" y="${Math.min(y(0), y(v))}" width="${w}" height="${Math.abs(y(0) - y(v))}" fill="${v < 0 ? 'var(--critical)' : mau}" rx="2"><title>${esc(ten)}: ${ptF0(v)}</title></rect>`;
  nhan.forEach((n, i) => {
    const x0 = l + i * bw + bw * 0.15, w = bw * 0.7;
    if (ch) { let duong = 0, amv = 0; chuoi.forEach((c, k) => { const v = c.gt[i] || 0;
        if (v >= 0) { s += `<rect x="${x0}" y="${y(duong + v)}" width="${w}" height="${y(duong) - y(duong + v)}" fill="${PT_MAU[k]}" rx="2"><title>${esc(c.ten)}: ${ptF0(v)}</title></rect>`; duong += v; }
        else { s += `<rect x="${x0}" y="${y(amv)}" width="${w}" height="${y(amv + v) - y(amv)}" fill="var(--critical)" rx="2"><title>${esc(c.ten)}: ${ptF0(v)}</title></rect>`; amv += v; } });
      s += `<text x="${x0 + w / 2}" y="${y(duong) - 4}" font-size="10.5" text-anchor="middle" fill="var(--text-primary)" font-weight="600">${ptF0(duong + amv)}</text>`; }
    else { const ww = w / chuoi.length; chuoi.forEach((c, k) => { const v = c.gt[i] || 0; s += cot(x0 + k * ww, ww - 2, v, PT_MAU[k], c.ten);
      if (chuoi.length === 1) s += `<text x="${x0 + w / 2}" y="${v >= 0 ? y(v) - 4 : y(v) + 12}" font-size="10" text-anchor="middle" fill="var(--text-secondary)">${ptF0(v)}</text>`; }); }
    s += `<text x="${x0 + w / 2}" y="${H - 8}" font-size="10.5" text-anchor="middle" fill="var(--text-muted)">${esc(n)}</text>`;
  });
  return s + '</svg>' + (chuoi.length > 1 ? `<div class="legend">${chuoi.map((c, k) => `<span><i style="background:${PT_MAU[k]}"></i>${esc(c.ten)}</span>`).join('')}</div>` : '');
}
function ptDuong(nhan, gt, o = {}) {
  const W = o.w || 520, H = o.h || 180, l = 36, b = 24, t = 12;
  const v = gt.filter(x => x != null), mn = Math.min(...v, ...(o.vach || []).map(x => x[1])), mx = Math.max(...v, ...(o.vach || []).map(x => x[1]));
  const lo = mn >= 0 ? Math.max(0, mn - (mx - mn) * 0.12) : mn - (mx - mn) * 0.12, hi = mx + (mx - mn) * 0.12;
  const tp = Math.max(o.thap || 0, (hi - lo) < 3 ? 2 : (hi - lo) < 30 ? 1 : 0);
  const x = i => l + (W - l - 8) * i / Math.max(1, gt.length - 1), y = q => t + (H - t - b) * (1 - (q - lo) / (hi - lo || 1));
  let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto">`;
  for (let k = 0; k <= 4; k++) { const q = lo + (hi - lo) * k / 4; s += `<line x1="${l}" x2="${W}" y1="${y(q)}" y2="${y(q)}" stroke="var(--line)"/><text x="${l - 5}" y="${y(q) + 4}" font-size="10" text-anchor="end" fill="var(--text-muted)">${ptF1(q, tp)}</text>`; }
  const vs = (o.vach || []).slice().sort((a, b) => b[1] - a[1]);   // cao trước; nhãn sát nhau thì nhãn sau dịch sang phải
  vs.forEach(([ten, q], k) => { const duoi = k > 0 && Math.abs(y(q) - y(vs[k - 1][1])) < 14;
    s += `<line x1="${l}" x2="${W}" y1="${y(q)}" y2="${y(q)}" stroke="var(--text-muted)" stroke-dasharray="4 4"/><text x="${l + 4 + (duoi ? 110 : 0)}" y="${y(q) - 4}" font-size="10" fill="var(--text-muted)" stroke="var(--surface-1)" stroke-width="3" paint-order="stroke">${esc(ten)} ${ptF1(q, Math.max(1, tp))}</text>`; });
  s += `<polyline fill="none" stroke="var(--accent)" stroke-width="2" points="${gt.map((q, i) => q == null ? '' : `${x(i)},${y(q)}`).join(' ')}"/>`;
  const ci = gt.length - 1; s += `<circle cx="${x(ci)}" cy="${y(gt[ci])}" r="4" fill="var(--accent)"/><text x="${x(ci) - 6}" y="${y(gt[ci]) - 8}" font-size="11" text-anchor="end" font-weight="700" fill="var(--text-primary)">${ptF1(gt[ci], Math.max(1, tp))}</text>`;
  const buoc = Math.max(1, Math.ceil(nhan.length / (o.nhan_toi_da || 7)));
  nhan.forEach((n, i) => { if (i % buoc === 0 || (i === nhan.length - 1 && i % buoc >= buoc / 2)) s += `<text x="${x(i)}" y="${H - 6}" font-size="10" text-anchor="middle" fill="var(--text-muted)">${esc(n)}</text>`; });
  return s + '</svg>';
}

/* ---------------- trang chi tiết ---------------- */
async function ptChiTiet(root, ma) {
  const m = (_ptIdx && _ptIdx.ds.find(x => x.ma === ma)) || {};
  let r;
  try { r = await ptLay(`phan_tich/${encodeURIComponent(ma)}.json`); }
  catch (e) {
    root.innerHTML = `<p><a href="#" id="ptback">← Rổ 150 mã</a></p><div class="card"><h2 style="margin-top:0">${esc(ma)}</h2>
      <p class="muted">Chưa có luận điểm cho mã này. Máy vẫn theo dõi giá: ${m.gia ? ptNg(m.gia) + ' nghìn đ' : '—'} · GTGD 20 phiên ${ptF1(m.gtgd20_ty, 0)} tỷ.</p></div>`;
    root.querySelector('#ptback').onclick = ev => { ev.preventDefault(); moPhanTich(null); };
    return;
  }
  const hs = m.he_so_cp && m.he_so_cp !== 1 ? m.he_so_cp : 1;
  if (hs !== 1 && !r._hs) {   // chia tách / cổ tức cổ phiếu sau ngày viết: đưa giá trị/cp về số CP mới
    r._hs = hs;
    ['xau', 'co_so', 'tot'].forEach(k => { r.dinh_gia[k].gia = Math.round(r.dinh_gia[k].gia * hs / 100) * 100; });
    if (r.dinh_gia.ctck) { r.dinh_gia.ctck.thap = Math.round(r.dinh_gia.ctck.thap * hs / 100) * 100; r.dinh_gia.ctck.cao = Math.round(r.dinh_gia.ctck.cao * hs / 100) * 100; }
    r.thong_tin.cp_luu_hanh_trieu = r.thong_tin.cp_luu_hanh_trieu / hs;
  }
  const gia = m.gia || r.gia_tham_chieu, dg = r.dinh_gia, cs = dg.co_so.gia, tn = cs / gia - 1, nh = ptNhan(tn, dg.khong_dinh_gia);
  const ngayG = (m.gia ? _ptIdx.ngay : r.ngay_gia).split('-').reverse().join('/');
  const capNhat = r.cap_nhat.split('-').reverse().join('/');
  const T = r.thong_tin || {}, cp = T.cp_luu_hanh_trieu;
  const vh = gia * cp / 1e3;
  const lnTTM = T.lnst_ttm_ty;
  const ban = r.ban === 'lam_thu' ? `<span class="ptpill" style="background:var(--warn);color:#fff;margin-left:6px">BẢN LÀM THỬ — CHỜ ANH SƠN DUYỆT</span>` : '';

  // thanh xấu / cơ sở / tốt
  const lo = Math.min(dg.xau.gia, gia, dg.ctck ? dg.ctck.thap : 1e12) * 0.92, hi = Math.max(dg.tot.gia, gia, dg.ctck ? dg.ctck.cao : 0) * 1.04;
  const px = v => ((v - lo) / (hi - lo) * 100).toFixed(2) + '%';
  const vach = (v, ten, mau, tren) => `<div style="position:absolute;left:${px(v)};top:${tren ? '-2px' : '8px'};transform:translateX(-50%);text-align:center;white-space:nowrap">
     ${tren ? `<div class="ptvl" style="font-size:11px;color:var(--text-muted)">${ten}</div><div style="width:12px;height:12px;border-radius:50%;background:${mau};margin:2px auto"></div>`
            : `<div style="width:3px;height:16px;background:${mau};margin:0 auto"></div><div class="ptvl" style="font-size:11.5px"><b>${ten}</b></div>`}</div>`;
  const thanh = `<div style="position:relative;height:84px;margin:6px 10px 0">
    <div style="position:absolute;left:0;right:0;top:26px;height:4px;background:var(--line);border-radius:3px"></div>
    ${dg.ctck ? `<div title="Giá mục tiêu CTCK (tham khảo)" style="position:absolute;left:${px(dg.ctck.thap)};width:calc(${px(dg.ctck.cao)} - ${px(dg.ctck.thap)});top:40px;height:5px;background:var(--surface-2);border:1px solid var(--line);border-radius:3px"></div>` : ''}
    <div style="position:absolute;left:0;right:0;top:16px">${vach(gia, `Giá hiện tại ${ptNg(gia)}`, 'var(--text-primary)', true)}</div>
    <div style="position:absolute;left:0;right:0;top:20px">
      ${vach(dg.xau.gia, `Xấu ${ptNg(dg.xau.gia)} <span class="${dg.xau.gia >= gia ? 'pos' : 'neg'}">${ptPc(dg.xau.gia / gia - 1, 0)}</span>`, 'var(--critical)')}
      ${vach(cs, `Cơ sở ${ptNg(cs)} <span class="${cs >= gia ? 'pos' : 'neg'}">${ptPc(tn, 0)}</span>`, 'var(--text-primary)')}
      ${vach(dg.tot.gia, `Tốt ${ptNg(dg.tot.gia)} <span class="pos">${ptPc(dg.tot.gia / gia - 1, 0)}</span>`, 'var(--good)')}</div></div>
    <div class="ptmob"><span>Xấu <b>${ptNg(dg.xau.gia)}</b> <span class="${dg.xau.gia >= gia ? 'pos' : 'neg'}">${ptPc(dg.xau.gia / gia - 1, 0)}</span></span><span>Giá <b>${ptNg(gia)}</b></span><span>Cơ sở <b>${ptNg(cs)}</b></span><span>Tốt <b>${ptNg(dg.tot.gia)}</b></span></div>
    ${dg.ctck ? `<div class="ptnote" style="text-align:center">dải xám: giá mục tiêu ${dg.ctck.so} CTCK ${ptNg(dg.ctck.thap)}–${ptNg(dg.ctck.cao)} (${esc(dg.ctck.ghi)}) · cán cân lên/xuống = ${gia > dg.xau.gia ? ptF1((dg.tot.gia - gia) / (gia - dg.xau.gia)) + ' lần' : '—'}</div>` : ''}`;

  const dp = r.du_phong;
  const dongDP = d => `<tr${d.dam ? ' style="font-weight:700"' : ''}><td>${esc(d.ten)}</td>${d.gt.map((v, i) => {
      let x = v;
      if (d.may_tinh && d.dv === 'x') { const eps = dp.dong.find(z => z.ten.startsWith(d.goc || 'EPS')); x = eps && eps.gt[i] ? gia / eps.gt[i] : null; }
      return `<td>${x == null ? '—' : d.dv === 'pct' ? ptPc(x / 100) : d.dv === '%' ? ptF1(x) : d.dv === 'x' ? ptF1(x, d.goc ? 2 : 1) : ptF0(x)}</td>`; }).join('')}</tr>`;

  const LOAI = {catalyst: ['▲ Catalyst', 'var(--good)'], rui_ro: ['▼ Rủi ro', 'var(--critical)'], hai_chieu: ['◆ Hai chiều', 'var(--warn)']};
  const cats = r.catalyst || [];
  const nc = k => cats.filter(c => c.loai === k).length;
  const L = r.lop_nsi || {}, K5 = L.khau5 || {};
  const DK = {dat: ['✓', 'var(--good)'], truot: ['✗', 'var(--critical)'], mot_phan: ['~', 'var(--warn)']};
  const T2 = r.trang2 || {};

  root.innerHTML = `
  <p style="margin:0 0 8px"><a href="#" id="ptback">← Rổ 150 mã</a></p>
  <div class="pthead"><div><span class="sym">${esc(r.ma)}</span> <span class="muted">${esc(r.ten)}</span>${ban}
      <div class="muted" style="font-size:12px">PHÂN TÍCH CHUYÊN SÂU · cập nhật ${capNhat} · ${esc(r.ky_so_lieu)} · làm lại: ${esc(r.lam_lai)}${r._hs ? ` · giá trị đã chia theo số cổ phiếu mới (×${ptF1(r._hs, 3)}) — các bảng trang 2 vẫn theo số cổ phiếu lúc viết` : ''}</div></div>
    <div style="text-align:right">Giá ${ptNg(gia)}${dg.khong_dinh_gia ? '' : ` · Giá trị cơ sở ${ptNg(cs)} <b class="${tn >= 0 ? 'pos' : 'neg'}">${ptPc(tn)}</b>`} ${ptPill(nh)}</div></div>

  <div class="ptband"><b>NGUYỄN SƠN INVEST · Báo cáo phân tích cổ phiếu</b><span>Trang 1/2 · Tổng quan</span></div>
  <div class="ptgrid">
    <div>
      <div style="display:grid;grid-template-columns:200px minmax(0,1fr);gap:16px" class="ptg1">
        <div class="ptrec" style="background:${nh ? PT_NHAN[nh][1] : 'var(--surface-2)'}">
          <div class="t">Khuyến nghị</div><div class="v">${nh ? PT_NHAN[nh][0] : '—'}</div>
          <div style="font-size:13px">${dg.khong_dinh_gia ? esc(dg.khong_dinh_gia) : ptPc(tn) + ' so với giá trị cơ sở'}</div>
          <div style="font-size:11.5px;opacity:.9;margin-top:6px">Tích cực khi tiềm năng từ +15%, tiêu cực khi dưới −5% · tính theo giá ${ngayG}</div></div>
        <div><div class="pth">Định giá 12 tháng</div>${dg.khong_dinh_gia ? `<p style="font-size:13.5px">${esc(dg.khong_dinh_gia)}</p>` : `<div class="muted" style="font-size:12px">${esc(dg.phuong_phap)} · cách tính ở trang 2</div>${thanh}`}</div>
      </div>
      <div class="muted" style="font-size:12px;margin-top:16px;text-transform:uppercase;letter-spacing:.06em">${esc(r.ma)} · ${esc(r.ten)} · ${esc(r.nganh)}</div>
      <h2 style="margin:4px 0 6px;font-size:21px;line-height:1.3">${esc(r.tieu_de)}</h2>
      <p style="margin:0 0 10px;font-size:14px;line-height:1.6;color:var(--text-secondary)">${esc(r.tom_tat)}</p>
      <div class="pth" style="margin-top:14px">Luận điểm đầu tư</div>
      ${(r.luan_diem || []).map(x => `<div class="ptld"><div><div class="so">${esc(x.so)}</div><div class="nh">${esc(x.nhan)}</div></div>
        <div><h4>${esc(x.tieu_de)}</h4><p>${esc(x.noi_dung)} <span class="ptsrc">${esc(x.nguon)}</span></p></div></div>`).join('')}
    </div>
    <div>
      <div class="card" style="padding:14px 16px"><div class="pth">Thông tin cổ phiếu</div>
        <div class="ptkv"><span>Vốn hóa</span><b>${ptF0(vh)} tỷ</b></div>
        <div class="ptkv"><span>Cổ phiếu lưu hành</span><b>${ptF1(cp)} triệu</b></div>
        <div class="ptkv"><span>GTGD bình quân 20 phiên</span><b>${ptF1(m.gtgd20_ty, 0)} tỷ</b></div>
        ${lnTTM ? `<div class="ptkv"><span>P/E 4 quý gần nhất</span><b>${ptF1(vh / lnTTM)} lần</b></div>` : ''}
        ${T.von_csh_ty ? `<div class="ptkv"><span>P/B</span><b>${ptF1(vh / T.von_csh_ty, 2)} lần</b></div>` : ''}
        ${T.co_tuc_d ? `<div class="ptkv"><span>Tỷ suất cổ tức</span><b>${ptF1(T.co_tuc_d / gia * 100)}% · ${ptF0(T.co_tuc_d)} đ/cp</b></div>` : ''}
        ${T.tien_rong_ty ? `<div class="ptkv"><span>Tiền ròng</span><b>${ptF0(T.tien_rong_ty)} tỷ (${ptF0(T.tien_rong_ty / vh * 100)}% vốn hóa)</b></div>` : ''}
        ${T.so_huu_nn ? `<div class="ptkv"><span>Sở hữu nước ngoài</span><b>${esc(T.so_huu_nn)}</b></div>` : ''}
        ${m.cao52 ? `<div class="ptkv"><span>Cao / thấp 52 tuần</span><b>${ptNg(m.cao52)} / ${ptNg(m.thap52)}</b></div>` : ''}
        ${T.ghi ? `<div class="ptnote">${esc(T.ghi)}</div>` : ''}</div>
      <div class="card" style="padding:14px 12px;margin-top:12px;overflow:auto"><div class="pth">Tóm tắt dự phóng</div>
        <table class="ptt ptnho"><thead><tr><th></th>${dp.cot.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${dp.dong.map(dongDP).join('')}</tbody></table>
        <div class="ptnote">${esc(dp.ghi || '')}</div></div>
    </div>
  </div>

  <div class="ptgrid2" style="margin-top:18px">
    <div class="card"><div class="pth">Định giá so với doanh nghiệp cùng ngành</div><div class="muted" style="font-size:12px">${esc(r.so_nganh.tieu_chi)}</div>
      ${(() => { const laPB = r.so_nganh.chi_so === 'P/B', ds = [{ma: r.ma, pe: laPB ? (T.von_csh_ty ? vh / T.von_csh_ty : null) : (lnTTM ? vh / lnTTM : null), toi: 1}, ...r.so_nganh.ma].filter(x => x.pe); const toi = ds.find(x => x.toi);
        const mx = Math.max(...ds.map(x => x.pe)) * 1.15, tv = ds.slice(1).map(x => x.pe).sort((a, b) => a - b), med = tv.length ? (tv.length % 2 ? tv[(tv.length - 1) / 2] : (tv[tv.length / 2 - 1] + tv[tv.length / 2]) / 2) : null;
        return ds.map(x => `<div style="display:grid;grid-template-columns:52px minmax(0,1fr) 46px;gap:8px;align-items:center;margin:7px 0;font-size:13px">
          <b style="${x.toi ? 'color:var(--accent)' : ''}">${esc(x.ma)}</b><div class="ptbar"><i style="width:${x.pe / mx * 100}%;${x.toi ? '' : 'background:var(--text-muted)'}"></i></div><span style="text-align:right">${ptF1(x.pe, laPB ? 2 : 1)}</span></div>`).join('') +
          (med ? `<div class="ptnote">Trung vị nhóm so sánh ${ptF1(med, laPB ? 2 : 1)} lần · ${toi ? esc(r.ma) + ' ' + ptPc((toi.pe / med) - 1, 0) + '.' : ''} ${esc(r.so_nganh.ghi)}</div>` : ''); })()}</div>
    <div class="card"><div class="pth">${esc(r.ln_theo_phan.tieu_de)}</div>
      ${ptCot(r.ln_theo_phan.cot, r.ln_theo_phan.nhom.map((t, k) => ({ten: t, gt: r.ln_theo_phan.gt[k]})), {chong: true})}
      <div class="ptnote">${esc(r.ln_theo_phan.ghi || '')}</div></div>
  </div>

  <div class="card" style="margin-top:18px"><div class="pth">Lớp lập luận NSI — tin xấu đã vào giá chưa?</div>
    <div class="ptgrid2">
      <div>
        <div class="ptkv" style="display:block"><b>Thị trường đang kỳ vọng gì:</b> ${esc(K5.ky_vong_ngam || '')}</div>
        <div class="ptkv" style="display:block"><b>Ai đang bán:</b> ${esc(K5.nguoi_ban || '')}</div>
        <div class="ptkv" style="display:block"><b>Tin xấu kế tiếp:</b> ${esc(K5.tin_xau_ke_tiep || '')}</div>
        <div class="ptkv" style="display:block"><b>Phép thử:</b> ${esc(K5.phep_thu || '')}</div>
        <div class="ptkv" style="display:block;border:0"><b>Kết luận:</b> ${esc(K5.ket_luan || '')}</div>
      </div>
      <div>
        <div class="pth" style="margin-top:4px">Bốn điều kiện cho mã bị hạ định giá</div>
        ${(L.bon_dk || []).map(x => `<div class="ptdk"><span class="k" style="color:${(DK[x.kq] || DK.mot_phan)[1]}">${(DK[x.kq] || DK.mot_phan)[0]}</span><div><b>${esc(x.dk)}</b><div class="muted">${esc(x.gt)}</div></div></div>`).join('')}
        <div class="pth" style="margin-top:12px">Bẫy đỉnh chu kỳ</div><div style="font-size:13px;line-height:1.5">${esc(L.bay_dinh || '')}</div>
        <div class="pth" style="margin-top:12px">Luận điểm sai khi</div><ul style="margin:0;padding-left:18px;font-size:13px;line-height:1.6">${(L.sai_khi || []).map(s => `<li>${esc(s)}</li>`).join('')}</ul>
      </div>
    </div></div>

  <div class="card" style="margin-top:18px;padding:0;overflow:auto">
    <div style="padding:14px 16px 0"><div class="pth">Catalyst & rủi ro</div><div class="muted" style="font-size:12px">${nc('catalyst')} catalyst · ${nc('rui_ro')} rủi ro · ${nc('hai_chieu')} sự kiện hai chiều — theo thời gian; tác động tính trên giá trị cơ sở</div></div>
    <table class="ptt ptcat"><thead><tr><th style="text-align:left">Thời điểm</th><th style="text-align:left">Loại</th><th style="text-align:left">Sự kiện / biến số</th><th style="text-align:left">Tác động</th><th style="text-align:left">Theo dõi</th></tr></thead><tbody>
    ${cats.map(c => { const [t, mau] = LOAI[c.loai] || LOAI.hai_chieu; return `<tr><td style="text-align:left;white-space:nowrap">${esc(c.thoi_diem)}</td>
      <td style="text-align:left"><span class="ptloai" style="color:${mau}">${t}${c.muc ? ' ' + '●'.repeat(c.muc) : ''}</span></td>
      <td style="text-align:left;min-width:320px"><b>${esc(c.tieu_de)}.</b> ${esc(c.noi_dung)}</td>
      <td style="text-align:left;white-space:nowrap"><b>${esc(c.tac_dong)}</b><div class="muted" style="font-size:11.5px;white-space:normal">${esc(c.tac_dong_ghi || '')}</div></td>
      <td style="text-align:left" class="muted">${esc(c.theo_doi || '')}</td></tr>`; }).join('')}</tbody></table></div>

  <div class="ptband ptp2" style="margin-top:26px"><b>NGUYỄN SƠN INVEST · Báo cáo phân tích cổ phiếu</b><span>Trang 2/2 · Chi tiết</span></div>
  ${ptTrang2(r, gia)}
  <p class="ptnote" style="margin-top:16px">Số liệu ${esc(r.ky_so_lieu)} · giá ${ngayG}. Mô hình và định giá do Nguyễn Sơn Invest tự dựng; báo cáo CTCK chỉ để tham khảo.</p>`;
  root.querySelector('#ptback').onclick = ev => { ev.preventDefault(); moPhanTich(null); };
}

function ptTrang2(r, gia) {
  const T2 = r.trang2 || {}, dp = T2.du_phong_mang, dg = T2.dinh_gia_phan;
  const tang = (g, i) => i > 0 && g[i - 1] ? `<div class="${g[i] >= g[i - 1] ? 'pos' : 'neg'}" style="font-size:11px">${ptPc(g[i] / g[i - 1] - 1, 0)}</div>` : '';
  const fmtV = v => v == null ? '—' : (Math.abs(v) < 100 && v % 1 !== 0 ? ptF1(v, Math.abs(v) < 10 && Math.abs(v * 10 - Math.round(v * 10)) > 1e-9 ? 2 : 1) : ptF0(v));
  const cn = T2.cau_noi;
  const cum = cn ? cn.buoc.reduce((a, [_, v]) => { a.push(a[a.length - 1] + v); return a; }, [cn.dau[1]]) : [1];
  const maxCN = Math.max(...cum, cn ? cn.cuoi[1] : 1) * 1.02;
  let acc = cn ? cn.dau[1] : 0;
  const lo = cn ? Math.min(...cum, cn.cuoi[1]) * 0.94 : 0;
  const pxw = v => ((v - lo) / (maxCN - lo) * 100);
  const dn = T2.do_nhay || [], mxdn = Math.max(...dn.map(x => x.gt), 1);
  const tq = T2.theo_doi_quy || [];
  const ph = T2.pe_lich_su;
  return `
  <div class="ptgrid2">
    <div class="card" style="overflow:auto"><div class="pth">Dự phóng theo mảng</div>
      <table class="ptt"><thead><tr><th></th>${dp.cot.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>
      ${dp.nhom.map(n => `<tr><td colspan="${dp.cot.length + 1}" style="text-align:left;font-weight:700;background:var(--surface-2);font-size:12px;text-transform:uppercase;letter-spacing:.05em">${esc(n.ten)}</td></tr>` +
        n.dong.map(d => `<tr${d.dam ? ' style="font-weight:700"' : ''}><td>${esc(d.ten)}</td>${d.gt.map((v, i) => `<td>${fmtV(v)}${d.tang ? tang(d.gt, i) : ''}</td>`).join('')}</tr>`).join('')).join('')}
      </tbody></table><div class="ptnote">${esc(dp.ghi || '')}</div></div>
    <div class="card"><div class="pth">Định giá theo kịch bản</div>
      ${(() => { const g = dg.dong.find(d => d.dam).gt, mx = Math.max(...g, gia) * 1.08;
        return dg.cot.map((c, i) => `<div style="display:grid;grid-template-columns:58px minmax(0,1fr) 92px;gap:8px;align-items:center;margin:8px 0;font-size:13px">
          <b>${esc(c)}</b><div style="position:relative;height:20px;background:var(--surface-2);border-radius:5px">
            <div style="position:absolute;left:0;top:0;bottom:0;width:${g[i] / mx * 100}%;background:${['var(--critical)', 'var(--accent)', 'var(--good)'][i]};border-radius:5px;opacity:.85"></div>
            <div style="position:absolute;left:${gia / mx * 100}%;top:-3px;bottom:-3px;width:2px;background:var(--text-primary)" title="Giá hiện tại"></div></div>
          <span style="text-align:right"><b>${ptNg(g[i])}</b> <span class="${g[i] >= gia ? 'pos' : 'neg'}" style="font-size:12px">${ptPc(g[i] / gia - 1, 0)}</span></span></div>`).join('') +
          `<div class="ptnote">vạch đen = giá hiện tại ${ptNg(gia)}</div>`; })()}
      <table class="ptt" style="margin-top:10px"><thead><tr><th>Cách tính</th>${dg.cot.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>
        ${dg.dong.map(d => `<tr${d.dam ? ' style="font-weight:700"' : ''}><td>${esc(d.ten)}</td>${d.gt.map(v => `<td>${fmtV(v)}</td>`).join('')}</tr>`).join('')}
        <tr><td>So với giá hiện tại</td>${dg.dong.find(d => d.dam).gt.map(v => `<td class="${v >= gia ? 'pos' : 'neg'}">${ptPc(v / gia - 1)}</td>`).join('')}</tr></tbody></table>
      <div class="ptnote">${esc(dg.ghi || '')}</div></div>
  </div>

  <div class="card" style="margin-top:16px;overflow:auto"><div class="pth">Giả định chính <span class="muted" style="text-transform:none;letter-spacing:0;font-weight:400">xấu · cơ sở · tốt — làm lại mỗi quý khi có BCTC</span></div>
    <table class="ptt"><thead><tr><th>Biến số</th><th>Xấu</th><th>Cơ sở</th><th>Tốt</th><th style="text-align:left">Căn cứ</th></tr></thead><tbody>
    ${(T2.gia_dinh || []).map(g => `<tr><td>${esc(g.bien)}</td><td>${esc(g.xau)}</td><td style="background:var(--surface-2);font-weight:700">${esc(g.co_so)}</td><td>${esc(g.tot)}</td><td style="text-align:left;font-size:12.5px;color:var(--text-secondary)">${esc(g.can_cu)}</td></tr>`).join('')}</tbody></table></div>

  <div class="ptgrid2" style="margin-top:16px">
    ${cn ? `<div class="card"><div class="pth">LN cổ đông ${esc(cn.dau[0])} → ${esc(cn.cuoi[0])} <span class="muted" style="text-transform:none;font-weight:400">kịch bản cơ sở, tỷ đồng</span></div>
      <div style="font-size:13px">
      <div style="display:grid;grid-template-columns:190px minmax(0,1fr) 64px;gap:8px;align-items:center;margin:6px 0"><b>${esc(cn.dau[0])}</b><div style="height:14px;background:var(--text-muted);width:${pxw(cn.dau[1])}%;border-radius:3px"></div><b style="text-align:right">${ptF0(cn.dau[1])}</b></div>
      ${cn.buoc.map(([t, v]) => { const a0 = acc; acc += v; const l1 = pxw(Math.min(a0, acc)), w1 = Math.abs(pxw(acc) - pxw(a0));
        return `<div style="display:grid;grid-template-columns:190px minmax(0,1fr) 64px;gap:8px;align-items:center;margin:6px 0"><span>${esc(t)}</span>
          <div style="position:relative;height:14px"><div style="position:absolute;left:${l1}%;width:${Math.max(w1, .6)}%;top:0;bottom:0;background:${v >= 0 ? 'var(--good)' : 'var(--critical)'};border-radius:3px"></div></div>
          <span class="${v >= 0 ? 'pos' : 'neg'}" style="text-align:right">${v >= 0 ? '+' : '−'}${ptF0(Math.abs(v))}</span></div>`; }).join('')}
      <div style="display:grid;grid-template-columns:190px minmax(0,1fr) 64px;gap:8px;align-items:center;margin:6px 0"><b>${esc(cn.cuoi[0])}</b><div style="height:14px;background:var(--accent);width:${pxw(cn.cuoi[1])}%;border-radius:3px"></div><b style="text-align:right">${ptF0(cn.cuoi[1])}</b></div>
      </div><div class="ptnote">Thanh bắt đầu từ ${ptF0(lo)} tỷ để thấy rõ phần thay đổi.</div></div>` : ''}
    <div class="card"><div class="pth">Độ nhạy giá trị cơ sở <span class="muted" style="text-transform:none;font-weight:400">nghìn đ/cp</span></div>
      ${dn.map(x => `<div style="display:grid;grid-template-columns:200px minmax(0,1fr) 56px;gap:8px;align-items:center;margin:9px 0;font-size:13px"><span>${esc(x.bien)}</span>
        <div style="position:relative;height:14px"><div style="position:absolute;right:50%;width:${x.gt / mxdn * 50}%;top:0;bottom:0;background:var(--critical);opacity:.75;border-radius:3px 0 0 3px"></div>
        <div style="position:absolute;left:50%;width:${x.gt / mxdn * 50}%;top:0;bottom:0;background:var(--good);opacity:.75;border-radius:0 3px 3px 0"></div></div><b style="text-align:right">±${ptNg(x.gt)}</b></div>`).join('')}</div>
  </div>

  <div class="card" style="margin-top:16px;overflow:auto"><div class="pth">Theo dõi theo quý <span class="muted" style="text-transform:none;font-weight:400">LN cổ đông, tỷ đồng · xấu – cơ sở – tốt · ◆ thực tế</span></div>
    <table class="ptt"><thead><tr><th>Kỳ</th><th>Cùng kỳ</th><th>Xấu</th><th>Cơ sở</th><th>Tốt</th><th>Thực tế</th><th>So với cơ sở</th></tr></thead><tbody>
    ${tq.map(q => `<tr><td>${esc(q.ky)}</td><td>${ptF0(q.cung_ky)}</td><td>${q.xau == null ? '—' : ptF0(q.xau)}</td><td style="font-weight:700">${q.co_so == null ? '—' : ptF0(q.co_so)}</td><td>${q.tot == null ? '—' : ptF0(q.tot)}</td>
      <td>${q.thuc_te == null ? '<span class="muted">chờ BCTC</span>' : '◆ ' + ptF0(q.thuc_te)}</td><td>${q.thuc_te != null && q.co_so ? ptPc(q.thuc_te / q.co_so - 1) : (q.ghi ? `<span class="muted">${esc(q.ghi)}</span>` : '')}</td></tr>`).join('')}</tbody></table></div>

  ${(T2.van_hanh || []).length || (ph && ph.diem && ph.diem.length) ? `<div class="pth ptvh" style="margin-top:18px">Động lực vận hành</div>
  <div class="ptgrid2">
    ${(T2.van_hanh || []).map(v => `<div class="card"><div style="font-weight:700;font-size:13.5px;margin-bottom:6px">${esc(v.tieu_de)}</div>
      ${v.loai === 'duong' ? ptDuong(v.nhan, v.chuoi[0].gt, {thap: 1}) : ptCot(v.nhan, v.chuoi)}<div class="ptnote">${esc(v.nguon || '')}</div></div>`).join('')}
    ${ph && ph.diem && ph.diem.length ? `<div class="card"><div style="font-weight:700;font-size:13.5px;margin-bottom:6px">${esc(ph.ten || 'P/E 4 quý')} của ${esc(r.ma)} (cuối mỗi tháng)</div>
      ${ptDuong(ph.diem.map(x => x[0].slice(5) + '/' + x[0].slice(2, 4)), ph.diem.map(x => x[1]), {vach: [['thấp 10%:', ph.p10], ['trung vị:', ph.trung_vi]], thap: 0, nhan_toi_da: 8})}
      <div class="ptnote">${esc(ph.ghi || '')} ${esc((ph.ten || 'P/E').split(' ')[0])} thấp so với lịch sử không tự dự báo giá.</div></div>` : ''}
  </div>` : ''}

  ${T2.ke_hoach ? `<div class="card" style="margin-top:16px"><div class="pth">Kế hoạch năm và tiến độ</div>
    ${T2.ke_hoach.map(k => { const p = k.dat / k.ke_hoach; return `<div style="display:grid;grid-template-columns:110px minmax(0,1fr) 200px;gap:10px;align-items:center;margin:9px 0;font-size:13px">
      <b>${esc(k.ten)}</b><div style="position:relative;height:12px;background:var(--surface-2);border-radius:6px"><div style="position:absolute;left:0;top:0;bottom:0;width:${Math.min(p, 1) * 100}%;background:${p >= 0.75 ? 'var(--good)' : 'var(--warn)'};border-radius:6px"></div>
      <div style="position:absolute;left:75%;top:-4px;bottom:-4px;width:2px;background:var(--text-primary)"></div></div>
      <span style="text-align:right">${ptF0(k.dat)} / ${ptF0(k.ke_hoach)} tỷ · <b>${ptF0(p * 100)}%</b></span></div>`; }).join('')}
    <div class="ptnote">${esc(T2.ke_hoach_ghi || '')} Vạch dọc = phần thời gian đã qua.</div></div>` : ''}

  <div class="card" style="margin-top:16px"><div class="pth">Nguồn</div>
    <ol style="margin:0;padding-left:20px;font-size:13px;line-height:1.7">${(T2.nguon || []).map(n => `<li><a href="${escA(n.url)}" target="_blank" rel="noopener">${esc(n.ten)}</a></li>`).join('')}</ol></div>`;
}
