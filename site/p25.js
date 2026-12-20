/* ==========================================================================
   TOÀN CẢNH THỊ TRƯỜNG cho khách (11/12/2026, anh Sơn duyệt).
   Đèn thị trường NSI lấy từ D.regime (đã nhúng trong trang); định giá rổ 150, bức tranh 150 báo cáo,
   lãi suất – vĩ mô, khối ngoại, hàng hóa → ngành lấy từ phan_tich/toan_canh.json (toan_canh.py).
   Dùng lại hàm vẽ và CSS của trang Phân tích (p24.js: ptCss, ptDuong, ptPill, ptPc, ptF1…).
   Bấm vào mã (ô .sym) mở trang phân tích mã đó.
   ========================================================================== */
const TC_XU = { tang: ['▲ tăng', 'pos'], giam: ['▼ giảm', 'neg'], ngang: ['▬ đi ngang', 'muted'] };
const TC_DEN_Y = {
  XANH: 'Thị trường khỏe: chỉ số trên các đường trung bình, ít phiên bán tháo. Hệ thống NSI giải ngân đủ cỡ.',
  VANG: 'Thị trường đang hồi nhưng chưa chắc chắn. Hệ thống NSI chỉ giải ngân khoảng 60% cỡ lệnh thường.',
  CAM: 'Thị trường yếu, nhiều phiên bán ra. Hệ thống NSI hạ tỷ trọng, chỉ mua rất chọn lọc.',
  DO: 'Thị trường xấu: chỉ số dưới các đường trung bình và nhiều phiên phân phối. Hệ thống NSI giữ tiền mặt là chính.',
};

function tcDen() {
  const R = (typeof D !== 'undefined' && D.regime) || [];
  if (!R.length) return '';
  const L = R[R.length - 1], n = Math.min(120, R.length), seg = R.slice(-n);
  const W = 640, H = 200, l = 44, b = 34, t = 12;
  const v = seg.flatMap(r => [r.vni, r.vma50].filter(x => x != null)), mn = Math.min(...v), mx = Math.max(...v);
  const lo = mn - (mx - mn) * 0.08, hi = mx + (mx - mn) * 0.08;
  const x = i => l + (W - l - 8) * i / Math.max(1, n - 1), y = q => t + (H - t - b) * (1 - (q - lo) / (hi - lo || 1));
  let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto">`;
  for (let k = 0; k <= 4; k++) { const q = lo + (hi - lo) * k / 4; s += `<line x1="${l}" x2="${W}" y1="${y(q)}" y2="${y(q)}" stroke="var(--line)"/><text x="${l - 5}" y="${y(q) + 4}" font-size="10" text-anchor="end" fill="var(--text-muted)">${ptF0(q)}</text>`; }
  s += `<polyline fill="none" stroke="var(--text-muted)" stroke-dasharray="4 3" stroke-width="1.4" points="${seg.map((r, i) => r.vma50 == null ? '' : `${x(i)},${y(r.vma50)}`).join(' ')}"/>`;
  s += `<polyline fill="none" stroke="var(--accent)" stroke-width="2" points="${seg.map((r, i) => `${x(i)},${y(r.vni)}`).join(' ')}"/>`;
  const bw = (W - l - 8) / n;
  seg.forEach((r, i) => { s += `<rect x="${x(i) - bw / 2}" y="${H - b + 6}" width="${bw + 0.3}" height="9" fill="var(${LIGHTVAR[r.light] || '--line'})"><title>${r.date}: đèn ${LIGHTNAME[r.light] || ''}</title></rect>`; });
  [0, Math.floor(n / 2), n - 1].forEach(i => { s += `<text x="${x(i)}" y="${H - 4}" font-size="10" text-anchor="${i === 0 ? 'start' : i === n - 1 ? 'end' : 'middle'}" fill="var(--text-muted)">${seg[i].date.split('-').reverse().slice(0, 2).join('/')}</text>`; });
  s += '</svg>';
  const tren = (a, b2) => a != null && b2 != null ? (a >= b2 ? '<b class="pos">trên</b>' : '<b class="neg">dưới</b>') : '—';
  return `<div class="ptgrid" style="grid-template-columns:300px minmax(0,1fr)">
    <div><div class="ptrec" style="background:var(${LIGHTVAR[L.light]})">
        <div class="t">Đèn thị trường NSI · ${L.date.split('-').reverse().join('/')}</div><div class="v">${(LIGHTNAME[L.light] || '').toUpperCase()}</div>
        <div style="font-size:12.5px;line-height:1.5">${TC_DEN_Y[L.light] || ''}</div></div>
      <div style="margin-top:10px">
        <div class="ptkv"><span>VN-Index</span><b>${ptF1(L.vni, 2)}</b></div>
        <div class="ptkv"><span>VN-Index so với đường trung bình 50 phiên</span><span>${tren(L.vni, L.vma50)}</span></div>
        <div class="ptkv"><span>Chỉ số đều trọng số so với đường 200 phiên</span><span>${tren(L.g1, L.g1ma)}</span></div>
        <div class="ptkv"><span>Phiên bán tháo (phân phối) trong 25 phiên</span><b class="${L.dd >= 5 ? 'neg' : L.dd >= 3 ? '' : 'pos'}">${L.dd}</b></div>
        <div class="ptkv"><span>Số mã nằm trên đường 50 phiên</span><b>${ptF1(L.br50 * 100, 0)}%</b></div></div></div>
    <div><div class="pth">VN-Index 120 phiên · dải màu = đèn từng phiên</div>${s}
      <div class="ptnote">Đường liền: VN-Index. Đường đứt: trung bình 50 phiên. Đèn do bộ máy NSI tính sau mỗi phiên từ ba cổng: xu hướng chỉ số, xu hướng mặt bằng cổ phiếu, số phiên bán tháo.</div></div></div>`;
}

function tcDinhGia(G) {
  if (!G || !G.pe) return '';
  const c = G.chuoi_pe || [];
  const vach = [['trung vị', G.pe_trung_vi_ls], ['thấp 10%', G.pe_p10_ls]].filter(v => v[1] != null);
  const ch = G.chenh_ep_ls;
  return `<div class="ptgrid" style="grid-template-columns:300px minmax(0,1fr)">
    <div>
      <div class="ptkv"><span>P/E cả rổ 150 mã</span><b>${ptF1(G.pe, 1)} lần</b></div>
      <div class="ptkv"><span>P/B cả rổ</span><b>${ptF1(G.pb, 2)} lần</b></div>
      <div class="ptkv"><span>ROE cả rổ (4 quý)</span><b>${ptF1(G.roe * 100, 1)}%</b></div>
      <div class="ptkv"><span>Lợi suất lợi nhuận E/P (= 1 ÷ P/E)</span><b>${ptF1(G.ep * 100, 1)}%</b></div>
      <div class="ptkv"><span>Lãi tiết kiệm 12 tháng</span><b>${G.ls_tiet_kiem != null ? ptF1(G.ls_tiet_kiem, 1) + '%' : '—'}</b></div>
      <div class="ptkv"><span>Phần bù của cổ phiếu so với gửi tiết kiệm</span><b class="${ch == null ? '' : ch < 0.02 ? 'neg' : 'pos'}">${ch == null ? '—' : (ch >= 0 ? '+' : '−') + ptF1(Math.abs(ch) * 100, 1) + ' điểm'}</b></div>
      <div class="ptnote">Mua cả rổ ở giá hôm nay giống như nhận "lãi" bằng lợi nhuận doanh nghiệp ${ptF1(G.ep * 100, 1)}%/năm, đổi lại chịu biến động giá. Phần bù càng mỏng, cổ phiếu càng kém hấp dẫn so với gửi tiết kiệm.</div></div>
    <div><div class="pth">P/E trung vị các mã trong rổ, cuối mỗi tháng</div>
      ${c.length > 3 ? ptDuong(c.map(x => x[0].slice(5) + '/' + x[0].slice(2, 4)), c.map(x => x[1]), { vach, nhan_toi_da: 8 }) : '<div class="muted">Chưa đủ lịch sử.</div>'}
      <div class="ptnote">${esc(G.ghi || '')}</div></div></div>`;
}

function tcBang(ds, cot, the) {
  /* the = true: trên điện thoại mỗi dòng thành một thẻ (nhãn cột hiện trước giá trị) */
  const td = c => the ? ` data-l="${esc(c[0])}"` : '';
  return `<div style="overflow-x:auto"><table class="ptt ptnho${the ? ' tcthe' : ''}" style="width:100%"><thead><tr>${cot.map(c => `<th>${c[0]}</th>`).join('')}</tr></thead><tbody>
    ${ds.map(x => `<tr>${cot.map(c => `<td${td(c)}>${the ? '<span>' + c[1](x) + '</span>' : c[1](x)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
}

function tcCss() {
  if (document.getElementById('tccss')) return;
  const st = document.createElement('style'); st.id = 'tccss';
  st.textContent = `.tcnd{background:var(--card,#fff);border-left:3px solid var(--accent,#2b6cb0);padding:10px 12px;margin:8px 0 10px;font-size:13.5px;line-height:1.6;border-radius:4px}
@media (max-width:600px){
  table.tcthe thead{display:none}
  table.tcthe tr{display:block;padding:10px 0;border-bottom:1px solid var(--line,#e5e5e5)}
  table.tcthe td{display:flex;justify-content:space-between;align-items:baseline;gap:12px;white-space:normal!important;border:0!important;padding:3px 0!important;text-align:right!important}
  table.tcthe td::before{content:attr(data-l);color:var(--muted,#888);font-size:11px;text-transform:uppercase;letter-spacing:.04em;text-align:left;flex:0 0 auto}
  table.tcthe{min-width:0!important;width:100%!important}
  table.tcthe tbody{display:block}
  table.tcthe td>span{text-align:right;min-width:0}
  table.tcthe td:first-child{display:block;text-align:left!important}
  table.tcthe td:first-child::before{display:none}
  table.tcthe td:first-child>span{display:block;text-align:left}
}`;
  document.head.appendChild(st);
}

function tcViMo(M) {
  if (!M || (!M.vn.length && !M.quoc_te.length)) return '<div class="muted">Chưa có số liệu vĩ mô.</div>';
  const xu = x => { const v = TC_XU[x.xu]; return v ? `<span class="${v[1]}">${v[0]}</span>` : '—'; };
  const so = x => `${ptF1(x.gt, x.dv === 'đồng' ? 0 : (Math.abs(x.gt) >= 100 ? 1 : 2))} <span class="muted">${esc(x.dv || '')}</span>`;
  const vn = M.vn.length ? tcBang(M.vn, [
    ['Việt Nam', x => esc(x.ten)],
    ['Mới nhất', so], ['Kỳ', x => esc(x.ky || '')], ['Xu hướng', xu],
    ['Nguồn', x => `<span class="muted" title="${esc(x.ly_do || '')}">${esc((x.nguon || '').replace(/\s*\(tin RSS\)/, ''))}</span>`]], true) : '';
  const qt = M.quoc_te.length ? tcBang(M.quoc_te, [
    ['Quốc tế', x => esc(x.ten)], ['Mới nhất', so], ['20 phiên', x => x.thay_doi == null ? '—' : (x.do === 'diem' ? (x.thay_doi >= 0 ? '+' : '−') + ptF1(Math.abs(x.thay_doi), 2) + ' điểm' : ptPc(x.thay_doi / 100))],
    ['Xu hướng', xu]], true) : '';
  return `<div class="ptgrid2"><div>${vn}<div class="ptnote">Lãi suất tiết kiệm, cho vay, tín dụng: NSI đọc từ báo cáo Cục Thống kê và tin tức trong ngày (cập nhật ${esc((M.ngay_vn || '').split('-').reverse().join('/'))}). Mỗi chỉ tiêu giữ số của tin gần nhất cho tới khi có số mới. Rê chuột vào nguồn để xem câu gốc.</div></div>
    <div>${qt}<div class="ptnote">FRED, Yahoo Finance · cập nhật ${esc((M.ngay_qt || '').split('-').reverse().join('/'))}. Lãi suất Mỹ và đồng đô la mạnh lên thường kéo khối ngoại rút khỏi thị trường mới nổi.</div></div></div>`;
}

function tcKhoiNgoai(K) {
  if (!K) return '<div class="muted">Chưa có số liệu khối ngoại.</div>';
  const c = K.chuoi, W = 640, H = 170, l = 48, b = 22, t = 10;
  const v = c.map(x => x[1]), mx = Math.max(0, ...v) * 1.1 || 1, mn = Math.min(0, ...v) * 1.1;
  const y = q => t + (H - t - b) * (mx - q) / (mx - mn || 1), bw = (W - l - 8) / c.length;
  let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto">`;
  for (let k = 0; k <= 4; k++) { const q = mn + (mx - mn) * k / 4; s += `<line x1="${l}" x2="${W}" y1="${y(q)}" y2="${y(q)}" stroke="var(--line)"/><text x="${l - 5}" y="${y(q) + 4}" font-size="10" text-anchor="end" fill="var(--text-muted)">${ptF0(q)}</text>`; }
  s += `<line x1="${l}" x2="${W}" y1="${y(0)}" y2="${y(0)}" stroke="var(--text-muted)"/>`;
  c.forEach((x, i) => { s += `<rect x="${l + i * bw + bw * 0.12}" y="${Math.min(y(0), y(x[1]))}" width="${bw * 0.76}" height="${Math.abs(y(0) - y(x[1]))}" fill="var(${x[1] >= 0 ? '--good' : '--critical'})"><title>${x[0].split('-').reverse().join('/')}: ${ptF0(x[1])} tỷ</title></rect>`; });
  [0, c.length - 1].forEach(i => { s += `<text x="${l + i * bw + bw / 2}" y="${H - 5}" font-size="10" text-anchor="${i ? 'end' : 'start'}" fill="var(--text-muted)">${c[i][0].split('-').reverse().slice(0, 2).join('/')}</text>`; });
  s += '</svg>';
  const top = (L, tieu) => `<div><div class="pth">${tieu} · 20 phiên</div>${tcBang(L, [['Mã', x => `<span class="sym">${esc(x.ma)}</span>`], ['Tỷ đồng', x => `<b class="${x.ty >= 0 ? 'pos' : 'neg'}">${ptF0(x.ty)}</b>`]])}</div>`;
  return `<div class="ptgrid" style="grid-template-columns:minmax(0,1fr) 380px">
    <div><div class="pth">Mua/bán ròng của khối ngoại mỗi phiên, 60 phiên (tỷ đồng)</div>${s}
      <div class="ptnote">20 phiên: <b class="${K.rong20 >= 0 ? 'pos' : 'neg'}">${K.rong20 >= 0 ? 'mua' : 'bán'} ròng ${ptF0(Math.abs(K.rong20))} tỷ</b> · 60 phiên: ${K.rong60 >= 0 ? 'mua' : 'bán'} ròng ${ptF0(Math.abs(K.rong60))} tỷ. ${esc(K.ghi || '')}</div></div>
    <div class="ptgrid2" style="gap:10px">${top(K.mua_rong, 'Mua ròng nhiều nhất')}${top(K.ban_rong, 'Bán ròng nhiều nhất')}</div></div>`;
}

function tcBucTranh(B) {
  if (!B) return '';
  const d = B.dem || {}, tong = B.so_bao_cao || 1;
  const thanh = ['TICH_CUC', 'QUAN_SAT', 'TIEU_CUC', 'KHONG_DG'].filter(k => d[k]).map(k =>
    `<div title="${PT_NHAN[k][0]}: ${d[k]} mã" style="flex:${d[k]};background:${PT_NHAN[k][1]};color:#fff;font-size:12px;font-weight:700;padding:6px 8px;white-space:nowrap;overflow:hidden">${PT_NHAN[k][0]} ${d[k]}</div>`).join('');
  const ng = tcBang(B.theo_nganh, [
    ['Ngành', x => esc(x.nganh)], ['Số mã', x => x.so_ma], ['Tiềm năng trung vị', x => `<b class="${x.tiem_nang_tv >= 0 ? 'pos' : 'neg'}">${ptPc(x.tiem_nang_tv, 0)}</b>`],
    ['Tích cực / tiêu cực', x => `<span class="pos">${x.tich_cuc}</span> / <span class="neg">${x.tieu_cuc}</span>`],
    ['Mã tiềm năng cao nhất', x => x.ma.slice(0, 3).map(m => `<span class="sym">${esc(m.ma)}</span> <span class="muted">${ptPc(m.tn, 0)}</span>`).join(' · ')]], true);
  const top = (L, tieu) => `<div><div class="pth">${tieu} · 20 phiên</div>${tcBang(L, [['Mã', x => `<span class="sym">${esc(x.ma)}</span>`], ['Giá', x => ptNg(x.gia)], ['Cơ sở', x => ptNg(x.co_so)],
    ['Tiềm năng', x => `<b class="${x.tn >= 0 ? 'pos' : 'neg'}">${ptPc(x.tn, 0)}</b>`]])}</div>`;
  return `<div style="display:flex;border-radius:8px;overflow:hidden;margin-bottom:10px">${thanh}</div>
    <div class="ptnote" style="margin-bottom:12px">${tong} báo cáo · tiềm năng trung vị ${ptPc(B.tiem_nang_tv, 0)} so với giá trị cơ sở 12 tháng. Nhãn tính lại mỗi ngày theo giá đóng cửa.</div>
    <div class="ptgrid" style="grid-template-columns:minmax(0,1fr) 380px"><div><div class="pth">Theo ngành (xếp theo vốn hóa)</div>${ng}</div>
      <div style="display:grid;gap:12px">${top(B.tich_cuc_nhat, 'Tiềm năng cao nhất (thanh khoản ≥ 50 tỷ/phiên)')}${top(B.tieu_cuc_nhat, 'Giá đang cao nhất so với giá trị')}</div></div>
    <div class="card" id="tcAll" style="margin-top:14px"></div>`;
}

function tcHangHoa(M) {
  if (!M || !M.hang_hoa.length) return '';
  const CH = { '+': ['hưởng lợi khi giá tăng', 'pos'], '−': ['bất lợi khi giá tăng', 'neg'], '±': ['hai chiều', 'muted'] };
  return tcBang(M.hang_hoa, [
    ['Hàng hóa', x => `<b>${esc(x.ten)}</b><div class="muted" style="font-size:11.5px">${esc(x.mo_ta)}</div>`],
    ['Giá', x => `${ptF1(x.gt, Math.abs(x.gt) >= 100 ? 1 : 2)} <span class="muted">${esc(x.dv || '')}</span>`],
    ['20 phiên', x => x.thay_doi == null ? '—' : ptPc(x.thay_doi / 100)],
    ['Xu hướng', x => { const v = TC_XU[x.xu]; return v ? `<span class="${v[1]}">${v[0]}</span>` : '—'; }],
    ['Mã chịu tác động', x => x.ma.map(m => `<span class="sym">${esc(m.ma)}</span><span class="${CH[m.chieu][1]}" title="${CH[m.chieu][0]}" style="font-size:11px"> ${m.chieu}</span>`).join(' · ')]], true);
}

function pageToanCanh(root) {
  ptCss(); tcCss();
  root.innerHTML = '<div class="muted">Đang tải toàn cảnh…</div>';
  Promise.all([ptLay('phan_tich/toan_canh.json'), ptLay('phan_tich/index.json')]).then(([T, I]) => {
    _ptIdx = I;
    const R = (typeof D !== 'undefined' && D.regime) || [], L = R[R.length - 1];
    const den = L ? `Đèn thị trường NSI đang ${(LIGHTNAME[L.light] || '').toUpperCase()}: ${TC_DEN_Y[L.light] || ''}` : null;
    const doc = [den].concat(T.doc_nhanh || []).filter(Boolean);
    // 13/12/2026: nhận định viết mỗi ngày theo khung cố định (toan_canh_ld.py) — chỉ có khi đúng ngày số liệu
    const LD = T.luan_diem || null, LM = (LD && LD.muc) || {};
    const nd = k => { const m = LM[k]; return m ? `<div class="tcnd"><div><b>Nhận định:</b> ${esc(m.nhan_dinh)}</div>
      <div class="muted" style="margin-top:4px"><b>Điều làm thay đổi:</b> ${esc(m.doi_khi)}</div></div>` : ''; };
    const muc = (so, ten, mo, noi, k) => `<div class="ptband" id="tc-${so}"><b>${so} · ${ten}</b><span>${mo}</span></div>${nd(k)}${noi}`;
    const ldTop = LD ? `<div class="card tcld" style="margin-bottom:10px"><div class="pth">Nhận định hôm nay</div>
        <div style="font-size:18px;font-weight:700;line-height:1.35;margin:2px 0 8px">${esc(LD.tieu_de)}</div>
        <ol class="tcdn">${(LD.tom_tat || []).map(x => `<li>${typeof ptDam === 'function' ? ptDam(esc(x)) : esc(x)}</li>`).join('')}</ol></div>` : '';
    const ldEnd = LD ? `<div class="card tcld" style="margin-top:14px"><div class="pth">Kết luận</div>
        <div style="font-size:14px;line-height:1.65">${esc(LD.ket_luan)}</div>
        <div class="muted" style="font-size:13px;margin-top:8px"><b>Nhận định này sai khi:</b></div>
        <ul style="margin:2px 0 0;padding-left:18px;font-size:13px;line-height:1.6">${(LD.sai_khi || []).map(x => `<li>${esc(x)}</li>`).join('')}</ul></div>` : '';
    root.innerHTML = `
      <div class="pthead"><div><span class="sym" style="text-decoration:none;cursor:default">Toàn cảnh thị trường</span>
        <div class="muted" style="font-size:12px">NGUYỄN SƠN INVEST · cập nhật ${esc((T.ngay || '').split('-').reverse().join('/'))} · số liệu sau phiên</div></div>
        <a href="#" id="tcpt">Xem phân tích 150 mã →</a></div>
      ${ldTop}
      <div class="card" style="margin-bottom:6px"><div class="pth">Đọc nhanh${LD ? ' — số liệu' : ''}</div>
        <ol class="tcdn">${doc.map(x => `<li>${typeof ptDam === 'function' ? ptDam(esc(x)) : esc(x)}</li>`).join('')}</ol></div>
      ${muc(1, 'Nhiệt độ thị trường', 'đèn NSI · VN-Index', tcDen(), 'nhiet_do')}
      ${muc(2, 'Định giá', 'rổ 150 mã thanh khoản lớn nhất', tcDinhGia(T.dinh_gia), 'dinh_gia')}
      ${muc(3, 'Lãi suất và vĩ mô', 'Việt Nam · quốc tế', tcViMo(T.vi_mo), 'vi_mo')}
      ${muc(4, 'Dòng tiền khối ngoại', 'toàn sàn HOSE + HNX', tcKhoiNgoai(T.khoi_ngoai), 'khoi_ngoai')}
      ${muc(5, 'Bức tranh 150 báo cáo phân tích', 'bấm vào mã để xem báo cáo', tcBucTranh(T.buc_tranh))}
      ${muc(6, 'Hàng hóa và ngành', 'giá thế giới tác động tới mã nào', tcHangHoa(T.vi_mo), 'nganh')}
      ${ldEnd}
      <div class="ptnote" style="margin-top:16px">Trang tổng hợp số liệu, không phải lời khuyên mua bán. Đèn thị trường và định giá do bộ máy NSI tính; lãi suất, tỷ giá, hàng hóa ghi rõ nguồn từng dòng. Mọi câu "đọc nhanh" sinh từ số theo luật cố định, không dự báo.${LD ? ` Phần "Nhận định" do AI (Claude) viết mỗi ngày theo khung cố định của NSI từ chính số liệu trên trang${LD.viet_luc ? ', lúc ' + esc(LD.viet_luc.slice(11, 16) + ' ' + LD.viet_luc.slice(0, 10).split('-').reverse().join('/')) : ''}.` : ''}</div>`;
    const a = document.getElementById('tcpt'); if (a) a.onclick = e => { e.preventDefault(); moPhanTich(null); };
  }).catch(e => {
    root.innerHTML = `<div class="card"><b>Chưa tải được toàn cảnh.</b><div class="muted">Trang này cần mở trên web. Lỗi: ${esc(String(e))}</div></div>`;
  });
}
