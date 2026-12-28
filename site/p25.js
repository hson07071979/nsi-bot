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

/* 24/12/2026 (anh Sơn: "cái này visualize được mà sao toàn plain text"): các bảng chữ đổi thành vạch và thẻ số.
   Số liệu lấy y nguyên từ toan_canh.json và D.regime, không tính thêm gì ngoài phần trăm lệch để vẽ. */
function tcVach(ten, v, bien, phu) {   // vạch lệch hai phía quanh mốc 0
  if (v == null || !isFinite(v)) return '';
  const w = Math.min(50, Math.abs(v) / bien * 50);
  return `<div class="tcv"><span>${ten}</span><b class="${v >= 0 ? 'pos' : 'neg'}">${phu || ptPc(v)}</b><i class="tcv2"><u style="${v >= 0 ? 'left:50%' : `left:${50 - w}%`};width:${w}%;background:var(${v >= 0 ? '--good' : '--critical'})"></u></i></div>`;
}
/* danh sách mã xếp hạng bằng vạch: mỗi dòng mã | vạch | số */
function tcHang(ds, gt, chu, phu) {
  const mx = Math.max(...ds.map(x => Math.abs(gt(x)))) || 1;
  return `<div class="tch">${ds.map(x => { const v = gt(x); return `<div><span class="sym">${esc(x.ma)}</span><i><u style="width:${Math.max(2, Math.abs(v) / mx * 100)}%;background:var(${v >= 0 ? '--good' : '--critical'})"></u></i><b class="${v >= 0 ? 'pos' : 'neg'}">${chu(x)}</b>${phu ? `<small>${phu(x)}</small>` : ''}</div>`; }).join('')}</div>`;
}

function tcDen() {
  const R = (typeof D !== 'undefined' && D.regime) || [];
  if (!R.length) return '';
  const L = R[R.length - 1];
  _tcSo.den = R;
  const khung = [60, 120, 250].filter((k, i) => i === 0 || R.length >= k * 0.8);
  return `<div class="ptgrid" style="grid-template-columns:300px minmax(0,1fr)">
    <div><div class="ptrec" style="background:var(${LIGHTVAR[L.light]})">
        <div class="t">Đèn thị trường NSI · ${L.date.split('-').reverse().join('/')}</div><div class="v">${(LIGHTNAME[L.light] || '').toUpperCase()}</div>
        <div style="font-size:12.5px;line-height:1.5">${TC_DEN_Y[L.light] || ''}</div></div>
      <div style="margin-top:10px">
        ${tcVach('VN-Index so với trung bình 50 phiên', L.vma50 ? L.vni / L.vma50 - 1 : null, 0.12)}
        ${tcVach('Mặt bằng cổ phiếu so với trung bình 200 phiên', L.g1ma ? L.g1 / L.g1ma - 1 : null, 0.2)}
        <div class="tcv"><span>Số mã nằm trên trung bình 50 phiên</span><b>${ptF1(L.br50 * 100, 0)}%</b><i class="tcv1"><u style="left:0;width:${Math.round(L.br50 * 100)}%;background:var(--accent)"></u></i></div>
        <div class="tcv"><span>Phiên bán tháo (${ptGl('phân phối')}) trong 25 phiên</span><b class="${L.dd >= 5 ? 'neg' : L.dd >= 3 ? '' : 'pos'}">${L.dd}</b><i class="tco">${Array.from({ length: 25 }, (_, i) => `<u${i < L.dd ? ' class="on"' : ''}></u>`).join('')}</i></div></div></div>
    <div><div class="tchd"><div class="pth" style="margin:0">VN-Index và đèn NSI từng phiên</div>
        <div class="tcseg" data-ch="den">${khung.map(k => `<button type="button" data-n="${k}"${k === 120 ? ' class="on"' : ''}>${k} phiên</button>`).join('')}</div></div>
      <div class="tcch" id="tcChDen" style="--h:240px"></div>
      <div class="ptnote">Rê chuột (hoặc chạm) để xem từng phiên. Đường xanh: VN-Index · đường đứt: trung bình 50 phiên · dải màu dưới: đèn NSI phiên đó, tính sau mỗi phiên từ ba cổng — xu hướng chỉ số, xu hướng mặt bằng cổ phiếu, số phiên bán tháo.</div></div></div>`;
}

function tcDinhGia(G) {
  if (!G || !G.pe) return '';
  const c = G.chuoi_pe || [];
  _tcSo.pe = G;
  const ch = G.chenh_ep_ls;
  const the = (lab, val, sub, cls) => `<div class="tckpi"><div class="l">${lab}</div><div class="v ${cls || ''}">${val}</div>${sub ? `<div class="s">${sub}</div>` : ''}</div>`;
  const tvNay = G.pe_trung_vi_nay, tvLs = G.pe_trung_vi_ls;
  return `<div class="ptgrid" style="grid-template-columns:minmax(0,340px) minmax(0,1fr)">
    <div><div class="tckpis">
      ${the(ptGl('P/E') + ' cả rổ', ptF1(G.pe, 1) + ' lần', tvNay != null && tvLs != null ? `trung vị ${ptF1(tvNay, 1)} · lịch sử ${ptF1(tvLs, 1)}` : '')}
      ${the(ptGl('P/B') + ' cả rổ', ptF1(G.pb, 2) + ' lần')}
      ${the(ptGl('ROE') + ' cả rổ', ptF1(G.roe * 100, 1) + '%', '4 quý gần nhất')}
      ${the(ptGl('E/P') + ' cả rổ', ptF1(G.ep * 100, 1) + '%', '= 1 ÷ P/E')}
      ${the('Lãi tiết kiệm 12 tháng', G.ls_tiet_kiem != null ? ptF1(G.ls_tiet_kiem, 1) + (G.ls_tu_nhan ? '–' + ptF1(G.ls_tu_nhan, 1) : '') + '%' : '—', G.ls_tu_nhan ? `quốc doanh ${ptF1(G.ls_tiet_kiem, 1)}% · tư nhân ${ptF1(G.ls_tu_nhan, 1)}%` : '')}
      ${the('Phần bù so với tiết kiệm', ch == null ? '—' : (ch >= 0 ? '+' : '−') + ptF1(Math.abs(ch) * 100, 1) + ' điểm', ch == null ? '' : ch < 0.02 ? 'mỏng — kém hấp dẫn' : 'cao hơn lãi tiết kiệm, nhưng giá có thể giảm', ch == null ? '' : ch < 0.02 ? 'neg' : 'pos')}
      </div>
      <div class="ptnote">Mua cả rổ ở giá hôm nay giống như nhận "lãi" bằng lợi nhuận doanh nghiệp ${ptF1(G.ep * 100, 1)}%/năm, đổi lại chịu biến động giá. Phần bù càng mỏng, cổ phiếu càng kém hấp dẫn so với gửi tiết kiệm.</div></div>
    <div><div class="tchd"><div class="pth" style="margin:0">P/E trung vị các mã trong rổ, cuối mỗi tháng</div>
        ${c.length > 30 ? `<div class="tcseg" data-ch="pe"><button type="button" data-n="24">2 năm</button><button type="button" data-n="0" class="on">Tất cả</button></div>` : ''}</div>
      ${c.length > 3 ? '<div class="tcch" id="tcChPe" style="--h:240px"></div>' : '<div class="muted">Chưa đủ lịch sử.</div>'}
      <div class="ptnote">Vùng xanh nhạt: P/E dưới mức thấp 10% của lịch sử (rẻ hiếm thấy). ${esc(G.ghi || '')}</div></div></div>`;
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
  st.textContent = `.tcch{position:relative;height:var(--h,220px);margin-top:6px;touch-action:pan-y}
.tcch svg{display:block;width:100%;height:100%;overflow:visible;cursor:crosshair}
.tctip{position:absolute;top:4px;display:none;pointer-events:none;z-index:4;background:var(--surface-1);border:1px solid var(--line);border-radius:10px;padding:7px 10px;font-size:12.5px;line-height:1.5;white-space:nowrap;box-shadow:0 10px 26px rgba(15,30,60,.14)}
.tctip i{display:inline-block;width:9px;height:9px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.tchd{display:flex;justify-content:space-between;align-items:center;gap:8px 12px;flex-wrap:wrap}
.tcseg{display:inline-flex;background:var(--surface-2);border-radius:9px;padding:3px;gap:2px}
.tcseg button{all:unset;cursor:pointer;padding:4px 11px;border-radius:7px;font-size:12.5px;color:var(--text-secondary);transition:background .15s,color .15s}
.tcseg button:hover{color:var(--text-primary)}.tcseg button.on{background:var(--surface-1);color:var(--text-primary);font-weight:650;box-shadow:0 1px 3px rgba(0,0,0,.12)}
.tcseg button:focus-visible{outline:2px solid var(--accent)}
.tctong{font-size:14px;margin-top:2px}.tctong b{font-size:19px}
.tckpis{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.tckpi{background:var(--surface-1);border:1px solid var(--line);border-radius:12px;padding:11px 13px;transition:box-shadow .2s,transform .2s}
.tckpi:hover{box-shadow:0 10px 24px rgba(15,30,60,.10);transform:translateY(-2px)}
.tckpi .l{font-size:11px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;color:var(--text-muted)}
.tckpi .v{font-size:22px;font-weight:750;letter-spacing:-.01em;margin-top:2px;font-variant-numeric:tabular-nums}
.tckpi .s{font-size:11.5px;color:var(--text-muted);margin-top:1px}
@media (max-width:900px){.ptgrid[style]{grid-template-columns:minmax(0,1fr)!important}}
@media (prefers-reduced-motion:reduce){.tckpi,.tcseg button{transition:none}.tckpi:hover{transform:none}}
abbr.ptg{text-decoration:underline dotted;text-underline-offset:3px;cursor:help;position:relative;outline:none}
abbr.ptg:hover::after,abbr.ptg:focus::after{content:attr(data-g);position:absolute;z-index:20;left:50%;bottom:calc(100% + 6px);transform:translateX(-50%);width:min(260px,70vw);background:var(--text-primary);color:var(--bg);font-size:12px;line-height:1.45;padding:8px 10px;border-radius:8px;white-space:normal}
.tckpi abbr.ptg:hover::after,.tckpi abbr.ptg:focus::after{left:0;transform:none}
.tckpi abbr.ptg::after,abbr.ptg::after{text-transform:none;letter-spacing:normal;font-weight:400}
.tcnd{margin:0 0 14px;font-size:14.5px;line-height:1.6;max-width:none}.tcnd>div{max-width:120ch}.tcnd summary{cursor:pointer;list-style:none}.tcnd summary::-webkit-details-marker{display:none}.tcnd summary em{font-style:normal;color:var(--accent);font-weight:600;font-size:13.5px;margin-left:8px;white-space:nowrap}.tcnd[open] summary em{display:none}
.tcv{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:5px 10px;align-items:baseline;padding:7px 0;font-size:13px;color:var(--text-secondary)}.tcv>b{font-size:15px;font-variant-numeric:tabular-nums}.tcv>i{grid-column:1/-1}
.tcv1,.tcv2,.tctl{display:block;position:relative;height:8px;border-radius:4px;background:var(--surface-2);overflow:hidden}.tcv1 u,.tcv2 u{position:absolute;top:0;bottom:0}.tcv2::after{content:'';position:absolute;left:50%;top:0;bottom:0;width:1px;background:var(--text-muted)}
.tco{display:grid;grid-template-columns:repeat(25,1fr);gap:2px}.tco u{height:10px;border-radius:2px;background:var(--surface-2)}.tco .on{background:var(--critical)}
.tch>div{display:grid;grid-template-columns:44px minmax(0,1fr) auto;gap:10px;align-items:center;padding:5px 0;font-size:13.5px}.tch i{display:block;height:12px}.tch u{display:block;height:100%;border-radius:3px}.tch b{font-variant-numeric:tabular-nums;min-width:46px;text-align:right}.tch small{grid-column:2/-1;margin-top:-6px;color:var(--text-muted);font-size:12.5px;font-variant-numeric:tabular-nums}
.tcms{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px;margin-top:6px}.tcm{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 8px;align-content:space-between;background:var(--surface-1);border:1px solid var(--line);border-radius:12px;padding:12px 14px}.tcm>span{grid-column:1/-1;font-size:13px;line-height:1.35;color:var(--text-secondary)}
.tcm>b{font-size:21px;font-variant-numeric:tabular-nums;white-space:nowrap}.tcm>b small{font-size:12px;font-weight:500;color:var(--text-muted);display:block;margin-top:-3px;white-space:normal}.tcm em{font-style:normal;font-size:12.5px;font-weight:650;align-self:center;white-space:nowrap;color:var(--text-muted)}.tcm em.tang,.tcm em.giam{color:var(--accent)}.tcm .ng{grid-column:1/-1;font-size:12.5px;color:var(--text-muted);line-height:1.4}
.tcngd{display:grid;grid-template-columns:minmax(150px,190px) minmax(0,1fr) 48px 76px 216px;gap:14px;align-items:center;padding:7px 0;border-bottom:1px solid color-mix(in srgb,var(--line) 60%,transparent);font-size:13.5px}.tcngd .tcv2{height:14px}.tcngd b{text-align:right;font-variant-numeric:tabular-nums}.tcngd small{color:var(--text-muted);font-size:12px}.tctl{display:flex;height:6px}.tctl u{min-width:0}.tcngd .m{font-size:12.5px;white-space:nowrap}
.tchh{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}.tchhd{background:var(--surface-1);border:1px solid var(--line);border-radius:12px;padding:13px 15px;display:flex;flex-direction:column}.tchhd .t{font-size:13.5px;color:var(--text-secondary)}.tchhd>b{font-size:20px;font-variant-numeric:tabular-nums}.tchhd>b small{font-size:12px;font-weight:500;color:var(--text-muted)}
.tchhd .m{margin-top:4px}.tchhd .nh{margin:0;padding:3px 0;font-size:13px;font-weight:600;line-height:1.5}.tchhd .nh small{display:block;font-weight:400;color:var(--text-muted);font-size:12.5px}
@media(max-width:700px){.tcms{grid-template-columns:1fr 1fr}.tcm{padding:11px 12px}.tcm>b{white-space:normal;font-size:19px}.tcngd{grid-template-columns:minmax(0,1fr) auto;gap:5px 10px}.tcngd .tcv2{grid-row:2;grid-column:1/-1}.tcngd .tctl{display:none}.tcngd .m{grid-column:1/-1;white-space:normal}.tchh{grid-template-columns:1fr 1fr;gap:9px}.tchhd{padding:11px 12px}.tchhd>b{font-size:18px}.tchhd>b small{display:block;margin-top:-3px}.tcngd .m{display:none}.tcngd{padding:5px 0}.tch>div{padding:3px 0}}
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
  const so = x => ptF1(x.gt, x.dv === 'đồng' ? 0 : (Math.abs(x.gt) >= 100 ? 1 : 2));
  const cu = x => x.cu ? ` <span class="pill VANG" title="Chưa có số mới hơn, đang giữ số ngày ${esc(x.ngay || '')}">số cũ</span>` : '';
  const o = (x, phu) => { const v = TC_XU[x.xu]; return `<div class="tcm" title="${escA(x.ly_do || '')}"><span>${esc(x.k === 'ls_cho_vay_vn' ? 'Lãi cho vay, theo một tin báo' : x.ten.replace(/ VN$/, ''))}${cu(x)}</span>
      <b>${so(x)}<small>${esc(x.dv || '')}</small></b><em class="${x.xu}">${v && x.k !== 'ls_cho_vay_vn' ? v[0] : ''}</em><small class="ng">${phu}</small></div>`; };
  const doi = x => x.thay_doi == null ? '' : (x.do === 'diem' ? (x.thay_doi >= 0 ? '+' : '−') + ptF1(Math.abs(x.thay_doi), 2) + ' điểm' : ptPc(x.thay_doi / 100)) + ' sau 20 phiên';
  return `${M.vn.length ? `<div class="pth">Việt Nam</div><div class="tcms">${M.vn.map(x => o(x, `${esc(x.ky || '')} · ${esc((x.nguon || '').replace(/\s*\(tin RSS\)/, '').replace(/\s*—.*$/, ''))}`)).join('')}</div>` : ''}
    ${M.quoc_te.length ? `<div class="pth" style="margin-top:16px">Quốc tế</div><div class="tcms">${M.quoc_te.map(x => o(x, doi(x))).join('')}</div>` : ''}
    <div class="ptnote">Số quốc tế từ FRED, Yahoo Finance, cập nhật ${esc((M.ngay_qt || '').split('-').reverse().join('/'))}. CPI, GDP theo kỳ công bố; lãi cho vay, tín dụng, đầu tư công giữ tới khi có số mới.</div>`;
}

function tcKhoiNgoai(K) {
  if (!K) return '<div class="muted">Chưa có số liệu khối ngoại.</div>';
  _tcSo.kn = K;
  const top = (L, tieu) => `<div><div class="pth">${tieu} · tỷ đồng, 20 phiên</div>${tcHang(L, x => x.ty, x => ptF0(x.ty))}</div>`;
  return `<div class="ptgrid" style="grid-template-columns:minmax(0,1fr) 380px">
    <div><div class="tchd"><div><div class="pth" style="margin:0">Khối ngoại mua/bán ròng mỗi phiên (tỷ đồng)</div>
          <div class="tctong">Tổng <span id="tcKnN">20</span> phiên: <b id="tcKnT">—</b></div></div>
        <div class="tcseg" data-ch="kn"><button type="button" data-n="20" class="on">20 phiên</button><button type="button" data-n="60">60 phiên</button></div></div>
      <div class="tcch" id="tcChKn" style="--h:220px"></div>
      <div class="ptnote">Rê chuột (hoặc chạm) vào cột để xem từng phiên và số lũy kế. ${esc(K.ghi || '')}</div></div>
    <div class="ptgrid2" style="gap:10px">${top(K.mua_rong, 'Mua ròng nhiều nhất')}${top(K.ban_rong, 'Bán ròng nhiều nhất')}</div></div>`;
}

function tcBucTranh(B) {
  if (!B) return '';
  const d = B.dem || {}, tong = B.so_bao_cao || 1;
  const thanh = ['TICH_CUC', 'QUAN_SAT', 'TIEU_CUC', 'XEM_LAI', 'KHONG_DG'].filter(k => d[k]).map(k =>
    `<div title="${PT_NHAN[k][0]}: ${d[k]} mã" style="flex:${d[k]};background:${PT_NHAN[k][1]};color:var(--tren-mau);font-size:12px;font-weight:700;padding:6px 7px;white-space:nowrap;overflow:hidden">${d[k] / tong < 0.06 ? '' : PT_NHAN[k][0]} ${d[k]}</div>`).join('');
  const mx = Math.max(...B.theo_nganh.map(x => Math.abs(x.tiem_nang_tv || 0)), 0.01);
  const ng = `<div class="tcng">${B.theo_nganh.map(x => { const v = x.tiem_nang_tv || 0, w = Math.abs(v) / mx * 50, con = Math.max(0, x.so_ma - x.tich_cuc - x.tieu_cuc);
    return `<div class="tcngd"><span class="t">${esc(x.nganh)} <small>${x.so_ma} mã</small></span>
      <i class="tcv2"><u style="${v >= 0 ? 'left:50%' : `left:${50 - w}%`};width:${Math.max(1, w)}%;background:var(${v >= 0 ? '--good' : '--critical'})"></u></i>
      <b class="${v >= 0 ? 'pos' : 'neg'}">${ptPc(v, 0)}</b>
      <i class="tctl" title="${x.tich_cuc} tích cực · ${con} quan sát hoặc không định giá · ${x.tieu_cuc} tiêu cực"><u style="flex:${x.tich_cuc};background:var(--good)"></u><u style="flex:${con};background:var(--line)"></u><u style="flex:${x.tieu_cuc};background:var(--critical)"></u></i>
      <span class="m">${x.ma.slice(0, 3).map(m => `<span class="sym">${esc(m.ma)}</span> <small>${ptPc(m.tn, 0)}</small>`).join(' ')}</span></div>`; }).join('')}</div>`;
  const top = (L, tieu) => `<div><div class="pth">${tieu}</div>${tcHang(L, x => x.tn, x => ptPc(x.tn, 0), x => `${ptNg(x.gia)} → ${ptNg(x.co_so)}`)}</div>`;
  return `<div style="display:flex;border-radius:8px;overflow:hidden;margin-bottom:10px">${thanh}</div>
    <div class="ptnote" style="margin-bottom:12px">${tong} báo cáo · tiềm năng trung vị ${ptPc(B.tiem_nang_tv, 0)} so với giá trị cơ sở 12 tháng. Đánh giá được cập nhật hằng ngày theo giá đóng cửa.</div>
    <div class="ptgrid" style="grid-template-columns:minmax(0,1fr) 380px"><div><div class="pth">Tiềm năng trung vị theo ngành</div>${ng}<div class="ptnote">Vạch dài: giá trị hợp lý cao (xanh) hay thấp (đỏ) hơn giá bao nhiêu. Vạch nhỏ: tỷ lệ mã tích cực, quan sát, tiêu cực.<span class="chimt"> Bên phải: mã tiềm năng cao nhất ngành.</span></div></div>
      <div style="display:grid;gap:12px">${top(B.tich_cuc_nhat, 'Tiềm năng cao nhất · mã từ 50 tỷ/phiên')}${top(B.tieu_cuc_nhat, 'Giá đang vượt giá trị nhiều nhất')}</div></div>
    <div class="card" id="tcAll" style="margin-top:14px"></div>`;
}

function tcHangHoa(M) {
  if (!M || !M.hang_hoa.length) return '';
  const nhom = (x, c, t) => { const L = x.ma.filter(m => m.chieu === c); return L.length ? `<p class="nh"><small>${t}</small>${L.map(m => `<span class="sym">${esc(m.ma)}</span>`).join(' ')}</p>` : ''; };
  return `<div class="tchh">${M.hang_hoa.map(x => `<div class="tchhd"><span class="t" title="${escA(x.mo_ta || '')}">${esc(x.ten)}</span>
      <b>${ptF1(x.gt, Math.abs(x.gt) >= 100 ? 1 : 2)} <small>${esc(x.k === 'sua_bot' && x.gt > 20 ? 'US cent/lb' : x.dv || '')}</small></b>
      ${x.thay_doi == null ? '' : tcVach(/tháng/i.test(x.ten) ? 'so với tháng trước' : '20 phiên', x.thay_doi / 100, 0.2)}
      <div class="m">${nhom(x, '+', 'Lợi khi giá tăng')}${nhom(x, '−', 'Thiệt khi giá tăng')}${nhom(x, '±', 'Tuỳ lúc')}</div></div>`).join('')}</div>`;
}

/* ==========================================================================
   BIỂU ĐỒ TƯƠNG TÁC TOÀN CẢNH (20/12/2026, anh Sơn: "chart toàn cảnh thô quá")
   Vẽ SVG đúng bề ngang khung (chữ không méo), vẽ lại khi đổi cỡ; rê chuột / chạm hiện đường dóng +
   khung số; nút đổi khung thời gian. Chỉ đọc số đã có (D.regime, toan_canh.json) — không tính lại gì.
   ========================================================================== */
const _tcSo = {};
const tcNg = d => d.split('-').reverse().join('/');
function tcVe(box, o) {
  if (!box) return;
  box._o = o;
  if (!box._ve) {
    box.innerHTML = '<svg></svg><div class="tctip"></div>';
    box._ve = () => tcVe1(box);
    if ('ResizeObserver' in window) { box._ro = new ResizeObserver(() => box._ve()); box._ro.observe(box); }
  }
  box._ve();
}
function tcVe1(box) {
  const o = box._o, svg = box.querySelector('svg'), tip = box.querySelector('.tctip');
  const W = Math.max(280, box.clientWidth || 600), H = parseInt(getComputedStyle(box).getPropertyValue('--h')) || 220;
  const n = o.nhan.length, Lp = 50, Rp = o.nhanCuoi ? 52 : 10, T = 12, B = o.dai ? 40 : 26;
  const tat = []; o.chuoi.forEach(c => c.gt.forEach(v => v != null && tat.push(v))); (o.vach || []).forEach(v => tat.push(v[1]));
  let lo = Math.min(...tat), hi = Math.max(...tat);
  if (o.cot) { lo = Math.min(0, lo); hi = Math.max(0, hi); }
  const pad = (hi - lo) * 0.08 || 1; lo -= o.cot && lo === 0 ? 0 : pad; hi += pad;
  const iw = W - Lp - Rp, ih = H - T - B;
  const x = i => Lp + (o.cot ? (i + 0.5) * iw / n : (n < 2 ? iw / 2 : i * iw / (n - 1)));
  const y = v => T + ih * (hi - v) / (hi - lo || 1);
  const f = o.fY || (v => ptF0(v));
  let s = `<defs><linearGradient id="${box.id}G" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--accent)" stop-opacity=".22"/><stop offset="1" stop-color="var(--accent)" stop-opacity="0"/></linearGradient></defs>`;
  if (o.vung) s += `<rect x="${Lp}" width="${iw}" y="${y(o.vung)}" height="${Math.max(0, T + ih - y(o.vung))}" fill="var(--good)" opacity=".08"/>`;
  for (let k = 0; k <= 4; k++) { const v = lo + (hi - lo) * k / 4; s += `<line x1="${Lp}" x2="${W - Rp}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)" stroke-opacity=".7"/><text x="${Lp - 7}" y="${y(v) + 4}" font-size="11" text-anchor="end" fill="var(--text-muted)">${f(v)}</text>`; }
  (o.vach || []).forEach(([t, v]) => { s += `<line x1="${Lp}" x2="${W - Rp}" y1="${y(v)}" y2="${y(v)}" stroke="var(--text-muted)" stroke-dasharray="4 4"/><text x="${W - Rp - 4}" y="${y(v) - 5}" font-size="11" text-anchor="end" fill="var(--text-muted)" stroke="var(--bg)" stroke-width="4" paint-order="stroke">${esc(t)} ${f(v)}</text>`; });
  if (o.cot) {
    s += `<line x1="${Lp}" x2="${W - Rp}" y1="${y(0)}" y2="${y(0)}" stroke="var(--text-muted)"/>`;
    const bw = Math.max(1.5, iw / n * 0.72), g = o.chuoi[0].gt;
    g.forEach((v, i) => { if (v == null) return; s += `<rect class="tcb" data-i="${i}" x="${x(i) - bw / 2}" y="${Math.min(y(0), y(v))}" width="${bw}" height="${Math.max(1, Math.abs(y(0) - y(v)))}" rx="${Math.min(2, bw / 3)}" fill="var(${v >= 0 ? '--good' : '--critical'})"/>`; });
  } else {
    o.chuoi.forEach((c, k) => {
      let d = '', mo = false; c.gt.forEach((v, i) => { if (v == null) { mo = false; return; } d += (mo ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(v).toFixed(1); mo = true; });
      if (k === 0 && o.vungDuoi !== false) s += `<path d="${d} L${x(n - 1)} ${T + ih} L${x(0)} ${T + ih}Z" fill="url(#${box.id}G)"/>`;
      s += `<path d="${d}" fill="none" stroke="${c.mau || 'var(--accent)'}" stroke-width="${c.day || 2.2}" ${c.dut ? 'stroke-dasharray="5 4"' : ''} stroke-linejoin="round" stroke-linecap="round"/>`;
    });
    const g = o.chuoi[0].gt, i = n - 1;
    if (g[i] != null) s += `<circle cx="${x(i)}" cy="${y(g[i])}" r="4.5" fill="var(--accent)" stroke="var(--surface-1)" stroke-width="2"/>` +
      (o.nhanCuoi ? `<text x="${x(i) + 8}" y="${y(g[i]) + 4}" font-size="11.5" font-weight="700" fill="var(--accent)">${f(g[i])}</text>` : '');
  }
  if (o.dai) { const bw = iw / n; o.dai.forEach((m, i) => { s += `<rect x="${Lp + i * iw / n - (o.cot ? 0 : bw / 2)}" y="${T + ih + 8}" width="${bw + 0.4}" height="8" fill="${m}"/>`; }); }
  const moc = n <= 1 ? [0] : W < 520 ? [0, Math.round((n - 1) / 2), n - 1] : [0, Math.round((n - 1) / 3), Math.round(2 * (n - 1) / 3), n - 1];
  moc.forEach((i, k) => { s += `<text x="${x(i)}" y="${H - 5}" font-size="11" text-anchor="${k === 0 ? 'start' : k === moc.length - 1 ? 'end' : 'middle'}" fill="var(--text-muted)">${esc(o.nhanX(o.nhan[i]))}</text>`; });
  s += `<line class="tcx" y1="${T}" y2="${T + ih}" stroke="var(--text-primary)" stroke-opacity=".45" stroke-dasharray="3 3" style="display:none"/>`;
  if (!o.cot) o.chuoi.forEach((c, k) => { s += `<circle class="tcd" data-k="${k}" r="4.5" fill="${c.mau || 'var(--accent)'}" stroke="var(--surface-1)" stroke-width="2" style="display:none"/>`; });
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('width', W); svg.setAttribute('height', H);
  svg.innerHTML = s;
  const tcx = svg.querySelector('.tcx');
  const chi = px => { let i = o.cot ? Math.floor((px - Lp) / (iw / n)) : Math.round((px - Lp) / (iw / Math.max(1, n - 1))); return Math.max(0, Math.min(n - 1, i)); };
  const hien = ev => {
    const r = svg.getBoundingClientRect(), i = chi((ev.clientX - r.left) * W / r.width);
    tcx.setAttribute('x1', x(i)); tcx.setAttribute('x2', x(i)); tcx.style.display = '';
    svg.querySelectorAll('.tcd').forEach(c => { const v = o.chuoi[+c.dataset.k].gt[i]; if (v == null) { c.style.display = 'none'; return; } c.setAttribute('cx', x(i)); c.setAttribute('cy', y(v)); c.style.display = ''; });
    svg.querySelectorAll('.tcb').forEach(b => b.setAttribute('opacity', +b.dataset.i === i ? 1 : 0.4));
    tip.innerHTML = o.tip(i); tip.style.display = 'block';
    const tw = tip.offsetWidth, px = x(i) * r.width / W;
    tip.style.left = Math.max(0, Math.min(r.width - tw, px + (px > r.width / 2 ? -tw - 12 : 12))) + 'px';
  };
  const an = () => { tcx.style.display = 'none'; tip.style.display = 'none'; svg.querySelectorAll('.tcd').forEach(c => c.style.display = 'none'); svg.querySelectorAll('.tcb').forEach(b => b.removeAttribute('opacity')); };
  svg.onpointermove = hien; svg.onpointerdown = hien; svg.onpointerleave = an;
}
function tcDenVe(root, n) {
  const R = (_tcSo.den || []).slice(-n); if (!R.length) return;
  tcVe(root.querySelector('#tcChDen'), {
    nhan: R.map(r => r.date), nhanX: tcNg,
    chuoi: [{ gt: R.map(r => r.vni) }, { gt: R.map(r => r.vma50), mau: 'var(--text-muted)', dut: 1, day: 1.5 }],
    dai: R.map(r => `var(${LIGHTVAR[r.light] || '--line'})`), nhanCuoi: 1, fY: v => ptF0(v),
    tip: i => { const r = R[i]; return `<b>${tcNg(r.date)}</b><div>VN-Index <b>${ptF1(r.vni, 2)}</b></div>${r.vma50 != null ? `<div class="muted">TB 50 phiên ${ptF1(r.vma50, 0)}</div>` : ''}<div><i style="background:var(${LIGHTVAR[r.light] || '--line'})"></i>Đèn ${LIGHTNAME[r.light] || '—'}</div>`; } });
}
function tcPeVe(root, n) {
  const G = _tcSo.pe; if (!G) return; const c = n ? G.chuoi_pe.slice(-n) : G.chuoi_pe; if (c.length < 4) return;
  const tv = G.pe_trung_vi_ls, p10 = G.pe_p10_ls;
  tcVe(root.querySelector('#tcChPe'), {
    nhan: c.map(x => x[0]), nhanX: t => t.slice(5) + '/' + t.slice(2, 4), chuoi: [{ gt: c.map(x => x[1]) }],
    vach: [['trung vị', tv], ['thấp 10%', p10]].filter(v => v[1] != null), vung: p10, nhanCuoi: 1, fY: v => ptF1(v, 1),
    tip: i => { const v = c[i][1]; return `<b>Tháng ${c[i][0].slice(5)}/${c[i][0].slice(0, 4)}</b><div>P/E trung vị <b>${ptF1(v, 1)}</b> lần</div>${tv ? `<div class="${v <= tv ? 'pos' : 'neg'}">${v <= tv ? 'rẻ hơn' : 'đắt hơn'} trung vị lịch sử ${ptF1(Math.abs(v / tv - 1) * 100, 0)}%</div>` : ''}`; } });
}
function tcKnVe(root, n) {
  const K = _tcSo.kn; if (!K) return; const c = K.chuoi.slice(-n);
  const tong = c.reduce((a, x) => a + x[1], 0), t = root.querySelector('#tcKnT');
  root.querySelector('#tcKnN').textContent = c.length;
  t.textContent = (tong >= 0 ? 'mua ròng ' : 'bán ròng ') + ptF0(Math.abs(tong)) + ' tỷ'; t.className = tong >= 0 ? 'pos' : 'neg';
  const lk = []; c.reduce((a, x, i) => (lk[i] = a + x[1]), 0);
  tcVe(root.querySelector('#tcChKn'), {
    cot: 1, nhan: c.map(x => x[0]), nhanX: tcNg, chuoi: [{ gt: c.map(x => x[1]) }],
    tip: i => `<b>${tcNg(c[i][0])}</b><div class="${c[i][1] >= 0 ? 'pos' : 'neg'}"><b>${c[i][1] >= 0 ? 'Mua' : 'Bán'} ròng ${ptF0(Math.abs(c[i][1]))} tỷ</b></div><div class="muted">Lũy kế ${c.length} phiên tới ngày này: ${lk[i] >= 0 ? '+' : '−'}${ptF0(Math.abs(lk[i]))} tỷ</div>` });
}
function tcGan(root) {
  if (_tcSo.den) tcDenVe(root, 120);
  if (_tcSo.pe) tcPeVe(root, 0);
  if (_tcSo.kn) tcKnVe(root, 20);
  root.querySelectorAll('.tcseg').forEach(sg => sg.onclick = e => {
    const b = e.target.closest('button'); if (!b) return;
    sg.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b));
    const n = +b.dataset.n; ({ den: tcDenVe, pe: tcPeVe, kn: tcKnVe })[sg.dataset.ch](root, n);
  });
}

function pageToanCanh(root) {
  ptCss(); tcCss();
  root.innerHTML = '<div class="tcsk" aria-label="Đang tải toàn cảnh"><div style="width:40%;height:28px"></div><div style="height:150px"></div><div style="width:70%"></div><div style="height:240px"></div></div>';
  Promise.all([ptLay('phan_tich/toan_canh.json'), ptLay('phan_tich/index.json')]).then(([T, I]) => {
    _ptIdx = I;
    const R = (typeof D !== 'undefined' && D.regime) || [], L = R[R.length - 1];
    const den = L ? `Đèn thị trường NSI đang ${(LIGHTNAME[L.light] || '').toUpperCase()}: ${TC_DEN_Y[L.light] || ''}` : null;
    const doc = [den].concat(T.doc_nhanh || []).filter(Boolean);
    // 13/12/2026: nhận định viết mỗi ngày theo khung cố định (toan_canh_ld.py) — chỉ có khi đúng ngày số liệu
    const LD = T.luan_diem || null, LM = { ...((LD && LD.muc) || {}) };
    // số quốc tế và hàng hoá nạp lại buổi sáng, sau khi nhận định đã viết tối hôm trước: hai mục đó sẽ nói lệch số đang hiện nên bỏ
    if (LD && T.vi_mo && T.vi_mo.ngay_qt > LD.ngay_so_lieu) { delete LM.vi_mo; delete LM.nganh; }
    const nd = k => { const m = LM[k]; if (!m) return '';
      const c = String(m.nhan_dinh || ''), i = c.search(/[.!?](\s|$)(?!\d)/), dau = i > 20 ? c.slice(0, i + 1) : c, sau = c.slice(dau.length).trim();
      return `<details class="tcnd"><summary><span><b>Nhận định:</b> ${esc(dau)}</span><em>đọc thêm</em></summary>${sau ? `<div>${esc(sau)}</div>` : ''}
      <div class="muted" style="margin-top:4px"><b>Điều làm thay đổi:</b> ${esc(m.doi_khi)}</div></details>`; };
    const muc = (so, ten, mo, noi, k) => `<div class="ptband" id="tc-${so}"><b>${so} · ${ten}</b><span>${mo}</span></div>${nd(k)}${noi}`;
    const ldTop = LD ? `<div class="card tcld" style="margin-bottom:10px"><div class="pth">Nhận định hôm nay</div>
        <div style="font-size:18px;font-weight:700;line-height:1.35;margin:2px 0 8px">${esc(LD.tieu_de)}</div>
        <ol class="tcdn">${(LD.tom_tat || []).map(x => `<li>${typeof ptDam === 'function' ? ptDam(esc(x)) : esc(x)}</li>`).join('')}</ol></div>` : '';
    const ldEnd = LD ? `<div class="card tcld" style="margin-top:14px"><div class="pth">Kết luận</div>
        <div style="font-size:14px;line-height:1.65">${esc(LD.ket_luan)}</div>
        <div class="muted" style="font-size:13px;margin-top:8px"><b>Nhận định này sai khi:</b></div>
        <ul style="margin:2px 0 0;padding-left:18px;font-size:13px;line-height:1.6">${(LD.sai_khi || []).map(x => `<li>${esc(x)}</li>`).join('')}</ul></div>` : '';
    root.innerHTML = `
      <div class="pthead"><div><span class="sym" role="heading" aria-level="1" style="text-decoration:none;cursor:default">Toàn cảnh thị trường</span>
        <div class="muted" style="font-size:12px">NGUYỄN SƠN INVEST · cập nhật ${esc((T.ngay || '').split('-').reverse().join('/'))} · số liệu sau phiên</div></div>
        <a href="#" id="tcpt">Xem phân tích 150 mã →</a></div>
      ${ldTop}
      ${LD ? `<details class="card gap"><summary>Xem ${doc.length} con số đằng sau nhận định</summary>` : '<div class="card" style="margin-bottom:6px"><div class="pth">Đọc nhanh</div>'}
        <ol class="tcdn">${doc.map(x => `<li>${ptDam(ptGl(x))}</li>`).join('')}</ol>${LD ? '</details>' : '</div>'}
      <nav class="nhay" id="tcNhay" aria-label="Các mục trên trang">${[['Nhiệt độ', 1], ['Định giá', 2], ['Lãi suất', 3], ['Khối ngoại', 4], ['150 báo cáo', 5], ['Hàng hoá', 6]]
        .map(([t, k]) => `<button type="button" data-muc="tc-${k}">${t}</button>`).join('')}</nav>
      ${muc(1, 'Nhiệt độ thị trường', '', tcDen(), 'nhiet_do')}
      ${muc(2, 'Định giá', 'rổ 150 mã thanh khoản lớn nhất', tcDinhGia(T.dinh_gia), 'dinh_gia')}
      ${muc(3, 'Lãi suất và vĩ mô', '', tcViMo(T.vi_mo), 'vi_mo')}
      ${muc(4, 'Dòng tiền khối ngoại', 'toàn sàn HOSE + HNX', tcKhoiNgoai(T.khoi_ngoai), 'khoi_ngoai')}
      ${muc(5, 'Bức tranh 150 báo cáo phân tích', 'bấm vào mã để xem báo cáo', tcBucTranh(T.buc_tranh))}
      ${muc(6, 'Hàng hóa và ngành', 'giá thế giới tác động tới mã nào', tcHangHoa(T.vi_mo), 'nganh')}
      ${ldEnd}
      <div class="ptnote" style="margin-top:16px">Trang tổng hợp số liệu, không phải lời khuyên mua bán. Đèn thị trường và định giá do mô hình của Nguyễn Sơn Invest tính; lãi suất, tỷ giá, hàng hóa ghi rõ nguồn từng dòng. Mọi câu "đọc nhanh" sinh từ số theo luật cố định, không dự báo.${LD ? ` Phần "Nhận định" ${LD.tac_gia === 'nguyen-son' ? 'do Nguyễn Sơn viết từ số liệu trên trang, có AI hỗ trợ tổng hợp' : 'do AI viết tự động theo khung cố định của NSI từ chính số liệu trên trang, máy đối chiếu từng con số lúc viết'}${LD.viet_luc ? ', lúc ' + esc(LD.viet_luc.slice(11, 16) + ' ' + LD.viet_luc.slice(0, 10).split('-').reverse().join('/')) : ''}.` : ''}</div>`;
    tcGan(root);
    const a = document.getElementById('tcpt'); if (a) a.onclick = e => { e.preventDefault(); moPhanTich(null); };
  }).catch(e => {
    root.innerHTML = `<div class="card"><b>Chưa tải được toàn cảnh.</b><div class="muted">Trang này cần mở trên web. Lỗi: ${esc(String(e))}</div></div>`;
  });
}
