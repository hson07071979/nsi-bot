/* ==========================================================================
   p24 — PHÂN TÍCH CHUYÊN SÂU rổ 150 mã (anh Sơn chốt 10/12/2026; SPEC trong Project)
   13/12/2026: không còn tab riêng — khối phân tích nằm trong Chi tiết mã, dưới bảng số liệu quý.
   Dữ liệu: phan_tich/index.json (máy dựng hằng ngày: giá, nhãn) + phan_tich/<MÃ>.json (kh = bản viết tay đã audit).
   Nhãn TÍCH CỰC / QUAN SÁT / TIÊU CỰC tính lại theo giá hôm nay so với giá trị cơ sở 12 tháng.
   Hàm vẽ + CSS ở đây dùng chung với trang Toàn cảnh (p25).
   ========================================================================== */
let _ptMa = null, _ptIdx = null;
const _ptCache = {};
const PT_NHAN = {
  TICH_CUC: ['TÍCH CỰC', 'var(--good)'], QUAN_SAT: ['QUAN SÁT', 'var(--warn)'], TIEU_CUC: ['TIÊU CỰC', 'var(--critical)'],
  KHONG_DG: ['KHÔNG ĐỊNH GIÁ', 'var(--text-muted)'], XEM_LAI: ['ĐANG XEM LẠI', 'var(--warn)'],
};
const ptF0 = x => x == null || !isFinite(x) ? '—' : Math.round(x).toLocaleString('vi-VN');
const ptF1 = (x, n = 1) => x == null || !isFinite(x) ? '—' : (+x).toLocaleString('vi-VN', {minimumFractionDigits: n, maximumFractionDigits: n});
const ptPc = (x, n = 1) => x == null || !isFinite(x) ? '—' : (x >= 0 ? '+' : '−') + ptF1(Math.abs(x) * 100, n) + '%';
const ptNg = x => ptF1(x / 1000, 1);                    // đồng -> nghìn đồng
const ptNhan = (tn, kdg) => kdg ? 'KHONG_DG' : tn == null ? null : (tn >= 0.15 ? 'TICH_CUC' : (tn < -0.05 ? 'TIEU_CUC' : 'QUAN_SAT'));
function ptPill(n, big) {
  if (!n) return `<span class="ptpill" style="background:var(--surface-2);color:var(--text-muted)">chưa có luận điểm</span>`;
  const [t, c] = PT_NHAN[n];
  return `<span class="ptpill${big ? ' big' : ''}" style="background:${c};color:var(--tren-mau)">${t}</span>`;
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
  document.addEventListener('click', ev => { if (ev.target.closest && ev.target.closest('a,button,input,select,[onclick]')) return;
    // điện thoại: chạm vào mã trong bảng mở thẻ xem nhanh (p17/p27), không nhảy thẳng sang trang phân tích
    const _m = ev.target.closest && ev.target.closest('[data-ma]'); if (_m && _m.dataset.ma !== '-' && matchMedia('(max-width:700px)').matches) return;
    const k = ptMaTu(ev.target); if (k) { ev.preventDefault(); moPhanTich(k[1]); } });
}
if (typeof document !== 'undefined') { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ptGanBam); else ptGanBam(); }


function ptCss() {
  if (!document.getElementById('ptcss')) {
    const st = document.createElement('style'); st.id = 'ptcss';
    st.textContent = `
.ptpill{display:inline-block;padding:2px 9px;border-radius:999px;font-size:11.5px;font-weight:700;letter-spacing:.03em;white-space:nowrap}
.ptpill.big{font-size:13px;padding:4px 12px}
.pthead{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;justify-content:space-between;border-bottom:1px solid var(--line);padding-bottom:10px;margin-bottom:14px}
.pthead .sym{font-size:24px;font-weight:800;letter-spacing:-.01em}
/* 20/12/2026: đầu mục kiểu "■ TIÊU ĐỀ + gạch chân" thay dải xanh đặc — nhẹ mắt, số liệu bên dưới nổi hơn */
.ptband{scroll-margin-top:170px;display:flex;justify-content:space-between;align-items:baseline;gap:6px 12px;flex-wrap:wrap;margin:30px 0 12px;padding:0 0 7px;border-bottom:2px solid var(--accent);font-size:12.5px;color:var(--text-muted)}
.ptband b{display:inline-flex;align-items:center;gap:8px;font-size:14px;font-weight:800;letter-spacing:.04em;text-transform:uppercase;color:var(--text-primary)}
.ptband b::before{content:'';width:10px;height:10px;border-radius:2px;background:var(--accent);flex:0 0 10px}
ol.tcdn{list-style:none;counter-reset:tc;margin:4px 0 0;padding:0;display:grid;gap:8px}
ol.tcdn li{counter-increment:tc;position:relative;padding-left:34px;font-size:14.5px;line-height:1.6;max-width:110ch}
ol.tcdn li::before{content:counter(tc);position:absolute;left:0;top:0;width:24px;height:24px;border-radius:50%;background:var(--accent);color:var(--tren-mau);font-size:12px;font-weight:800;line-height:24px;text-align:center;font-variant-numeric:tabular-nums}
.ptgrid{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:16px}
.ptgrid2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.ptgrid>*,.ptgrid2>*{min-width:0}
.ptrec{border-radius:12px;padding:14px 16px;color:var(--tren-mau)}
.ptrec .t{font-size:11px;text-transform:uppercase;letter-spacing:.08em;opacity:.9}
.ptrec .v{font-size:28px;font-weight:800;letter-spacing:-.01em;margin:2px 0}
.ptld{display:grid;grid-template-columns:110px minmax(0,1fr);gap:12px;padding:12px 0;border-top:1px solid var(--line)}
.ptld .so{font-size:22px;font-weight:800;color:var(--accent);font-variant-numeric:tabular-nums}
.ptld .nh{font-size:11.5px;color:var(--text-muted)}
.ptld h4{margin:0 0 4px;font-size:14.5px}
.ptld .hoi{font-size:11px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:var(--accent);margin-bottom:2px}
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
.ptnote{font-size:13px;color:var(--text-muted);line-height:1.5;margin-top:6px}
.ptbar{height:8px;border-radius:5px;background:var(--surface-2);position:relative;overflow:hidden}
.ptbar i{position:absolute;left:0;top:0;bottom:0;background:var(--accent);border-radius:5px}
@media (max-width:900px){.ptgrid,.ptgrid2,.ptg1{grid-template-columns:minmax(0,1fr)!important}.ptld{grid-template-columns:1fr}}
.ptmob{display:none}@media (max-width:600px){.ptvl{display:none}.ptmob{display:flex;justify-content:space-between;font-size:12.5px;margin:2px 10px 0}}`;
    document.head.appendChild(st);
  }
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
  const lo = mn - (mx - mn) * 0.12, hi = mx + (mx - mn) * 0.12;
  const tp = Math.max(o.thap || 0, (hi - lo) < 3 ? 2 : (hi - lo) < 30 ? 1 : 0);
  const x = i => l + (W - l - 8) * i / Math.max(1, gt.length - 1), y = q => t + (H - t - b) * (1 - (q - lo) / (hi - lo || 1));
  let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto">`;
  for (let k = 0; k <= 4; k++) { const q = lo + (hi - lo) * k / 4; s += `<line x1="${l}" x2="${W}" y1="${y(q)}" y2="${y(q)}" stroke="var(--line)"/><text x="${l - 5}" y="${y(q) + 4}" font-size="10" text-anchor="end" fill="var(--text-muted)">${ptF1(q, tp)}</text>`; }
  (o.vach || []).forEach(([ten, q]) => { s += `<line x1="${l}" x2="${W}" y1="${y(q)}" y2="${y(q)}" stroke="var(--text-muted)" stroke-dasharray="4 4"/><text x="${l + 4}" y="${y(q) - 4}" font-size="10" fill="var(--text-muted)">${esc(ten)} ${ptF1(q, Math.max(1, tp))}</text>`; });
  s += `<polyline fill="none" stroke="var(--accent)" stroke-width="2" points="${gt.map((q, i) => q == null ? '' : `${x(i)},${y(q)}`).join(' ')}"/>`;
  const ci = gt.length - 1; s += `<circle cx="${x(ci)}" cy="${y(gt[ci])}" r="4" fill="var(--accent)"/><text x="${x(ci) - 6}" y="${y(gt[ci]) - 8}" font-size="11" text-anchor="end" font-weight="700" fill="var(--text-primary)">${ptF1(gt[ci], Math.max(1, tp))}</text>`;
  const buoc = Math.max(1, Math.ceil(nhan.length / (o.nhan_toi_da || 7)));
  nhan.forEach((n, i) => { if (i % buoc === 0 || (i === nhan.length - 1 && i % buoc >= buoc / 2)) s += `<text x="${x(i)}" y="${H - 6}" font-size="10" text-anchor="middle" fill="var(--text-muted)">${esc(n)}</text>`; });
  return s + '</svg>';
}

/* ---------------- 13/12/2026: khối Phân tích nằm trong trang Chi tiết mã ----------------
   Anh Sơn chốt 13/12/2026: bỏ tab "Phân tích" riêng; khối phân tích hiện ngay dưới bảng số liệu quý của Chi tiết mã.
   - Mã ngoài rổ 150: không hiện gì. Mã trong rổ nhưng chưa viết lại theo chuẩn mới: "đang cập nhật".
   - Lớp 1: tóm tắt A–F (thanh A–F dính trên đầu khối, bấm để mở từng mục; điện thoại = accordion).
   - Lớp 2: nút "Xem phân tích chi tiết" — đối chiếu số liệu, kịch bản, stress test, mốc, dự phóng, so sánh ngành…
   - Tương tác: thanh trượt kịch bản, biểu đồ giá đặt cạnh 3 kịch bản (rê/chạm để xem giả định), tooltip thuật ngữ.
   Trang khách KHÔNG hiện điểm chấm, tỷ trọng, sổ giả lập (chỉ ở trang quản trị /port). */
let _ptCuon = false;          // mở từ nơi khác (bấm mã, #phantich-XXX) -> cuộn tới khối phân tích sau khi vẽ
function moPhanTich(ma) {
  if (ma) _chartSym = ma;
  _ptCuon = true;
  if (secs.bieudo && secs.bieudo.rendered) { secs.bieudo.rendered = false; secs.bieudo.node.innerHTML = ''; }
  go('bieudo');
}
// Giữ tên hàm cho dang_phan_tich.py / liên kết cũ: #phantich mở Chi tiết mã (p7 chuyển hướng trước khi tới đây).
function pagePhanTich(root) { root.innerHTML = ''; moPhanTich(_ptMa); }

const PT_GL = [   // [chữ hiện trên trang, giải nghĩa ngắn]
  ['E/P', 'Lợi suất lợi nhuận = 1 ÷ P/E: coi như "lãi suất" nhận được khi mua cổ phiếu ở giá hôm nay, nếu lợi nhuận giữ nguyên.'],
  ['phân phối', 'Phiên chỉ số giảm với khối lượng lớn hơn phiên trước — dấu hiệu tổ chức đang bán ra.'],
  ['P/E', 'Giá cổ phiếu chia cho lãi mỗi cổ phiếu: trả bao nhiêu đồng cho 1 đồng lãi mỗi năm. Thấp = rẻ, nhưng phải xem lãi đó có bền không.'],
  ['P/B', 'Giá cổ phiếu chia cho giá trị sổ sách (tài sản trừ nợ) mỗi cổ phiếu. Dưới 1 = thị trường trả thấp hơn sổ sách.'],
  ['ROE', 'Lãi trên vốn chủ sở hữu: mỗi 100 đồng vốn của cổ đông làm ra bao nhiêu đồng lãi mỗi năm.'],
  ['CFO', 'Dòng tiền thuần từ hoạt động kinh doanh: tiền mặt thật sự thu về, khác với lãi trên sổ sách.'],
  ['biên lợi nhuận gộp', 'Phần còn lại của doanh thu sau khi trừ giá vốn hàng bán, tính theo %.'],
  ['biên gộp', 'Phần còn lại của doanh thu sau khi trừ giá vốn hàng bán, tính theo %.'],
  ['cổ đông thiểu số', 'Cổ đông khác cùng sở hữu công ty con. Phần lãi của họ bị trừ ra trước khi tính lãi cho cổ đông công ty mẹ.'],
  ['nợ xấu', 'Khoản vay trễ hạn trên 90 ngày (nhóm 3–5), khả năng thu hồi thấp.'],
  ['nợ nhóm 2', 'Khoản vay trễ hạn 10–90 ngày — chưa là nợ xấu nhưng dễ chuyển thành nợ xấu.'],
  ['bao phủ', 'Tiền dự phòng đã trích so với nợ xấu. Trên 100% = đã để riêng đủ tiền cho toàn bộ nợ xấu.'],
  ['LDR', 'Tỷ lệ cho vay trên huy động. Ngân hàng Nhà nước đặt trần 85%.'],
  ['NIM', 'Biên lãi ròng: chênh lệch giữa lãi thu từ cho vay và lãi trả cho người gửi, tính trên tài sản sinh lãi.'],
  ['chi phí vốn', 'Mức lãi tối thiểu nhà đầu tư đòi hỏi khi nắm cổ phiếu, thường cao hơn lãi tiết kiệm.'],
  ['tồn kho', 'Hàng hóa (hoặc đất, dự án) đã bỏ tiền ra nhưng chưa bán được.'],
  ['HRC', 'Thép cuộn cán nóng — nguyên liệu làm ống thép, tôn, vỏ ô tô, kết cấu.'],
  ['liên doanh', 'Công ty làm chung với đối tác; lãi được ghi theo tỷ lệ sở hữu ở dòng lãi liên doanh, không vào doanh thu.'],
  ['sổ sách', 'Giá trị tài sản trừ nợ trên báo cáo tài chính, chia cho số cổ phiếu.'],
  ['dự phòng', 'Khoản ngân hàng (hoặc doanh nghiệp) trích từ lợi nhuận để bù cho khoản có thể mất.'],
];
function ptGl(t) {             // escape trước, rồi gắn tooltip cho lần xuất hiện đầu tiên của mỗi thuật ngữ
  let s = esc(t || ''); const da = new Set();
  PT_GL.forEach(([w, g]) => {
    if (da.has(g)) return;
    const re = new RegExp('(^|[\\s(\'"“,;:—–-])(' + w.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&') + ')(?=[\\s).,;:\'"”—–-]|$)', 'i');
    const m = s.match(re); if (!m) return;
    const i = m.index + m[1].length;
    if (s.lastIndexOf('<', i) > s.lastIndexOf('>', i)) return;           // đang ở trong thẻ
    s = s.slice(0, i) + `<abbr class="ptg" tabindex="0" data-g="${escA(g)}">${m[2]}</abbr>` + s.slice(i + m[2].length);
    da.add(g);
  });
  return s;
}
/* 20/12/2026 (audit UI): in đậm con số có đơn vị trong đoạn luận điểm để mắt quét được dẫn chứng.
   Chỉ đổi cách hiện, không đổi chữ. Bỏ qua phần nằm trong thẻ (tooltip thuật ngữ). */
const PT_SO_RE = /([~≈≤≥+−]?\d[\d.,]*\s?(?:%|tỷ|nghìn tỷ|nghìn|triệu|lần|đồng|điểm|đ(?=[\s.,;:)]|$)))/g;
function ptDam(h) {
  return String(h).split(/(<[^>]+>)/).map((x, i, a) => {
    if (i % 2) return x;
    const mo = a.slice(0, i).filter((t, k) => k % 2 && /^<abbr/.test(t)).length, dong = a.slice(0, i).filter((t, k) => k % 2 && /^<\/abbr/.test(t)).length;
    return mo > dong ? x : x.replace(PT_SO_RE, '<b class="ptso">$1</b>');
  }).join('');
}
const PT_TONE = {tot: 'var(--good)', trung: 'var(--accent)', chu_y: 'var(--warn)', xau: 'var(--critical)'};
const PT_HOI = {A: 'Kết quả kinh doanh và chất lượng lợi nhuận', B: 'Mô hình kinh doanh', C: 'Triển vọng và yếu tố thúc đẩy',
  D: 'Định giá', E: 'Rủi ro và kịch bản xấu', F: 'Quan điểm đầu tư'};
const PT_NGAN = {A: 'Kết quả', B: 'Kinh doanh', C: 'Triển vọng', D: 'Định giá', E: 'Rủi ro', F: 'Quan điểm'};
const ptVnd = s => +String(s).replace(/\./g, '').replace(',', '.');
const ptNgay = s => (s || '').split('-').reverse().join('/');

function ptCss2() {
  if (document.getElementById('ptcss2')) return;
  const st = document.createElement('style'); st.id = 'ptcss2';
  st.textContent = `
.ptk{margin-top:26px}
.ptk h2{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.ptk .meta{font-size:12px;color:var(--text-muted)}
.ptk .td{font-size:20px;line-height:1.35;margin:6px 0 6px;font-weight:750;letter-spacing:-.01em}
.ptk .hr{text-align:right}
.ptk .mc{font-size:14.5px;line-height:1.6;color:var(--text-secondary);margin:0 0 14px}
.ptxn{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;background:color-mix(in srgb,var(--good) 14%,transparent);border:1px solid color-mix(in srgb,var(--good) 45%,transparent);border-radius:12px;padding:10px 14px;margin:0 0 14px;font-size:13.5px}
.ptxn b.t{color:var(--good);letter-spacing:.04em}
.ptgg{position:relative;height:118px;margin:4px 6px 0;touch-action:pan-y}
.ptgg .tr{position:absolute;left:0;right:0;top:58px;height:6px;border-radius:4px;background:linear-gradient(90deg,color-mix(in srgb,var(--critical) 45%,transparent),color-mix(in srgb,var(--warn) 35%,transparent),color-mix(in srgb,var(--good) 45%,transparent))}
.ptgg .b52{position:absolute;top:70px;height:4px;border-radius:3px;background:var(--text-muted);opacity:.45}
.ptgg .bct{position:absolute;top:47px;height:4px;border-radius:3px;background:var(--s7);opacity:.6}
.ptgg .mk{position:absolute;transform:translateX(-50%);text-align:center;white-space:nowrap;cursor:default;outline:none}
.ptgg .mk .d{width:12px;height:12px;border-radius:50%;margin:0 auto;border:2px solid var(--surface-1);box-shadow:0 0 0 1px var(--line)}
.ptgg .mk .l{font-size:11.5px;line-height:1.25}
.ptgg .mk.duoi{top:54px}.ptgg .mk.duoi .l{margin-top:3px}
.ptgg .mk.tren{top:0}.ptgg .mk.tren .l{margin-bottom:3px}
.ptgg .mk.gia .d{width:4px;height:30px;border-radius:2px;background:var(--text-primary);border:0;box-shadow:none}
.ptgg .mk.tt .d{background:transparent;border:2px dashed var(--accent);box-shadow:none}
.ptgg .tip{position:absolute;z-index:5;bottom:calc(100% + 6px);left:50%;transform:translateX(-50%);background:var(--text-primary);color:var(--bg);font-size:12px;line-height:1.45;padding:8px 10px;border-radius:8px;width:max-content;max-width:260px;white-space:normal;text-align:left;display:none;pointer-events:none}
.ptgg .mk:hover .tip,.ptgg .mk:focus .tip{display:block}
.ptgg .mk.duoi .tip{bottom:auto;top:calc(100% + 6px)}
.ptleg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:11.5px;color:var(--text-muted);margin:2px 6px 0}
.ptleg i{display:inline-block;width:14px;height:4px;border-radius:2px;vertical-align:middle;margin-right:5px}
.pttr{display:grid;grid-template-columns:repeat(2,minmax(0,1fr)) minmax(180px,.9fr);gap:14px 18px;align-items:end;margin-top:12px;padding-top:12px;border-top:1px dashed var(--line)}
.pttr label{font-size:12px;color:var(--text-secondary);display:block}
.pttr label b{color:var(--text-primary);font-variant-numeric:tabular-nums}
.pttr input[type=range]{width:100%;accent-color:var(--accent);margin:6px 0 0}
.pttr .kq{font-size:13px;line-height:1.5}
.pttr .kq .v{font-size:22px;font-weight:800;font-variant-numeric:tabular-nums}
.pttr .rs{font-size:11.5px;color:var(--accent);cursor:pointer;background:none;border:0;padding:0;text-decoration:underline}
.ptaf{position:sticky;z-index:30;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(6px);padding:8px 0;margin:16px 0 4px;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px}
.ptaf button{all:unset;cursor:pointer;border:1px solid var(--line);border-left:4px solid var(--c);border-radius:10px;background:var(--surface-1);padding:6px 9px;min-width:0}
.ptaf button:hover,.ptaf button.on{background:var(--surface-2)}
.ptaf button:focus-visible{outline:2px solid var(--accent)}
.ptaf .k{font-size:11px;font-weight:800;color:var(--c);letter-spacing:.05em}
.ptaf .s{font-size:14px;font-weight:750;display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-variant-numeric:tabular-nums}
.ptaf .n{font-size:11px;color:var(--text-muted);display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ptm{border:1px solid var(--line);border-radius:12px;background:var(--surface-1);margin:10px 0;overflow:hidden;scroll-margin-top:var(--ptoff,140px)}
.ptm>summary{list-style:none;cursor:pointer;display:grid;grid-template-columns:34px minmax(0,1fr) auto;gap:12px;align-items:center;padding:12px 14px}
.ptm>summary::-webkit-details-marker{display:none}
.ptm .lt{width:30px;height:30px;border-radius:50%;display:grid;place-items:center;font-weight:800;color:var(--tren-mau);background:var(--c)}
.ptm .q{font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--c)}
.ptm .h{font-size:15px;font-weight:700;line-height:1.35}
.ptm .so{text-align:right;white-space:nowrap}
.ptm .so b{font-size:18px;font-variant-numeric:tabular-nums;color:var(--c)}
.ptm .so span{display:block;font-size:11px;color:var(--text-muted);max-width:180px;white-space:normal}
.ptm .bd{padding:0 14px 14px 60px;font-size:14px;line-height:1.65;color:var(--text-secondary)}
.ptm .bd p{margin:0}
.ptm[open]>summary .chev{transform:rotate(180deg)}
.ptm .so .chev{display:none}
abbr.ptg{text-decoration:underline dotted;text-underline-offset:3px;cursor:help;position:relative;outline:none}
abbr.ptg:hover::after,abbr.ptg:focus::after{content:attr(data-g);position:absolute;z-index:20;left:50%;bottom:calc(100% + 6px);transform:translateX(-50%);width:min(260px,70vw);background:var(--text-primary);color:var(--bg);font-size:12px;line-height:1.45;padding:8px 10px;border-radius:8px;font-weight:400;white-space:normal}
.ptmo{all:unset;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:8px;width:100%;box-sizing:border-box;margin:16px 0 4px;padding:12px;border-radius:12px;border:1px solid var(--accent);color:var(--accent);font-weight:700;font-size:14px}
.ptmo:hover{background:color-mix(in srgb,var(--accent) 8%,transparent)}
.ptmo:focus-visible{outline:2px solid var(--accent)}
.ptct h3{font-size:15px;margin:22px 0 8px;display:flex;gap:8px;align-items:baseline}
.ptct h3 .n{font-size:12px;color:var(--text-muted);font-weight:600}
.ptmoi{padding:12px 16px;border-left:4px solid var(--warn);margin:10px 0}.ptmoi p{margin:6px 0 0;font-size:13.5px;line-height:1.55}
.ptok{font-weight:800}.ptok.khop{color:var(--good)}.ptok.lech{color:var(--critical)}.ptok.chu_y{color:var(--warn)}
.ptul{margin:0;padding-left:18px;font-size:13.5px;line-height:1.6;color:var(--text-secondary)}
.ptbear{min-width:0!important}.ptt.ptcat th{text-align:left}
.ptbear td{vertical-align:top;text-align:left!important;white-space:normal!important;font-size:13.5px;line-height:1.5}
.ptbear td:first-child{width:170px;font-weight:700;color:var(--text-primary)}
@media (min-width:601px){.ptw{min-width:560px}}
@media (max-width:600px){
  .ptmb thead{display:none}.ptmb,.ptmb tbody,.ptmb tr{display:block;min-width:0!important}
  .ptmb tr{padding:8px 10px;border-bottom:1px solid var(--line)}
  .ptmb td{display:block;position:relative;border:0!important;padding:3px 0 3px 38%!important;text-align:left!important;white-space:normal!important;max-width:none!important;min-width:0!important;font-size:13px}
  .ptmb td::before{content:attr(data-l);position:absolute;left:0;top:4px;width:35%;color:var(--text-muted);font-size:11.5px;font-weight:600}
  .ptmb td div{text-align:left!important}
  .ptmb td:first-child{font-weight:700}
  .ptct .ptgrid2{grid-template-columns:minmax(0,1fr)!important}
}
.ptpool{display:flex;gap:8px;align-items:center;flex-wrap:wrap;font-size:12.5px;color:var(--text-muted)}
.ptpool input{padding:7px 10px;border:1px solid var(--line);border-radius:8px;background:var(--surface-1);color:var(--text-primary);width:170px}
@media (max-width:900px){.pttr{grid-template-columns:minmax(0,1fr)}.ptaf{grid-template-columns:repeat(3,minmax(0,1fr))}}
.ptgg .mk.lo2{top:84px}.ptgg.co2{height:146px}
.ptsum{display:none}
@media (max-width:600px){
  .ptk .td{font-size:17.5px}.ptk .hr{text-align:left}
  .ptm .so .chev{display:inline-block;transition:transform .15s;color:var(--text-muted)}
  .ptm>summary{grid-template-columns:30px minmax(0,1fr) auto;gap:10px;padding:11px 12px}
  .ptm .so span{display:none}.ptm .so b{font-size:15px}
  .ptm .bd{padding:0 12px 12px 12px;font-size:14px}
  .ptaf{display:flex;overflow-x:auto;scrollbar-width:none;gap:6px;padding:6px 0}.ptaf::-webkit-scrollbar{display:none}.ptaf button{flex:0 0 auto;min-width:84px;max-width:120px;padding:5px 8px}.ptaf .n{display:none}.ptaf .s{font-size:13px}
  .ptgg .mk.duoi .l{display:none}.ptgg{height:96px}.ptgg.co2{height:96px}.ptgg .mk.lo2{top:54px}
  .ptsum{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;text-align:center;font-size:12.5px;margin:0 4px 4px}.ptsum b{display:block;font-size:14px}
  .ptgg .mk .l{font-size:10.5px}.ptgg .mk.ctx{display:none}
  .ptbear td:first-child{width:110px}
}
/* ---- 20/12/2026 audit UI: luận điểm gọn, hết mảng trắng ----
   Màn rộng: A–F xếp hai cột (mỗi thẻ ~70 ký tự/dòng, vừa mắt); hàng cuối E Rủi ro đứng cạnh F Tóm lại.
   Tiêu đề mục kiểu "■ + gạch chân", câu luận điểm chính đóng khung nhấn trái (màu nhấn xanh). */
.ptk>h2{padding-bottom:8px;border-bottom:2px solid var(--accent);gap:10px}
.ptk>h2::before{content:'';width:10px;height:10px;background:var(--accent);border-radius:2px;flex:0 0 10px}
.ptk .td{font-size:clamp(18px,1.1vw + 12px,22px);max-width:62ch}
.ptk .mc{max-width:none;background:color-mix(in srgb,var(--accent) 7%,var(--surface-1));border:1px solid color-mix(in srgb,var(--accent) 22%,var(--line));border-left:4px solid var(--accent);border-radius:0 12px 12px 0;padding:12px 16px;color:var(--text-primary)}
.ptk .mc .mcl{display:block;font-size:11px;font-weight:800;letter-spacing:.07em;text-transform:uppercase;color:var(--accent);margin-bottom:2px}
.ptm .bd p{max-width:75ch}
b.ptso{color:var(--text-primary);font-weight:680;white-space:nowrap}
.ptm .h{font-size:15.5px}
.ptm .so b{font-size:20px}
@media (min-width:1200px){
  .ptmlist{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;align-items:start;margin:10px 0}
  .ptmlist .ptm{margin:0}
  .ptm .bd{padding:0 16px 16px 60px}
}
#ptm-F{border-color:color-mix(in srgb,var(--c) 45%,var(--line));background:color-mix(in srgb,var(--c) 6%,var(--surface-1))}
#ptm-F .h{font-size:16.5px}
@media (max-width:600px){.ptk .mc{padding:10px 12px}.ptk>h2 .meta{flex-basis:100%;margin-left:20px}}`;
  document.head.appendChild(st);
}

/* Rổ 150 trong trang Chi tiết mã: ô tìm trong rổ (gợi ý có nhãn), đếm số mã đã có phân tích. */
function ptPool(el, chon) {
  if (!el) return;
  ptLay('phan_tich/index.json').then(idx => {
    _ptIdx = idx; _ptRo = new Set(idx.ds.map(x => x.ma));
    const co = idx.ds.filter(x => x.kh);
    el.innerHTML = `<span class="ptpool">
      <input id="ptPoolIn" list="ptPoolList" placeholder="Tìm mã có bài" aria-label="Tìm mã đã có phân tích chuyên sâu" maxlength="8">
      <datalist id="ptPoolList">${idx.ds.map(x => `<option value="${escA(x.ma)}">${esc(x.nganh || '')}${x.kh ? '' : ' · đang cập nhật'}</option>`).join('')}</datalist>
      <span>${co.length}/${idx.ds.length} mã đã có phân tích chuyên sâu</span></span>`;
    const inp = el.querySelector('#ptPoolIn');
    const di = () => { const v = (inp.value || '').trim().toUpperCase(); if (_ptRo.has(v)) { inp.value = ''; _ptCuon = true; chon(v); } };
    inp.onchange = di; inp.onkeydown = e => { if (e.key === 'Enter') di(); };
  }).catch(() => { el.innerHTML = ''; });
}

/* Khối phân tích dưới bảng số liệu quý. root = <div id="ctPhanTich">. */
async function ptKhoi(sym, root) {
  if (!root) return;
  root.setAttribute('data-pt', '1');
  ptCss(); ptCss2();
  root._sym = sym; root.innerHTML = '';
  let idx;
  try { idx = await ptLay('phan_tich/index.json'); } catch (e) { return; }
  if (root._sym !== sym) return;                         // người xem đã đổi mã trong lúc tải
  _ptIdx = idx; _ptRo = new Set(idx.ds.map(x => x.ma));
  const m = idx.ds.find(x => x.ma === sym);
  if (!m) return;                                        // ngoài rổ 150: không hiện gì
  const dau = `<h2>Phân tích chuyên sâu <span class="meta" style="font-weight:400">· rổ ${idx.so_ma} mã thanh khoản lớn nhất</span></h2>`;
  if (!m.kh) {
    root.innerHTML = `<div class="ptk khong-dich">${dau}<div class="card"><b>${esc(sym)} đang được cập nhật phân tích.</b>
      <div class="muted" style="font-size:13px;margin-top:4px">Mỗi mã được đối chiếu lại số liệu với báo cáo tài chính, công ty chứng khoán và tin tức trước khi đăng. Bảng số liệu quý phía trên vẫn cập nhật hằng ngày.</div></div></div>`;
    return;
  }
  let r;
  try { r = await ptLay(`phan_tich/${encodeURIComponent(sym)}.json`); } catch (e) { return; }
  if (root._sym !== sym || !r.kh) return;
  r = Object.assign(ptSach(r), {kh: r.kh});
  root.innerHTML = `<div class="ptk khong-dich">${dau}${ptVeKhoi(r, m, idx)}</div>`;
  ptGanKhoi(root, r, m);
  if (_ptCuon) { _ptCuon = false; setTimeout(() => root.scrollIntoView({behavior: 'smooth', block: 'start'}), 60); }
}

/* 29/12/2026: người đọc gồm cả nhà tuyển dụng → chữ do máy dựng trong báo cáo (tên dòng, ghi chú) hiện theo thuật ngữ chuẩn, bỏ từ nội bộ. Chỉ đổi cách hiện. */
const PT_SACH = [[/(?:LN|[Ll]ãi) cổ đông(?: công ty)?(?: mẹ)?(?! thiểu)/g, 'LNST công ty mẹ'], [/, kho facts NSI/g, ''], [/NSI tính từ/g, 'tính từ'], [/([.!?] )tính từ/g, '$1Tính từ'],
  [/trước khi có mô hình/g, 'trước ngày lập dự phóng'], [/\bDT\b/g, 'doanh thu'], [/\bCTCK\b/g, 'công ty chứng khoán'], [/ ?\bNSI\b/g, '']];
const ptSach = o => typeof o === 'string' ? PT_SACH.reduce((s, [a, b]) => s.replace(a, b), o) : Array.isArray(o) ? o.map(ptSach)
  : o && typeof o === 'object' ? Object.fromEntries(Object.entries(o).map(([k, v]) => [k, ptSach(v)])) : o;

function ptGiaNay(r, m) {
  const hs = m.he_so_cp && m.he_so_cp !== 1 ? m.he_so_cp : 1;   // chia tách sau ngày viết
  const dg = r.dinh_gia, f = v => Math.round(v * hs / 100) * 100;
  return {hs, gia: m.gia || r.gia_tham_chieu, xau: f(dg.xau.gia), cs: f(dg.co_so.gia), tot: f(dg.tot.gia),
          ngay: m.gia ? (_ptIdx && _ptIdx.ngay) : r.ngay_gia};
}

const ptKdg = l => `<div class="card" style="padding:14px 16px"><div class="pth">Vì sao chưa đưa ra giá trị hợp lý</div>
  <p style="margin:6px 0 0">${ptGl((x => x.charAt(0).toUpperCase() + x.slice(1))(String(l).replace(/^Không định giá:\s*/, '')))}</p>
  <p class="ptnote" style="margin-top:8px">Các kịch bản và phép thử trong phần chi tiết vẫn được giữ để tham khảo, nhưng không dùng làm cơ sở đánh giá hay xác định giá trị hợp lý.</p></div>`;

/* 29/12/2026: lời văn viết theo giá ngày viết, còn đánh giá và biểu đồ theo giá hôm nay → nói rõ chỗ lệch. */
function ptMoi(r, m, G) {
  const K = r.kh, g0 = (r.gia_tham_chieu || 0) * G.hs, d = g0 > 0 ? G.gia / g0 - 1 : 0, o = [];
  if (!r.dinh_gia.khong_dinh_gia && (m.nhan === 'XEM_LAI' || K.xem_lai)) o.push(`<p><b>Đánh giá đang được xem lại.</b> ${K.xem_lai ? 'Thông tin mới công bố có thể làm thay đổi giá trị hợp lý trong bài.' : 'Giá cổ phiếu đã giảm từ 20% so với ngày phát hành; chênh lệch so với giá trị hợp lý tăng lên do giá giảm, chưa phản ánh thay đổi trong nền tảng doanh nghiệp.'} Các số liệu bên dưới giữ nguyên theo ngày phát hành để tham khảo.</p>`);
  const kdg = r.dinh_gia.khong_dinh_gia, doi = !kdg && g0 > 0 && ptNhan(G.cs / g0 - 1, false) !== ptNhan(G.cs / G.gia - 1, false);   // giá lệch ít vẫn có thể đổi đánh giá
  if (Math.abs(d) >= 0.05 || doi) o.push(`<p>Báo cáo lập theo giá <b>${ptNg(g0)}</b> ngày ${ptNgay(r.ngay_gia)}; giá nay <b>${ptNg(G.gia)}</b> (${ptPc(d, Math.abs(d) < 0.05 ? 1 : 0)}). Các tỷ lệ trong phần nội dung tính theo giá ngày phát hành; đánh giá và biểu đồ cập nhật theo giá hiện tại.</p>`);
  for (const t of K.tin_moi || []) o.push(`<p><b>${ptNgay(t.ngay)}:</b> ${esc(t.noi_dung)} <span class="muted">→ ${esc(t.tac_dong)}</span> <a href="${escA(t.url)}" target="_blank" rel="noopener">${esc(t.nguon)}</a></p>`);
  return o.length ? `<div class="card ptmoi"><div class="pth">Cập nhật sau ngày phát hành</div>${o.join('')}</div>` : '';
}

function ptVeKhoi(r, m, idx) {
  const K = r.kh, G = ptGiaNay(r, m), gia = G.gia, tn = G.cs / gia - 1;
  const kdg = r.dinh_gia.khong_dinh_gia, nh = !kdg && (m.nhan === 'XEM_LAI' || K.xem_lai) ? 'XEM_LAI' : ptNhan(tn, kdg);
  const xn = K.trang_thai === 'da_xac_nhan' ? `<div class="ptxn"><b class="t">VÙNG GIÁ THAM KHẢO</b>
      <span>Giá tham khảo <b>${esc(K.gia_mua)}</b></span><span>Ngưỡng quản trị rủi ro: ${esc(K.cat_lo)}</span>
      <span class="muted" style="font-size:12px">Dựa trên giá trị hợp lý và kịch bản xấu trong báo cáo; chỉ để tham khảo.</span></div>` : '';
  const af = 'ABCDEF'.split('').map(k => { const x = K.muc[k];
    return `<button data-m="${k}" style="--c:${PT_TONE[x.tone]}" title="${escA(PT_HOI[k] + ' — ' + x.tieu_de)}"><span class="k">${k} · ${PT_NGAN[k]}</span><span class="s">${esc(x.so)}</span><span class="n">${esc(x.nhan)}</span></button>`; }).join('');
  const muc = 'ABCDEF'.split('').map(k => { const x = K.muc[k];
    return `<details class="ptm" id="ptm-${k}" style="--c:${PT_TONE[x.tone]}"${GON && _rong() ? '' : ' open'}>
      <summary><span class="lt">${k}</span><span><span class="q">${esc(PT_HOI[k])}</span><div class="h">${esc(x.tieu_de)}</div></span>
        <span class="so"><b>${esc(x.so)}</b><span>${esc(x.nhan)}</span><span class="chev">▾</span></span></summary>
      <div class="bd"><p>${ptDam(ptGl(x.noi_dung))}</p><div class="ptnote">Nguồn: ${esc(x.nguon)}</div></div></details>`; }).join('');
  return `
  <div class="meta">Cập nhật ${ptNgay(K.cap_nhat)} · số liệu ${esc(K.ky_so_lieu)} · giá ${ptNgay(G.ngay)}${G.hs !== 1 ? ' · giá trị đã chia theo số cổ phiếu mới' : ''}</div>
  <div style="display:flex;justify-content:space-between;gap:12px;align-items:flex-start;flex-wrap:wrap;margin-top:6px">
    <div class="td" style="flex:1 1 420px">${esc(K.tieu_de)}</div>
    <div class="hr">${ptPill(nh, true)}<div class="meta" style="margin-top:4px">Giá ${ptNg(gia)}${kdg ? '' : ` · Giá trị hợp lý ${ptNg(G.cs)} <b class="${tn >= 0 ? 'pos' : 'neg'}">${ptPc(tn)}</b>`}</div></div>
  </div>
  <p class="mc"><span class="mcl">Luận điểm chính</span>${ptGl(K.mot_cau)}</p>
  ${ptMoi(r, m, G)}
  ${xn}
  ${kdg ? ptKdg(kdg) : `
  <div class="card" style="padding:14px 16px 12px">
    <div class="pth" style="margin-bottom:2px">Giá hôm nay so với ba kịch bản <span class="muted" style="text-transform:none;letter-spacing:0;font-weight:400">· rê chuột hoặc chạm vào từng mốc để xem giả định</span></div>
    <div class="ptgg" id="ptgg"></div>
    <div class="ptsum">${[['Xấu', G.xau, 'var(--critical)'], ['Cơ sở', G.cs, 'var(--accent)'], ['Tốt', G.tot, 'var(--good)']].map(([t, v, c]) => `<span><span style="color:${c};font-weight:700">${t}</span><b>${ptNg(v)}</b><span class="${v >= gia ? 'pos' : 'neg'}">${ptPc(v / gia - 1, 0)}</span></span>`).join('')}</div>
    <div class="ptleg"><span><i style="background:var(--text-muted);opacity:.5"></i>vùng giá 52 tuần</span>${K.ct.ctck && K.ct.ctck.ds && K.ct.ctck.ds.length > 1 ? '<span><i style="background:var(--s7);opacity:.6"></i>giá mục tiêu các công ty chứng khoán</span>' : ''}<span><i style="border:2px dashed var(--accent);height:0;width:10px"></i>giá trị theo thanh trượt</span></div>
    ${ptTruotHtml(K.truot)}
  </div>`}
  <div class="ptaf" id="ptaf">${af}</div>
  <div class="ptmlist">${muc}</div>
  <button class="ptmo" id="ptmo" aria-expanded="false">Xem phân tích chi tiết <span>▾</span></button>
  <div class="ptct" id="ptct" hidden></div>
  <p class="ptnote" style="margin-top:14px">Phân tích của Nguyễn Sơn Invest dựa trên báo cáo tài chính, công bố của doanh nghiệp, tin tức và báo cáo công ty chứng khoán (chỉ để tham khảo). Đánh giá được cập nhật hằng ngày theo giá: TÍCH CỰC khi giá trị hợp lý cao hơn giá từ 15%, TIÊU CỰC khi thấp hơn giá trên 5%. Trạng thái ĐANG XEM LẠI áp dụng khi có thông tin trọng yếu mới, hoặc khi giá giảm từ 20% làm thay đổi đánh giá. Nội dung chỉ nhằm cung cấp thông tin, không phải khuyến nghị mua bán.</p>`;
}

function ptTruotHtml(t) {
  if (!t) return '';
  // min căn theo giá trị cơ sở để bước trượt đi qua đúng giả định cơ sở (không bị làm tròn lệch)
  const o = (id, ten, a, buoc, f) => { const mn = +(a[2] - Math.floor((a[2] - a[0]) / buoc + 1e-9) * buoc).toFixed(4);
    return `<label>${ten}: <b id="${id}v">${f(a[2])}</b><input type="range" id="${id}" min="${mn}" max="${a[1]}" step="${buoc}" value="${a[2]}"></label>`; };
  let a = '', b = '';
  if (t.loai === 'pe') {
    a = o('ptT1', 'LNST công ty mẹ 2027', t.ln, t.buoc_ln || 100, v => ptF0(v) + ' tỷ');
    b = o('ptT2', 'P/E thị trường trả', t.he, t.buoc_he || 0.5, v => ptF1(v, 1) + ' lần');
  } else if (t.loai === 'pb') {
    a = o('ptT1', 'LNST công ty mẹ 2027', t.ln, t.buoc_ln || 25, v => ptF0(v) + ' tỷ');
    b = o('ptT2', 'P/B thị trường trả', t.he, t.buoc_he || 0.05, v => ptF1(v, 2) + ' lần');
  } else {
    a = o('ptT1', 'ROE năm 2027', t.roe, t.buoc_roe || 0.1, v => ptF1(v, 1) + '%');
    b = o('ptT2', 'Chi phí vốn', t.coe, t.buoc_coe || 0.1, v => ptF1(v, 1) + '%');
  }
  return `<div class="pttr">${a}${b}<div class="kq">Giá trị theo giả định của bạn<div><span class="v" id="ptTv">—</span> <span id="ptTp"></span></div>
    <div id="ptTn"></div><button class="rs" id="ptTr" type="button">về giả định cơ sở</button></div></div>`;
}

function ptTinh(t, v1, v2) {         // giá trị mỗi cổ phiếu (chưa nhân hệ số chia tách)
  if (t.loai === 'pe') return v1 / t.cp * 1000 * v2;
  if (t.loai === 'pb') return (t.bv + (v1 - t.ln[2]) / t.cp * 1000) * v2;
  if (v2 - t.g <= 0.3) return null;
  return t.bv * Math.max(0, (v1 - t.g) / (v2 - t.g));
}

function ptGanKhoi(root, r, m) {
  const K = r.kh, G = ptGiaNay(r, m), gia = G.gia;
  // ---- biểu đồ giá vs kịch bản ----
  const kb = K.ct.kich_ban, cot = kb.cot;
  const giaTri = [G.xau, G.cs, G.tot];
  // giá mục tiêu CTCK quá cũ/xa (> 1,5 lần kịch bản tốt) không đưa vào thang, tránh ép ba kịch bản vào một góc
  const ctck = ((K.ct.ctck || {}).ds || []).map(x => ptVnd(x.gia) * G.hs).filter(v => v > 0 && v <= G.tot * 1.5);
  const catLo = K.cat_lo ? ptVnd((K.cat_lo.match(/[\d.]{5,}/) || [])[0] || 0) : 0;
  const pts = [...giaTri, gia, ...(m.cao52 ? [m.cao52, m.thap52] : []), ...(ctck.length > 1 ? ctck : []), ...(catLo ? [catLo] : [])];
  const lo = Math.min(...pts) * 0.93, hi = Math.max(...pts) * 1.05;
  const px = v => Math.max(0, Math.min(100, (v - lo) / (hi - lo) * 100));
  const giaDinh = i => kb.dong.filter(d => !d.dam).map(d => `${esc(d.ten)}: <b>${esc(d.gt[i])}</b>`).join('<br>');
  const MAU = ['var(--critical)', 'var(--accent)', 'var(--good)'];
  let h = '';
  if (m.cao52) h += `<div class="b52" style="left:${px(m.thap52)}%;width:${px(m.cao52) - px(m.thap52)}%" title="Vùng giá 52 tuần ${ptNg(m.thap52)}–${ptNg(m.cao52)}"></div>`;
  if (ctck.length > 1) h += `<div class="bct" style="left:${px(Math.min(...ctck))}%;width:${px(Math.max(...ctck)) - px(Math.min(...ctck))}%" title="Giá mục tiêu các CTCK ${ptNg(Math.min(...ctck))}–${ptNg(Math.max(...ctck))}"></div>`;
  h += '<div class="tr"></div>';
  giaTri.forEach((v, i) => {
    h += `<div class="mk duoi" tabindex="0" style="left:${px(v)}%"><div class="d" style="background:${MAU[i]}"></div>
      <div class="l"><b>${esc(cot[i])}</b> ${ptNg(v)}<br><span class="${v >= gia ? 'pos' : 'neg'}">${ptPc(v / gia - 1, 0)}</span></div>
      <div class="tip"><b>Kịch bản ${esc(cot[i].toLowerCase())}: ${ptNg(v)} nghìn</b><br>${giaDinh(i)}</div></div>`;
  });
  h += `<div class="mk tren gia" tabindex="0" style="left:${px(gia)}%"><div class="l"><b>Giá ${ptNg(gia)}</b></div><div class="d"></div>
     <div class="tip">Giá đóng cửa ${ptNgay(G.ngay)}.${m.cao52 ? `<br>52 tuần: ${ptNg(m.thap52)} – ${ptNg(m.cao52)}` : ''}</div></div>`;
  if (catLo) h += `<div class="mk tren ctx" tabindex="0" style="left:${px(catLo)}%"><div class="l" style="color:var(--critical)">Ngưỡng rủi ro ${ptNg(catLo)}</div><div class="d" style="width:2px;height:16px;border-radius:0;background:var(--critical);border:0;box-shadow:none"></div><div class="tip">${esc(K.cat_lo)}</div></div>`;
  h += `<div class="mk tt" id="ptTmk" style="left:0;top:52px;display:none"><div class="d"></div></div>`;
  const gg = root.querySelector('#ptgg');
  if (gg) {
  gg.innerHTML = h;
  // nhãn kịch bản sát nhau thì đẩy nhãn sau xuống hàng dưới (không chồng chữ)
  const w = gg.getBoundingClientRect().width || 600, can = 96 / w * 100;
  let truoc = -1e9, lech = false;
  [...gg.querySelectorAll('.mk.duoi')].map(e => [parseFloat(e.style.left), e]).sort((a, b) => a[0] - b[0]).forEach(([l, e]) => {
    if (l - truoc < can && !lech) { e.classList.add('lo2'); lech = true; gg.classList.add('co2'); } else { lech = false; truoc = l; }
  });
  }

  // ---- thanh trượt ----
  const t = K.truot;
  if (t && root.querySelector('#ptT1')) {
    const i1 = root.querySelector('#ptT1'), i2 = root.querySelector('#ptT2');
    const f1 = t.loai === 'gordon' ? v => ptF1(v, 1) + '%' : v => ptF0(v) + ' tỷ';
    const f2 = t.loai === 'pe' ? v => ptF1(v, 1) + ' lần' : t.loai === 'pb' ? v => ptF1(v, 2) + ' lần' : v => ptF1(v, 1) + '%';
    const coSo = t.loai === 'gordon' ? [t.roe[2], t.coe[2]] : [t.ln[2], t.he[2]];
    const ve = () => {
      const a = +i1.value, b = +i2.value;
      root.querySelector('#ptT1v').textContent = f1(a); root.querySelector('#ptT2v').textContent = f2(b);
      const v0 = ptTinh(t, a, b), v = v0 == null ? null : v0 * G.hs;
      const mk = root.querySelector('#ptTmk');
      if (v == null) { root.querySelector('#ptTv').textContent = '—'; root.querySelector('#ptTp').innerHTML = ''; root.querySelector('#ptTn').innerHTML = '<span class="muted">Chi phí vốn phải cao hơn tăng trưởng dài hạn.</span>'; mk.style.display = 'none'; return; }
      const p = v / gia - 1;
      root.querySelector('#ptTv').textContent = ptNg(v) + ' nghìn';
      root.querySelector('#ptTp').innerHTML = `<b class="${p >= 0 ? 'pos' : 'neg'}">${ptPc(p)}</b> so với giá`;
      root.querySelector('#ptTn').innerHTML = (m.nhan === 'XEM_LAI' || r.kh.xem_lai ? '' : ptPill(ptNhan(p, false))) + ` <span class="muted" style="font-size:11.5px">gần kịch bản ${esc(cot[[0, 1, 2].sort((x, y) => Math.abs(giaTri[x] - v) - Math.abs(giaTri[y] - v))[0]].toLowerCase())}</span>`;
      const doi = Math.abs(a - coSo[0]) > 1e-9 || Math.abs(b - coSo[1]) > 1e-9;
      mk.style.display = doi ? '' : 'none'; mk.style.left = px(v) + '%'; mk.title = 'Giá trị theo thanh trượt ' + ptNg(v);
    };
    i1.oninput = ve; i2.oninput = ve;
    root.querySelector('#ptTr').onclick = () => { i1.value = coSo[0]; i2.value = coSo[1]; ve(); };
    ve();
  }

  // ---- thanh A–F dính ----
  const af = root.querySelector('#ptaf');
  const dat = () => {
    let off = 0;
    const hd = document.querySelector('header.top'); if (hd) off += hd.getBoundingClientRect().height;
    const lb = document.querySelector('.lookbar'); if (lb && getComputedStyle(lb).position === 'sticky' && lb.offsetParent) off += lb.getBoundingClientRect().height;
    af.style.top = off + 'px'; root.style.setProperty('--ptoff', (off + af.getBoundingClientRect().height + 10) + 'px');
  };
  dat(); window.addEventListener('resize', dat, {passive: true});
  const hep = () => window.matchMedia('(max-width:600px)').matches;
  if (hep()) root.querySelectorAll('.ptm').forEach((d, i) => { if (i > 0) d.removeAttribute('open'); });   // điện thoại: accordion, mở A
  af.querySelectorAll('button').forEach(b => b.onclick = () => {
    const d = root.querySelector('#ptm-' + b.dataset.m);
    if (hep()) root.querySelectorAll('.ptm').forEach(x => { if (x !== d) x.removeAttribute('open'); });
    d.setAttribute('open', ''); d.scrollIntoView({behavior: 'smooth', block: 'start'});
  });
  root.querySelectorAll('.ptm').forEach(d => d.addEventListener('toggle', () => {
    if (d.open && hep()) root.querySelectorAll('.ptm').forEach(x => { if (x !== d) x.removeAttribute('open'); });
  }));
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) af.querySelectorAll('button').forEach(b => b.classList.toggle('on', 'ptm-' + b.dataset.m === e.target.id)); }), {rootMargin: '-30% 0px -60% 0px'});
    root.querySelectorAll('.ptm').forEach(d => io.observe(d));
  }

  // ---- lớp 2 ----
  const nut = root.querySelector('#ptmo'), ct = root.querySelector('#ptct');
  nut.onclick = () => {
    const mo = ct.hidden;
    if (mo && !ct.innerHTML) ct.innerHTML = ptChiTiet2(r, m, G);
    ct.hidden = !mo; nut.setAttribute('aria-expanded', String(mo));
    nut.innerHTML = mo ? 'Thu gọn phân tích chi tiết <span>▴</span>' : 'Xem phân tích chi tiết <span>▾</span>';
    if (!mo) nut.scrollIntoView({behavior: 'smooth', block: 'center'});
  };
}

function ptChiTiet2(r, m, G) {
  const K = r.kh, C = K.ct, gia = G.gia, T = r.thong_tin || {}, T2 = r.trang2 || {};
  const OK = {khop: ['✓', 'khớp'], lech: ['✗', 'lệch'], chu_y: ['!', 'chưa đối chiếu trực tiếp']};
  let n = 0; const tieu = (t, phu) => `<h3>${++n}. ${esc(t)}${phu ? ` <span class="n">${esc(phu)}</span>` : ''}</h3>`;
  // the=true: trên điện thoại mỗi dòng thành một thẻ (nhãn cột hiện trước mỗi ô), không phải kéo ngang
  const bang = (dau, hang, cls = '', the = false) => {
    let h = hang; if (the) { let k = 0; h = hang.replace(/<td(?=[\s>])/g, () => `<td data-l="${escA(String(dau[k++ % dau.length]).replace(/<[^>]+>/g, ''))}"`); }
    return `<div class="card" style="padding:0;overflow:auto"><table class="ptt ptw ${cls}${the ? ' ptmb' : ''}"><thead><tr>${dau.map(x => `<th>${x}</th>`).join('')}</tr></thead><tbody>${h}</tbody></table></div>`; };
  let s = '';
  // 1. đối chiếu
  const dc = C.doi_chieu;
  s += tieu('Kiểm chứng số liệu', `${dc.dong.filter(d => d.khop === 'khop').length}/${dc.dong.length} chỉ tiêu khớp`) +
    bang(['Chỉ tiêu', dc.cot_goc || 'BCTC (Vietcap IQ)', 'Nguồn đối chiếu', 'Kết quả'], dc.dong.map(d => `<tr><td style="text-align:left">${esc(d.chi_tieu)}</td><td>${esc(d.nsi)}</td><td>${esc(d.ngoai)}${d.nguon ? `<div class="muted" style="font-size:11px">${esc(d.nguon)}</div>` : ''}</td>
      <td style="white-space:normal;max-width:260px">${d.khop === 'chu_y' && (d.ngoai === '—' || !d.ngoai || d.nsi === '—') ? '<span class="muted">chỉ có một nguồn</span>' : `<span class="ptok ${d.khop}">${OK[d.khop][0]} ${OK[d.khop][1]}</span>`}${d.ghi ? `<div class="muted" style="font-size:11.5px;text-align:left">${esc(d.ghi)}</div>` : ''}</td></tr>`).join(''), '', true) +
    `<div class="ptnote">${esc(dc.ghi)}</div>`;
  // 2. kinh doanh
  s += tieu('Kinh doanh và tài chính') + `<div class="ptgrid2" style="grid-template-columns:repeat(${Math.min(3, C.kinh_doanh.length)},minmax(0,1fr))">${C.kinh_doanh.map(k => `<div class="card"><div style="font-weight:700;font-size:13.5px;margin-bottom:6px">${esc(k.tieu_de)}</div><ul class="ptul">${k.y.map(y => `<li>${ptGl(y)}</li>`).join('')}</ul></div>`).join('')}</div>`;
  // 3. mốc
  s += tieu('Các sự kiện cần theo dõi') + bang(['Khi nào', 'Sự kiện', 'Điều kiện tích cực', 'Tác động', 'Nếu trễ 6–12 tháng'],
    C.moc.map(x => `<tr><td style="text-align:left;white-space:nowrap">${esc(x.khi)}</td><td style="text-align:left;white-space:normal"><b>${esc(x.su_kien)}</b></td><td style="text-align:left;white-space:normal">${esc(x.dieu_kien)}</td><td style="text-align:left;white-space:normal">${esc(x.tac_dong)}</td><td style="text-align:left;white-space:normal" class="muted">${esc(x.neu_tre)}</td></tr>`).join(''), 'ptcat', true);
  // 4. định giá
  const kb = C.kich_ban;
  s += tieu('Định giá theo ba kịch bản', r.dinh_gia.phuong_phap) +
    bang(['', ...kb.cot], kb.dong.map(d => `<tr${d.dam ? ' style="font-weight:700"' : ''}><td style="text-align:left">${esc(d.ten)}</td>${d.gt.map(v => `<td>${esc(v)}</td>`).join('')}</tr>`).join('') +
      `<tr><td style="text-align:left">So với giá ${ptNg(gia)}</td>${[G.xau, G.cs, G.tot].map(v => `<td class="${v >= gia ? 'pos' : 'neg'}">${ptPc(v / gia - 1)}</td>`).join('')}</tr>`) +
    `<div class="ptnote">${esc(kb.ghi || '')}</div>`;
  if (T2.gia_dinh && T2.gia_dinh.length) s += `<div class="card" style="margin-top:12px;padding:0;overflow:auto"><table class="ptt" style="min-width:560px"><thead><tr><th>Giả định</th><th>Xấu</th><th>Cơ sở</th><th>Tốt</th><th style="text-align:left">Căn cứ</th></tr></thead><tbody>
    ${T2.gia_dinh.map(g => `<tr><td style="text-align:left">${esc(g.bien)}</td><td>${esc(g.xau)}</td><td style="font-weight:700">${esc(g.co_so)}</td><td>${esc(g.tot)}</td><td style="text-align:left;font-size:12.5px;white-space:normal" class="muted">${esc(g.can_cu)}</td></tr>`).join('')}</tbody></table></div>`;
  s += `<div class="ptgrid2" style="margin-top:12px"><div class="card"><div class="pth">Kiểm tra sức chịu đựng</div>
      ${C.stress.map(x => `<div class="ptkv" style="display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px"><span style="font-size:13px">${esc(x.tinh_huong)}${x.ghi ? `<div class="muted" style="font-size:11.5px">${esc(x.ghi)}</div>` : ''}</span>
        <b style="text-align:right;white-space:nowrap">${esc(x.gia_tri)}<div class="${/^[−-]/.test(x.so_gia) ? 'neg' : 'pos'}" style="font-size:12px">${esc(x.so_gia)}</div></b></div>`).join('')}</div>
    <div class="card"><div class="pth">Độ nhạy của giá trị cơ sở</div><ul class="ptul">${C.do_nhay.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
      ${C.ctck && C.ctck.ds ? `<div class="pth" style="margin-top:14px">Giá mục tiêu công ty chứng khoán</div>${ptCtck(C.ctck, gia, G)}` : ''}</div></div>`;
  // 5. kịch bản xấu
  const B = C.bear, BT = [['Giả định', B.gia_dinh], ['Bằng chứng ủng hộ', B.ung_ho], ['Bằng chứng phản bác', B.phan_bac], ['Tác động', B.tac_dong], ['Dấu hiệu xác nhận kịch bản xấu', B.xac_nhan], ['Dấu hiệu bác bỏ', B.bac_bo]];
  s += tieu('Luận điểm phản biện: kịch bản xấu') + `<div class="card" style="padding:0;overflow:auto"><table class="ptt ptbear"><tbody>${BT.map(([a, b]) => `<tr><td>${a}</td><td>${ptGl(b)}</td></tr>`).join('')}</tbody></table></div>`;
  // 6. dự phóng
  const dp = r.du_phong;
  if (dp) {
    const dongDP = d => `<tr${d.dam ? ' style="font-weight:700"' : ''}><td style="text-align:left">${esc(d.ten)}</td>${d.gt.map((v, i) => {
      let x = v; if (d.may_tinh && d.dv === 'x') { const eps = dp.dong.find(z => z.ten.startsWith(d.goc || 'EPS')); x = eps && eps.gt[i] ? gia / eps.gt[i] : null; }
      return `<td>${x == null ? '—' : d.dv === 'pct' ? ptPc(x / 100) : d.dv === '%' ? ptF1(x) : d.dv === 'x' ? ptF1(x, d.goc ? 2 : 1) : ptF0(x)}</td>`; }).join('')}</tr>`;
    s += tieu('Dự phóng', 'tỷ đồng, trừ khi ghi khác') + bang(['', ...dp.cot], dp.dong.map(dongDP).join('')) + `<div class="ptnote">${esc(dp.ghi || '')}</div>`;
    const dm = T2.du_phong_mang;
    if (dm && dm.nhom) s += `<div class="card" style="margin-top:12px;padding:0;overflow:auto"><table class="ptt" style="min-width:560px"><thead><tr><th>Theo mảng</th>${dm.cot.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>
      ${dm.nhom.map(g => `<tr><td colspan="${dm.cot.length + 1}" style="text-align:left;font-weight:700;background:var(--surface-2);font-size:12px;text-transform:uppercase;letter-spacing:.05em">${esc(g.ten)}</td></tr>` +
        g.dong.map(d => `<tr${d.dam ? ' style="font-weight:700"' : ''}><td style="text-align:left">${esc(d.ten)}</td>${d.gt.map(v => `<td>${v == null ? '—' : (Math.abs(v) < 100 && v % 1 !== 0 ? ptF1(v) : ptF0(v))}</td>`).join('')}</tr>`).join('')).join('')}</tbody></table></div>`;
  }
  // 7. so sánh ngành + 8. lịch sử định giá
  const sn = r.so_nganh, ph = T2.pe_lich_su;
  if (sn || (ph && ph.diem && ph.diem.length)) {
    s += tieu('So sánh và lịch sử định giá') + '<div class="ptgrid2">';
    if (sn) {
      const laPB = sn.chi_so === 'P/B', vh = gia * (T.cp_luu_hanh_trieu || 0) / 1e3;
      const ds = [{ma: r.ma, pe: laPB ? (T.von_csh_ty ? vh / T.von_csh_ty : null) : (T.lnst_ttm_ty ? vh / T.lnst_ttm_ty : null), toi: 1}, ...sn.ma].filter(x => x.pe && x.pe > 0);
      const mx = Math.max(...ds.map(x => x.pe)) * 1.15;
      s += `<div class="card"><div class="pth">${laPB ? 'P/B' : 'P/E'} so với doanh nghiệp cùng ngành</div><div class="muted" style="font-size:12px">${esc(sn.tieu_chi)}</div>
        ${ds.map(x => `<div style="display:grid;grid-template-columns:52px minmax(0,1fr) 46px;gap:8px;align-items:center;margin:7px 0;font-size:13px"><b style="${x.toi ? 'color:var(--accent)' : ''}">${esc(x.ma)}</b><div class="ptbar"><i style="width:${x.pe / mx * 100}%;${x.toi ? '' : 'background:var(--text-muted)'}"></i></div><span style="text-align:right">${ptF1(x.pe, laPB ? 2 : 1)}</span></div>`).join('')}
        <div class="ptnote">${esc(sn.ghi || '')}</div></div>`;
    }
    if (ph && ph.diem && ph.diem.length) s += `<div class="card"><div class="pth">${esc(ph.ten || 'P/E 4 quý')} của ${esc(r.ma)} (cuối mỗi tháng)</div>
      ${ptDuong(ph.diem.map(x => x[0].slice(5) + '/' + x[0].slice(2, 4)), ph.diem.map(x => x[1]), {vach: [['thấp 10%:', ph.p10], ['trung vị:', ph.trung_vi]], thap: 0, nhan_toi_da: 8})}
      <div class="ptnote">${esc(ph.ghi || '')} Định giá thấp so với lịch sử không đồng nghĩa giá sẽ tăng.</div></div>`;
    s += '</div>';
  }
  // 9. theo dõi quý
  const tq = T2.theo_doi_quy || [];
  if (tq.length) s += tieu('Theo dõi theo quý', 'LNST công ty mẹ, tỷ đồng · ◆ số thực tế') + bang(['Kỳ', 'Cùng kỳ', 'Xấu', 'Cơ sở', 'Tốt', 'Thực tế', 'So với cơ sở'],
    tq.map(q => `<tr><td style="text-align:left">${esc(q.ky)}</td><td>${ptF0(q.cung_ky)}</td><td>${q.xau == null ? '—' : ptF0(q.xau)}</td><td style="font-weight:700">${q.co_so == null ? '—' : ptF0(q.co_so)}</td><td>${q.tot == null ? '—' : ptF0(q.tot)}</td>
      <td>${q.thuc_te == null ? '<span class="muted">chờ BCTC</span>' : '◆ ' + ptF0(q.thuc_te)}</td><td>${q.thuc_te != null && q.co_so ? ptPc(q.thuc_te / q.co_so - 1) : (q.ghi ? `<span class="muted">${esc(q.ghi)}</span>` : '')}</td></tr>`).join(''), '', true);
  // 10. sai khi + nguồn
  s += tieu('Điều kiện khiến luận điểm mất hiệu lực') + `<div class="card"><ul class="ptul">${C.sai_khi.map(x => `<li>${esc(x)}</li>`).join('')}</ul><div class="ptnote"><b>Cập nhật tiếp theo:</b> ${esc(C.xem_lai)}</div></div>`;
  if (C.nguon && C.nguon.length) s += tieu('Nguồn') + `<div class="card"><ol style="margin:0;padding-left:20px;font-size:13px;line-height:1.7">${C.nguon.map(x => `<li>${x.url ? `<a href="${escA(x.url)}" target="_blank" rel="noopener">${esc(x.ten)}</a>` : esc(x.ten)}</li>`).join('')}</ol></div>`;
  return s;
}

function ptCtck(c, gia, G) {
  const ds = c.ds.map(x => ({t: x.ten, v: ptVnd(x.gia) * G.hs})).filter(x => x.v > 0);
  const mx = Math.max(...ds.map(x => x.v), gia, G.cs) * 1.06;
  return ds.map(x => `<div style="display:grid;grid-template-columns:minmax(90px,140px) minmax(0,1fr) 62px;gap:8px;align-items:center;margin:5px 0;font-size:12.5px">
      <span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(x.t)}</span>
      <div style="position:relative;height:10px;background:var(--surface-2);border-radius:5px"><div style="position:absolute;left:0;top:0;bottom:0;width:${x.v / mx * 100}%;background:var(--s7);opacity:.7;border-radius:5px"></div>
        <div style="position:absolute;left:${gia / mx * 100}%;top:-3px;bottom:-3px;width:2px;background:var(--text-primary)"></div>
        <div style="position:absolute;left:${G.cs / mx * 100}%;top:-3px;bottom:-3px;width:2px;background:var(--accent)"></div></div>
      <b style="text-align:right">${ptNg(x.v)}</b></div>`).join('') +
    `<div class="ptnote">vạch đen = giá ${ptNg(gia)} · vạch xanh = giá trị hợp lý ${ptNg(G.cs)}. ${esc(c.ghi || '')}</div>`;
}
