/* ============================================================================
   LỚP TRỰC TIẾP — trang tự đọc live.json và tự cập nhật, không cần ai bấm gì.

   live.json do workflow "Quét trong phiên" trong repo public ghi ra, mỗi 20 phút
   trong giờ giao dịch. Trang này đọc lại mỗi 60 giây.

   Khi mở file bằng đường dẫn file:// trên máy (không qua web thật) thì không có
   live.json — trang tự lùi về ảnh chụp tối qua và nói rõ điều đó, không báo lỗi.
   ========================================================================== */
const LIVE = {
  data: null,
  server: null,           // bản máy chủ quét (live.json) — giữ riêng để đối chiếu
  rtOn: false,            // lớp real-time có đang chạy không
  seen: new Set(),          // các mã đã kêu chuông rồi, khỏi kêu lại
  timer: null,
  firstLoad: true,
};

const LVNAME = { MUA: 'ĐỦ ĐIỂM MUA', SAP_DU: 'SẮP ĐỦ', DE_MAT: 'ĐỂ MẮT', THEO_DOI: 'ĐANG ĐỘNG ĐẬY' };

/* ===== BẢNG KIỂM CHI TIẾT =====================================
   CHỈ HIỂN THỊ. Không có phép chấm điểm nào chạy ở đây — mọi trường
   giá trị / ngưỡng / đạt-trượt đều do `lookup.py` tính rồi nhúng sẵn.
   Nếu trang web nói khác bot thì lỗi ở lookup.py, không phải ở đây.

   BK = phần cố định theo mã điều kiện (tên, đơn vị, toán tử, nhóm).
   Tách ra đây để JSON khỏi lặp 700 lần. Đổi mã ở lookup.py thì đổi cả đây. */
const BK = {
  EPS:  ['EPS quý gần nhất',            'đ/cp',     'ref', 'cs'],
  C1:   ['C — LNST quý YoY',            '%',        '>=', 'cs'],
  C2:   ['C — Doanh thu quý YoY',       '%',        '>=', 'cs'],
  C3:   ['C — Lợi nhuận tăng tốc',      'có/không', '>=', 'cs'],
  A1:   ['A — CAGR LNST 3 năm',         '%',        '>=', 'cs'],
  A2:   ['A — ROE',                     '%',        '>=', 'cs'],
  N:    ['N — Cách đỉnh 52 tuần',       '%',        '>=', 'cs'],
  S:    ['S — Volume / TB20',           'lần',      '>=', 'cs'],
  L:    ['L — RS Rating',               'điểm',     '>=', 'cs'],
  I:    ['I — GTGD bình quân 20 phiên', 'tỷ',       '>=', 'cs'],
  Mom:  ['Momentum 3 tháng',            '%',        'thang', 'cs'],
  UNI:  ['Thuộc TOP thanh khoản',       'có/không', '>=', 'cg'],
  MC:   ['Vốn hoá phiên trước',         'tỷ',       '>=', 'cg'],
  GT:   ['GTGD bình quân 20 phiên',     'tỷ',       '>=', 'cg'],
  NEN:  ['Biên độ nền 30 phiên',        '%',        '<=', 'cg'],
  VOLAT:['Biên độ dao động TB20',       '%',        '>=', 'cg'],
  DIEM: ['Điểm CANSLIM tổng',           'điểm',     '>=', 'cg'],
  DK5:  ['LNST YoY (ĐK5)',                 '%',      'band', 'cg'],
  RUIRO:['Cổng rủi ro tài chính',       'đạt/chặn', '>=', 'cg'],
};
const BKCHU = {
  DK5: 'Đã tắt — chỉ tham khảo',
  Mom: 'Thang trượt',
};

// Chỉ mấy chỉ tiêu TĂNG TRƯỞNG mới cần dấu +/−. Nền giá hay biên độ dao động
// là độ lớn, luôn dương — gắn dấu + vào đó chỉ gây rối mắt.
const BKDAU = new Set(['C1', 'C2', 'A1', 'N', 'Mom', 'DK5']);
function _bkVal(a, u, code){
  if (a === undefined || a === null) return '—';
  if (u === 'có/không') return a >= 1 ? 'Có' : 'Không';
  if (u === 'đạt/chặn') return a >= 1 ? 'Không bị chặn' : 'Bị chặn';
  if (u === '%')    return (a > 0 && BKDAU.has(code) ? '+' : '') + _vnN(a) + '%';
  if (u === 'lần')  return _vnN(a) + '×';
  if (u === 'tỷ')   return _vnN(a) + ' tỷ';
  if (u === 'đ/cp') return Math.round(a).toLocaleString('vi-VN') + ' đ/cp';
  return _vnN(a) + (u ? ' ' + u : '');
}
function _vnN(x){ return typeof x === 'number' ? x.toLocaleString('vi-VN', {maximumFractionDigits: 2}) : x; }
function _bkBench(b, u, op){
  if (op === 'band')  return cpV('dk5_hi', 0.25) > cpV('dk5_lo', 0) ?
    `ngoài vùng ${Math.round(cpV('dk5_lo', 0) * 100)}–${Math.round(cpV('dk5_hi', 0.25) * 100)}%` : 'đã tắt từ 25/09/2026 — chỉ để xem';
  if (op === 'thang') return 'thang trượt';
  if (op === 'ref')   return 'chỉ để tham khảo';
  if (b === undefined || b === null) return '—';
  if (u === 'có/không' || u === 'đạt/chặn') return 'bắt buộc';
  const s = op === '<=' ? '≤' : '≥';
  if (u === '%')   return s + ' ' + _vnN(b) + '%';
  if (u === 'lần') return s + ' ' + _vnN(b) + '×';
  if (u === 'tỷ')  return s + ' ' + _vnN(b) + ' tỷ';
  return s + ' ' + _vnN(b) + (u ? ' ' + u : '');
}
function _bkGap(c, u){
  const [, a, b, tt] = c;
  if (tt !== 'no' || a === null || b === null) return '';
  const g = Math.round(Math.abs(a - b) * 100) / 100;
  if (u === '%')    return 'còn thiếu ' + _vnN(g) + ' điểm %';
  if (u === 'lần')  return 'còn thiếu ' + _vnN(g) + '× TB20';
  if (u === 'tỷ')   return 'còn thiếu ' + _vnN(g) + ' tỷ';
  if (u === 'điểm') return 'còn thiếu ' + _vnN(g) + ' điểm';
  return '';
}

/* ----- EPS quý gần nhất, tính từ dữ liệu đã có sẵn trong trang -----
   Nguồn báo cáo tài chính không có trường EPS. Nhưng suy ra được chính xác
   mà không phải đoán tên trường nào:

       số cổ phiếu = vốn hoá ÷ giá
       EPS quý     = LNST quý ÷ số cổ phiếu = LNST quý × giá ÷ vốn hoá

   `np` và `mktcap` cùng đơn vị tỷ đồng nên đơn vị tự triệt tiêu; `price` tính
   bằng nghìn đồng nên nhân 1000 để ra đồng/cp.

   Đây là EPS theo SỐ CỔ PHIẾU HIỆN TẠI — mã vừa phát hành thêm sẽ thấy EPS quý
   cũ thấp hơn con số công bố lúc đó. Đúng bản chất pha loãng, nhưng phải biết
   mà đọc. Mức tăng trưởng EPS chính là dòng "C — LNST quý YoY". */
function _epsQuy(x, F){
  if (!x || !F || !Array.isArray(F.np) || !F.np.length) return null;
  if (x.price == null || !x.mktcap) return null;
  let i = -1;
  for (let k = F.np.length - 1; k >= 0; k--) if (F.np[k] != null) { i = k; break; }
  if (i < 0) return null;
  const eps = F.np[i] * x.price * 1000 / x.mktcap;
  // Chan so vo ly: don vi lech thi thoi khong hien, hon la in mot con so bay
  // len trang khach hang xem.
  if (!isFinite(eps) || Math.abs(eps) > 200000) return null;
  return [Math.round(eps), (F.q && F.q[i]) || ''];
}

function bangKiem(x, F){
  const chk = x && x.chk;
  if (!chk || !chk.length) return '';
  const G   = x.chk_ghi || {};
  const cg  = chk.filter(c => (BK[c[0]] || [])[3] === 'cg');
  const cs  = chk.filter(c => (BK[c[0]] || [])[3] === 'cs');
  const _eps = _epsQuy(x, F);
  if (_eps) cs.unshift(['EPS', _eps[0], null, 'info', null,
    `Quý ${_eps[1]}`]);
  const thieu = cg.filter(c => c[3] === 'no');
  const nas   = chk.filter(c => c[3] === 'na');
  const dat   = cg.filter(c => c[3] === 'ok').length;

  const dong = c => {
    const [code, a, b, tt, diem, ghiRieng] = c;
    const m = BK[code]; if (!m) return '';
    const [ten, u, op] = m;
    const ic = {ok:'✓', no:'✗', na:'⚠', info:'·'}[tt] || '·';
    const pt = (diem === undefined || diem === null) ? ''
             : `<span class="bkpt">${diem} đ</span>`;
    // Ghi chu cong rui ro co san dau < va > ("ICR 1.20 < 1.5") nen phai thoat.
    const note = ghiRieng || G[code] || (tt === 'no' ? BKCHU[code] : '') || '';
    return `<div class="bkrow ${tt}">
      <span class="bkic">${ic}</span>
      <span class="bkname">${ten}${pt}</span>
      <span class="bkval">${_bkVal(a, u, code)}</span>
      <span class="bkbench">${_bkBench(b, u, op)}</span>
      <span class="bkgap">${tt === 'na' ? 'chưa có dữ liệu' : _bkGap(c, u)}</span>
      ${note ? `<span class="bkghi">${esc(note)}</span>` : ''}
    </div>`;
  };

  const tom = thieu.length
    ? `<div class="bktom no"><b>VÌ SAO CHƯA VÀO WATCHLIST</b>
        <div class="bkmuc">Còn thiếu ${thieu.length} điều kiện:</div>
        <ol>${thieu.map(c => {
          const [code, a, b] = c, [ten, u, op] = BK[code];
          const g = _bkGap(c, u);
          // Dieu kien co/khong thi khong co "nguong" de so — noi thang ly do.
          if (u === 'có/không' || u === 'đạt/chặn')
            return `<li>${ten}: <b>${_bkVal(a, u, code)}</b>${
              G[code] ? ` — ${esc(G[code])}` : ""}</li>`;
          return `<li>${ten}: <b>${_bkVal(a, u, code)}</b> / cần ${_bkBench(b, u, op)}` +
                 (g ? ` — ${g}` : '') + `</li>`;
        }).join('')}</ol></div>`
    : `<div class="bktom ok"><b>ĐỦ ĐIỀU KIỆN WATCHLIST ✅</b>
        <div class="bkmuc">Qua toàn bộ cổng sàng lọc — chỉ còn chờ phiên bùng nổ.</div></div>`;

  const nguong = (chk.find(c => c[0] === 'DIEM') || [])[2] || 45;
  return `<details class="bkbox"${thieu.length ? ' open' : ''}>
    <summary>Bảng kiểm chi tiết — ${dat}/${cg.length} cổng đạt${
      nas.length ? ` · ${nas.length} mục thiếu dữ liệu` : ''}</summary>
    ${tom}
    <div class="bkhead">Cổng sàng lọc — quyết định vào watchlist</div>
    ${cg.map(dong).join('')}
    ${cs.length ? `<div class="bkhead">Chấm điểm CANSLIM — tổng ${x.score} điểm, cần ≥ ${nguong}</div>${
      cs.map(dong).join('')}` : ''}
  </details>`;
}

function hhmm(iso) {
  if (!iso) return '';
  const m = String(iso).match(/T(\d{2}:\d{2})/);
  return m ? m[1] : '';
}
function ddmm(d) {
  if (!d) return '';
  const p = String(d).split('-');
  return p.length === 3 ? `${p[2]}/${p[1]}` : d;
}

/* ---------- hai tiếng chuông khác nhau, tạo bằng Web Audio ----------
   Chuông MUA kêu hai tiếng cao, dứt khoát — nghe là biết phải hành động.
   Chuông ĐỂ MẮT chỉ một tiếng trầm, nhẹ — để ngó chừng, không phải lệnh.     */
function keng(loai) {
  try {
    const A = new (window.AudioContext || window.webkitAudioContext)();
    const notes = loai === 'mua'
      ? [{ f: 880, t: 0, v: 0.28, d: 0.5 }, { f: 1180, t: 0.18, v: 0.28, d: 0.5 }]
      : loai === 'ban'
      ? [{ f: 1180, t: 0, v: 0.28, d: 0.45 }, { f: 700, t: 0.2, v: 0.28, d: 0.45 }, { f: 1180, t: 0.4, v: 0.28, d: 0.45 }]
      : [{ f: 560, t: 0, v: 0.15, d: 0.42 }];
    notes.forEach(n => {
      const o = A.createOscillator(), g = A.createGain();
      o.connect(g); g.connect(A.destination);
      o.type = 'sine';
      o.frequency.setValueAtTime(n.f, A.currentTime + n.t);
      g.gain.setValueAtTime(0.0001, A.currentTime + n.t);
      g.gain.exponentialRampToValueAtTime(n.v, A.currentTime + n.t + 0.01);
      g.gain.exponentialRampToValueAtTime(0.0001, A.currentTime + n.t + n.d);
      o.start(A.currentTime + n.t);
      o.stop(A.currentTime + n.t + n.d + 0.05);
    });
  } catch (e) { /* trình duyệt chặn âm thanh khi chưa ai bấm gì — bỏ qua */ }
}

/* ---------- thanh trạng thái trên đỉnh trang ---------- */
/* ============================================================================
   CẢNH BÁO SỐ LIỆU NỀN ĐÃ CŨ

   Vì sao phải có. Trang này trộn HAI loại số:
     · giá/khối lượng/nến  — tự lấy mới mỗi lần mở trang, không bao giờ cũ
     · ngưỡng, điểm CANSLIM, watchlist, backtest — ảnh chụp, do dây chuyền
       19h30 dựng lại mỗi tối

   Nếu dây chuyền 19h30 chết (hết hạn token, GitHub đổi thứ gì đó, mạng lỗi),
   trang VẪN mở bình thường và giá VẪN nhấp nháy real-time — nhìn y như đang
   chạy tốt. Nhưng ngưỡng thì của tuần trước, và bot sẽ báo mua theo giá cũ.
   Đó là kiểu hỏng nguy hiểm nhất: hỏng mà không ai biết là đang hỏng.

   Nên trang phải tự tố cáo chính nó. Đếm số ngày làm việc từ phiên nền tới nay,
   quá 3 phiên là kêu to.
   ========================================================================== */
function phienLamViecTu(iso) {
  if (!iso) return 999;
  const a = new Date(iso + 'T00:00:00'), b = new Date();
  let n = 0;
  for (let t = new Date(a); t < b; t.setDate(t.getDate() + 1)) {
    const d = t.getDay();
    if (d !== 0 && d !== 6 && !(D.nghi || []).includes(t.toLocaleDateString('sv'))) n++;
  }
  return n - 1;                       // chính phiên nền không tính là trễ
}

/* vẽ khung trước, điền lại khi live.json về: lúc trang vẽ lần đầu chưa biết phiên nào đang giao dịch */
function bangSoLieuCu() { return `<div class="bangcu-cho">${noiSoLieuCu()}</div>`; }
function noiSoLieuCu() {
  // 24/12/2026: hàm này từng trả về chuỗi rỗng nên trang kẹt mà không ai thấy. So với phiên bộ quét ĐÃ THẤY giao dịch
  // (live.json) nên ngày lễ không báo nhầm: nền 23/12, đang quét phiên 24/12 là bình thường; đang quét 25/12 là thiếu một phiên.
  const ses = String((LIVE.server || {}).session || ''), nen = String(D.asof || '');
  const ngay = (a, b) => { let n = 0; for (let t = new Date(a + 'T00:00:00Z'); (t.setUTCDate(t.getUTCDate() + 1), t.toISOString().slice(0, 10) <= b);) { const d = t.getUTCDay(); if (d && d !== 6 && !(D.nghi || []).includes(t.toISOString().slice(0, 10))) n++; } return n; };
  const thieu = /^\d{4}-\d\d-\d\d$/.test(ses) && ses > nen ? ngay(nen, ses) >= 2 : phienLamViecTu(nen) > 7;
  if (!thieu) return '';
  return `<div class="note bangcu" role="status" style="margin-bottom:14px"><b>Phần phân tích đang dừng ở phiên ${esc(nen.split('-').reverse().join('/'))}.</b>
    Điểm số, ngưỡng mua và watchlist chưa cập nhật các phiên sau đó; giá và biểu đồ vẫn chạy bình thường. Không dùng ngưỡng trên trang để vào lệnh mới cho tới khi dòng này biến mất.</div>`;
}

function renderLiveBar() {
  const el2 = document.getElementById('liveBar');
  if (!el2) return;
  const L = LIVE.data;

  if (LIVE.stale && !LIVE.rtOn) {
    el2.className = 'livebar off';
    if (GON) {      // khách không cần biết mã cấu hình; cần biết khi nào có tín hiệu mới
      const ke = phienKeTiep([String((LIVE.server || {}).session || ''), String(D.asof || '')].sort().pop());
      el2.innerHTML = `<span class="ldot"></span><b>Chờ phiên ${ddmm(ke)}</b><span class="lmuted">Bộ quét chạy lại từ 9:00, có tín hiệu thì chuông kêu.</span>`;
      return;
    }
    el2.innerHTML = `<span class="ldot"></span><b>CẤU HÌNH CŨ — CHỜ PHIÊN QUÉT MỚI</b>
      <span class="lmuted">bản quét gần nhất (${esc(String((LIVE.server || {}).session || '?'))}) chạy bằng cấu hình
      ${esc(String((LIVE.server || {}).prod_config_hash || '?'))}, trang đang ở ${esc(String((D.cfg_prod || {}).prod_config_hash || '?'))} — không dùng làm tín hiệu</span>`;
    return;
  }

  // BỘ QUÉT CHƯA CHẠY (28/09/2026): trong 13:00–14:45 mà máy chủ im > 20 phút -> báo đỏ.
  // Đồng hồ ảo (Cloudflare) gọi 5'/lần trong 14:00–14:45; im lâu nghĩa là chuông MUA DÒ / luật thoát có thể không tới.
  const _sv = LIVE.server || {};
  const _vn = new Date(Date.now() + 7 * 3600e3), _p = _vn.getUTCHours() * 60 + _vn.getUTCMinutes();
  if (_vn.getUTCDay() >= 1 && _vn.getUTCDay() <= 5 && !ngayNghi(_vn.toISOString().slice(0, 10)) && _p >= 13 * 60 && _p <= 14 * 60 + 45) {
    const _t = _sv.asof ? new Date(_sv.asof + '+07:00') : null;
    const _tuoi = _t ? (Date.now() - _t.getTime()) / 60000 : 1e9;
    if (_tuoi > 20) {
      el2.className = 'livebar heads';
      el2.innerHTML = `<span class="ldot"></span><b>⚠ BỘ QUÉT CHƯA CHẠY</b>
        <span>lần quét gần nhất ${_t ? hhmm(_sv.asof) : 'không có'} — chuông MUA DÒ / luật thoát có thể không tới. Tự xem bảng giá.</span>`;
      return;
    }
  }

  if (!L) {
    el2.className = 'livebar off';
    el2.innerHTML = `<span class="ldot"></span><span>Chưa có dữ liệu real-time</span>
      <span class="lmuted">— trang đang mở từ file trên máy nên không kết nối được bảng giá</span>`;
    return;
  }

  const mua = L.hits.filter(h => h.level === 'MUA');
  const sap = L.hits.filter(h => h.level === 'SAP_DU');

  // LUẬT THOÁT HÔM NAY (29/09/2026) — ưu tiên cao nhất: bán là việc phải làm trước ATC.
  const ban = (LIVE.ban || []).filter(x => !LIVE.stale && !daChotSo(x.sym));
  if (ban.length) {
    el2.className = 'livebar alert';
    el2.innerHTML = `<span class="ldot"></span>
      <b>🔻 ${ban.length} mã phải BÁN lúc ATC</b>
      <span>${ban.map(x => `<b>${esc(x.sym)}</b> ${esc(viecBan(x))}`).join(' · ')}</span>
      <span class="lmuted">giá ${hhmm((LIVE.server || {}).asof)} là giá đóng cửa TẠM TÍNH — sổ chốt theo giá đóng cửa thật</span>
      <button class="mini" onclick="go('danhmuc')">Danh mục</button>`;
    return;
  }

  // DỮ LIỆU THIẾU ≠ KHÔNG CÓ TÍN HIỆU (audit 23/09/2026). Máy chủ ghi status +
  // source_health; quét thiếu mã thì phải nói thẳng, không được hiện "0 tín hiệu".
  const sv = LIVE.server || {};
  const sh = sv.source_health || {};
  if (sv.status === 'DATA_DEGRADED') {
    el2.className = 'livebar alert';
    el2.innerHTML = `<span class="ldot"></span>
      <b>DỮ LIỆU THIẾU — chưa kết luận được</b>
      <span>máy chủ quét được ${sh.scanned ?? '?'}/${sh.expected ?? '?'} mã (${Math.round((sh.coverage || 0) * 100)}%)${
        sh.spec_ok === false ? ' · thiếu đặc tả tín hiệu từ bản dựng tối qua' : ''}</span>
      <span class="lmuted">"không có tín hiệu" lúc này KHÔNG có nghĩa là không có mã nào đạt · ${hhmm(sv.asof)}</span>
      ${mua.length ? `<b>${mua.length} mã đủ điểm mua: ${mua.map(h => h.sym).join(' · ')}</b>` : ''}`;
    return;
  }

  if (mua.length) {
    el2.className = 'livebar alert mua';
    el2.innerHTML = `<span class="ldot"></span>
      <b>${mua.length} mã đủ điểm mua</b>
      <span>${mua.map(h => h.sym).join(' · ')}</span>
      <span class="lmuted">cập nhật ${hhmm(L.asof)}${L.realtime ? ' (real-time)' : ''}</span>
      <button class="mini" onclick="go('chuong')">Xem chi tiết</button>`;
    return;
  }

  // MUA DÒ (PROD 25/09/2026): đủ ĐK1–8, ĐK9 tối mới có số -> mua lúc ATC, tối xác nhận.
  const doHits = (sv.hits || []).filter(h => h.mua_do);
  const truot = (sv.hits || []).filter(h => h.truot9);
  if (doHits.length || truot.length) {
    el2.className = 'livebar heads';
    el2.innerHTML = `<span class="ldot"></span>` +
      (doHits.length ? `<b>${doHits.length} mã MUA DÒ lúc ATC</b><span>${doHits.map(h => `${esc(h.sym)} <b>${coMuaDoTxt(h.sym)}</b>`).join(' · ')}</span>
        <span class="lmuted">đủ ĐK1–8 · tối ~18–19h xác nhận Điều kiện 9, không đạt thì bán ATC T+${cpV('sell_from',2)}</span>` : '') +
      (truot.length ? `<b>Không đạt ĐK9 → bán ATC T+${cpV('sell_from',2)}:</b><span>${truot.map(h => h.sym).join(' · ')}</span>` : '') +
      `<button class="mini" onclick="go('chuong')">Xem chi tiết</button>`;
    return;
  }

  // ĐỂ MẮT — băng vàng chỉ sáng TRONG ÍT PHÚT ngay sau khi chuông vừa reo, rồi
  // tự dịu xuống. Trước đây nó bật suốt cả phiên chừng nào còn một mã ≥ 2,5%,
  // nên nhìn lúc nào cũng như đang có báo động — thành ra không ai để ý nữa.
  // Mã vẫn nằm nguyên trong trang Chuông báo, chỉ là thanh trên đỉnh thôi hét.
  const dm = L.hits.filter(h => h.level === 'DE_MAT');
  const vuaKeu = (typeof CHUONG !== 'undefined') &&
                 (Date.now() - (CHUONG.lanCuoi || 0) < CHUONG.SANG_MS);
  if (dm.length && vuaKeu) {
    el2.className = 'livebar heads';
    el2.innerHTML = `<span class="ldot"></span>
      <b>${dm.length} mã đang tăng mạnh</b>
      <span>${dm.map(h => `${esc(h.sym)} ${h.pct >= 0 ? '+' : ''}${h.pct}%`).join(' · ')}</span>
      <span class="lmuted">chỉ để mắt, chưa phải lệnh · ${hhmm(L.asof)}</span>
      <button class="mini" onclick="go('chuong')">Xem</button>`;
    return;
  }

  const rt = L.realtime ? ' <b style="color:var(--good)">· real-time</b>' : '';
  const trangthai = (L.open || L.realtime)
    ? `Đang theo dõi thị trường${L.frac ? ` · phiên đã đi ${Math.round(L.frac * 100)}%` : ''}${rt}`
    : `Thị trường đã đóng cửa${rt}`;
  // Anh Son yeu cau bo het ngay thang khoi thanh live — chi noi real-time.
  const eod = '';
  el2.className = 'livebar yen ' + (L.open || L.realtime ? 'on' : 'off');   // 'yen' = không có việc phải làm: điện thoại chỉ hiện ở trang Chuông
  el2.innerHTML = `<span class="ldot"></span><span>${trangthai}</span>
    <span class="lmuted">quét ${L.scanned}/${L.universe || '—'} mã lúc ${hhmm(L.asof)}${
      sap.length ? ` · ${sap.length} mã sắp đủ` : ' · chưa có mã nào đủ điều kiện'}${
      dm.length ? ` · ${dm.length} mã đang tăng mạnh` : ''}</span>${eod}`;
}

/* ---------- băng nổi lên: đỏ = mua, vàng = để mắt ---------- */
function bangBao(list, loai) {
  // Cửa vào thứ hai của chuông: `napLive()` gọi thẳng hàm này, không đi qua
  // reoChuong. Thiếu chốt giờ ở đây thì bảng nổi vẫn bật lúc nửa đêm.
  if (typeof phienMo === 'function' && !phienMo()) return;
  const box = document.getElementById('liveToast');
  if (!box) return;
  if (loai === 'tamtinh') {
    box.innerHTML = `
    <div class="toastin heads">
      <div class="tttl">⏱ Chốt ${String(cpV('chot_phut', 1410)).replace(/(\d\d)$/, ':$1')} — tạm tính từ bảng giá</div>
      <div class="tsub">Đủ biên độ + khối lượng + giá trị lúc ${String(cpV('chot_phut', 1410)).replace(/(\d\d)$/, ':$1')}. <b>Máy chủ xác nhận trong 1–2 phút</b> (còn lượt mua dò, trần ngành).
        Muốn kịp phiên khớp liên tục (tới 14:30) thì chuẩn bị lệnh LO cho mã #1 ngay.</div>
      ${list.map((h, i) => `<div class="trow"><b>#${i + 1} ${esc(h.sym)}</b> ${h.price}
        <span class="${h.pct >= 0 ? 'pos' : 'neg'}">${h.pct >= 0 ? '+' : ''}${h.pct}%</span>
        <span class="lmuted">vol ${h.volr}× · điểm ${h.score}${h.da_tran ? ' · <b>đang ở giá trần</b>' : ''}</span>
        ${(() => { const c = coMuaDo(h.sym); return !c ? '' : c.pct > 0 ? `<div class="tco">Cỡ dự kiến: <b>${coMuaDoTxt(h.sym)}</b></div>`
          : '<div class="tco" style="color:var(--warn)">Cỡ dự kiến 0% — hết chỗ (trần ngành / tiền mặt), nhiều khả năng máy chủ báo KHÔNG MUA</div>'; })()}</div>`).join('')}
      <div class="tact">
        <button class="btn" onclick="go('chuong');dongToast()">Xem chuông báo</button>
        <button class="btn ghost" onclick="dongToast()">Đóng</button>
      </div>
    </div>`;
    box.classList.add('on'); clearTimeout(_toastTimer); _toastTimer = setTimeout(dongToast, 180000); keng('mua');
    return;
  }
  if (loai === 'nhoi' || loai === 'cuav') {
    box.innerHTML = `
    <div class="toastin">
      <div class="tttl">${loai === 'cuav' ? `🟣 CỬA V — MUA ${list.length} mã` : `➕ ${list.length} mã MUA THÊM (nhồi) lúc ATC hôm nay`}</div>
      ${list.map(x => `<div class="trow"><b>${esc(x.sym)}</b> ${x.price}<div class="tco">${esc(x.viec)}</div></div>`).join('')}
      <div class="tsub">${loai === 'cuav' ? 'Mua thẳng (LO), không phải lệnh dò, không chờ Điều kiện 9. Tối chấm lại bằng giá đóng cửa: không còn đủ thì bán 100% ATC T+' + cpV('sell_from', 3) + '.' : 'Bộ máy xác nhận lại tối nay bằng giá đóng cửa.'}</div>
      <div class="tact">
        <button class="btn" onclick="go('danhmuc');dongToast()">Xem Danh mục</button>
        <button class="btn ghost" onclick="dongToast()">Đóng</button>
      </div>
    </div>`;
    box.classList.add('on'); clearTimeout(_toastTimer); keng('mua');
    return;
  }
  if (loai === 'ban') {
    box.innerHTML = `
    <div class="toastin">
      <div class="tttl">🔻 ${list.length} mã phải BÁN lúc ATC hôm nay</div>
      ${list.map(x => `<div class="trow"><b>${esc(x.sym)}</b> ${x.price} · ${esc(x.viec)}</div>`).join('')}
      <div class="tact">
        <button class="btn" onclick="go('danhmuc');dongToast()">Xem Danh mục</button>
        <button class="btn ghost" onclick="dongToast()">Đóng</button>
      </div>
    </div>`;
    box.classList.add('on'); clearTimeout(_toastTimer); keng('ban');
    return;
  }
  const mua = loai === 'mua';
  box.innerHTML = `
    <div class="toastin ${mua ? 'mua' : 'heads'}">
      <div class="tttl">${mua
        ? `${GON ? '' : '🔴 '}${list.length} mã vừa đủ điểm mua`
        : `${GON ? '' : '🟡 '}${list.length} mã trong watchlist đang tăng mạnh`}</div>
      ${mua ? '' : '<div class="tsub">Chỉ để anh ngó chừng — chưa đủ điều kiện vào lệnh.</div>'}
      ${list.map(h => `<div class="trow"><b>${esc(h.sym)}</b> ${h.price}
        <span class="${h.pct >= 0 ? 'pos' : 'neg'}">${h.pct >= 0 ? '+' : ''}${h.pct}%</span>
        <span class="lmuted">vol ${h.volr}×${mua ? ` · GTGD ${h.gtgd} tỷ` : ''} · điểm ${h.score}${
          h.fa ? ' · chưa đạt cơ bản' : ''}</span>${
          /* 13/11/2026 (anh Sơn): băng đỏ ghi luôn cỡ lệnh — % NAV + số tiền theo sổ hệ thống */
          mua ? `<div class="tco">${coMuaDo(h.sym) ? `Vào lệnh: <b>${coMuaDoTxt(h.sym)}</b>` : 'Vào lệnh: chưa tính được cỡ — xem trang Chuông báo'}</div>` : ''}</div>`).join('')}
      <div class="tact">
        <button class="btn" onclick="go('chuong');dongToast()">Xem chuông báo</button>
        <button class="btn ghost" onclick="dongToast()">Đóng</button>
      </div>
    </div>`;
  box.classList.add('on');
  // Băng vàng chỉ là nhắc nhở — tự đóng sau 15 giây để khỏi che màn hình.
  // Băng đỏ (đủ điểm mua) thì đứng yên chờ bấm, vì nó là việc phải làm ngay.
  clearTimeout(_toastTimer);
  if (!mua) _toastTimer = setTimeout(dongToast, 15000);
  keng(loai);
}
let _toastTimer = null;
function dongToast() {
  const b = document.getElementById('liveToast');
  if (b) b.classList.remove('on');
}

/* ============================================================================
   BỘ NẠP DỮ LIỆU SỐNG — bốn file, một nhịp.

     config.json     địa chỉ cầu nối real-time + tên repo. Đọc một lần.
     live.json       kết quả quét của máy chủ (mỗi 10–20 phút)
     portfolio.json  sổ lệnh máy chủ tự ghi (mỗi phiên một lần)
     manual.json     sổ tay anh Sơn đăng lên

   Thiếu file nào thì lùi về ảnh chụp nhúng sẵn trong trang, KHÔNG báo lỗi đỏ lòm
   cho khách hàng xem. Mở bằng file:// trên máy vẫn đọc được ảnh chụp.
   ========================================================================== */
/* CỠ LỆNH MUA DÒ (29/09/2026): PVT báo MUA DÒ mà trang không nói vào bao nhiêu. Cỡ lấy từ máy chủ
   (live.json size_pct = bộ chia vốn theo đèn lúc dựng tối qua), thiếu thì từ ô tra cứu; tiền = % × NAV
   của sổ hệ thống (D.book). Trả {pct, tien} hoặc null. */
function coMuaDo(sym) {
  const sv = ((LIVE.server || {}).hits || []).find(h => h.sym === sym) || {};
  const lk = (D.lookup || {})[sym] || {};
  const p = sv.size_pct ?? lk.size_thuc ?? lk.size_pct;
  if (p == null || p !== p) return null;
  const nav = navHienTai();     // trang khách: NAV quy về tài khoản mẫu (heSoKH)
  return { pct: +p, tien: nav ? nav * p / 100 : null };
}
function coMuaDoTxt(sym) {
  const c = coMuaDo(sym);
  return c ? `${dec(c.pct, 1)}% NAV${c.tien ? ' ≈ ' + vnd(c.tien) : ''}` : 'cỡ: chưa tính được';
}

async function docJSON(ten) {
  try {
    const r = await fetch(ten + '?t=' + Date.now(), { cache: 'no-store' });
    if (!r.ok) return null;
    return await r.json();
  } catch (e) { return null; }
}

/* Đánh dấu một trang là "số liệu đã cũ, phải vẽ lại".
   Lỗi từng gặp: sửa sổ tay ở tab Sổ tay xong bấm sang tab Danh mục thì vẫn thấy
   bảng cũ — vì bộ điều hướng chỉ vẽ một lần rồi thôi. Trang đang mở thì vẽ lại
   ngay; trang đang ẩn thì xoá cờ để lần sau mở tới nó vẽ lại từ đầu. */
/* khách: thay một dòng dài liệt kê đủ điều kiện thiếu bằng chấm đếm, rê chuột xem đủ */
function thieuGon(m) {
  return `<span class="thg" title="Còn thiếu: ${escA(m.join(' · '))}"><i>${'<u></u>'.repeat(Math.min(8, m.length))}</i> thiếu ${m.length} điều kiện</span>`;
}
veLaiTrang.cuon = 0;
addEventListener('scroll', () => { veLaiTrang.cuon = Date.now(); }, { passive: true });
function veLaiTrang(id, ngay) {
  const s = (typeof secs !== 'undefined') && secs[id];
  if (!s || !s.rendered) return;
  // 03/10/2026: trang Hiệu suất chỉ có MỘT ô đổi theo giá (danh mục đang cầm) — vẽ lại riêng ô đó,
  // không dựng lại cả trang (biểu đồ + 213 dòng lịch sử lệnh, mất bộ lọc đang chọn).
  if (id === 'hieusuat') { capNhatDanhMucHieuSuat(); return; }
  if (!s.node.classList.contains('on')) { s.node.innerHTML = ''; s.rendered = false; return; }
  if (id === 'bieudo' && typeof capNhatGiaBieuDo === 'function' && capNhatGiaBieuDo()) return;
  // 24/12/2026: giá mới về mỗi 15 giây mà dựng lại cả trang ngay lúc khách đang cuộn thì màn hình khựng.
  // Đợi ngừng cuộn 0,6 giây (tối đa 6 giây) rồi mới vẽ. Chuông, thông báo, tín hiệu tính ở chỗ khác nên không trễ.
  if (!ngay && !s._doi && Date.now() - veLaiTrang.cuon < 600) {
    s._doi = Date.now();
    const cho = () => { if (Date.now() - veLaiTrang.cuon < 600 && Date.now() - s._doi < 6000) return setTimeout(cho, 250);
      s._doi = 0; (window.requestIdleCallback || setTimeout)(() => veLaiTrang(id, true)); };
    setTimeout(cho, 300); return;
  }
  if (!ngay && s._doi) return;
  // giữ nguyên chỗ đang cuộn + chiều cao trong lúc dựng lại, trang không giật lên giật xuống
  const y = window.scrollY, cao = s.node.offsetHeight;
  s.node.style.minHeight = cao + 'px';
  s.node.innerHTML = '';
  s.fn(s.node);
  s.node.style.minHeight = '';
  if (Math.abs(window.scrollY - y) > 1) window.scrollTo(0, y);
}
function capNhatDanhMucHieuSuat() {
  const e = document.getElementById('hopen');
  if (!e || typeof bangDanhMucNgan !== 'function') return;
  const h = bangDanhMucNgan();
  if (e._h !== h) { e._h = h; e.innerHTML = h; }
}

async function napSo() {
  const [pf, mn] = await Promise.all([docJSON('portfolio.json'), docJSON('manual.json')]);
  if (pf) NSI.pf = pf;
  if (mn && !NSI._manualTuApi) NSI.manual = mn;    // bản đọc qua API GitHub (lệnh Hard) mới hơn bản raw đệm 5 phút
  veLaiTrang('danhmuc');
  if (typeof veHard === 'function') veHard();
  veLaiTrang('watchlist');
  // Trang Hiệu suất cũng có bảng "Danh mục hệ thống đang cầm" với cột Hiện tại và
  // Lãi/lỗ. Thiếu dòng này thì nó giữ nguyên giá của ảnh chụp tối qua trong khi
  // trang Danh mục đã nhảy theo giá real-time — hai trang hiện hai con số khác nhau.
  veLaiTrang('hieusuat');
  // live.json và portfolio.json tải song song: bản quét có thể vẽ trước khi sổ mới về -> vẽ lại thanh trên đỉnh
  // và trang Chuông, để mã sổ đã bán xong không còn hiện "phải BÁN" (daChotSo).
  const kySo = pf ? pf.session_done + '|' + pf.updated : '';
  if (kySo && kySo !== NSI._kySo) { NSI._kySo = kySo; renderLiveBar(); veLaiTrang('chuong'); }
}

/* ---------- CHUÔNG BÁN (29/09/2026) ----------
   Trước đây chuông trên trang chỉ kêu cho MUA / để mắt; luật thoát trong phiên (live.json
   `exits`, cùng exit_rules.decide với sổ ghi tiến, đèn TẠM TÍNH của hôm nay) chỉ đi Telegram —
   mà Telegram chưa từng được cài secret, nên tín hiệu BÁN không tới đâu cả. Nay: mã có luật
   thoát BÁN ĐƯỢC hôm nay -> thanh đỏ trên đỉnh trang + chuông (một lần mỗi mã mỗi phiên, từ 14h00,
   cửa sổ ATC như Telegram). Trước 14h chỉ hiện trên thanh, không kêu (giá còn chạy). */
function viecBan(x) {
  const ph = x.exit_phan != null ? x.exit_phan : 1;
  return `${ph < 1 ? 'HẠ 1/3' : 'BÁN 100%'} (${x.sell_sh != null ? num(x.sell_sh) + ' cp' : ''}${
    x.sell_pct_nav != null ? ' ≈ ' + dec(x.sell_pct_nav, 1) + '% NAV' : ''}) — ${x.exit_reason}`;
}
function chuongBan(L) {
  const ex = ((L && L.exits) || []).filter(x => x.exit_reason && x.sellable !== false);
  const _sig = ((L && L.exits) || []).map(x => x.sym + ':' + (x.exit_reason || '') + ':' + (x.pending_exit || '') + ':' + x.price).join('|');
  if (_sig !== LIVE._exSig) { LIVE._exSig = _sig; veLaiTrang('chuong'); }
  LIVE.ban = ex;
  if (!ex.length || typeof RTV === 'undefined' || typeof reoChuong !== 'function') return;
  const t = (typeof gioVN === 'function') ? gioVN() : new Date();
  if (t.getHours() * 60 + t.getMinutes() < 14 * 60) return;
  const moi = ex.filter(x => !RTV.keu.has('B:' + x.sym + ':' + L.session));
  moi.forEach(x => RTV.keu.add('B:' + x.sym + ':' + L.session));
  if (moi.length) reoChuong(moi.map(x => ({ sym: x.sym, price: x.price, viec: viecBan(x) })), 'ban');
}

/* ---------- MÁY CHỦ ĐÃ CHỐT PHIÊN (22/10/2026) ----------
   true = ngoài giờ khớp lệnh, và bản quét gần nhất của máy chủ chạy SAU giờ đóng cửa
   (live_scan ghi open=false sau 15h06) với đủ dữ liệu. Lúc đó live.json mang số đóng cửa
   thật (gồm ATC) và Điều kiện 9 — mọi bảng tín hiệu và giá đóng cửa phải theo nó, không
   theo nhịp real-time cuối cùng (có thể là giá trước ATC). Nghỉ trưa không tính: máy chủ
   vẫn ghi open=true trong 9h00–15h06. */
function mayChuChotPhien(L) {
  L = L || LIVE.server;
  if (!L || L.open !== false || !L.session || !L.hits) return false;
  if (typeof phienMo === 'function' && phienMo()) return false;
  if (LIVE.stale || L.status === 'DATA_DEGRADED') return false;
  return true;
}
/* Ghi số đóng cửa của máy chủ đè lên dòng real-time cùng mã — để giá ở Danh mục, biểu đồ,
   Chi tiết mã khớp đúng bảng tín hiệu. Đơn vị NSI.rt: đồng. */
function apSoChotPhien(rows) {
  if (!rows || !mayChuChotPhien()) return rows;
  (LIVE.server.hits || []).forEach(h => {
    const r = rows[h.sym];
    if (!r || !(h.price > 0) || !(h.ref > 0)) return;
    r.price = Math.round(h.price * 1000); r.ref = Math.round(h.ref * 1000);
    if (h.vol > 0) r.vol = h.vol;
    if (h.gtgd > 0) r.tv = h.gtgd * 1e9;
    if (r.hi < r.price) r.hi = r.price;
    r.chot = true;
  });
  return rows;
}

/* BÁO NHƯNG KHÔNG VÀO (anh Sơn 22/11/2026): mã đủ điểm mua nhưng bộ máy không mở lệnh. live_scan ghi
   khong_mua = lý do; bộ máy bỏ qua mã đó, mã kế tiếp giữ lượt. Hết lượt dò ('max_unconf') giữ cách hiện cũ. */
const LY_DO_KV = { max_unconf: 'hết lượt mua dò', sector_cap: 'trần ngành', max_total: 'trần tổng vốn', cash: 'hết tiền mặt',
  max_pos_n: 'đủ số mã tối đa', min_size: 'chỗ còn lại dưới cỡ tối thiểu', v_max_n: 'đủ số mã cửa V',
  het_luot_v: 'hết lượt cửa V trong phiên', cho: 'không còn chỗ',
  dang_cam: 'đầu phiên còn cầm mã này, không mua thêm' };
function lyDoKV(h) { return LY_DO_KV[h.khong_mua] || h.khong_mua || ''; }

/* CHUÔNG CỬA V TRÊN WEB (13/11/2026). Máy chủ (live_scan) chấm cửa V từ giờ chốt tới 14h45 theo giá trong phiên và ghi
   live.json['cua_v'].dat (mã đạt giá, duoc_mua = còn lượt). Trước đây chỉ có tin điện thoại; nay trang cũng kêu.
   Cỡ = v_size × NAV (cửa V không nhân hệ số đèn); trần ngành / tiền mặt có thể cắt bớt — tin điện thoại ghi số chính xác. */
function baoCuaV(L) {
  const cv = (L && L.cua_v) || {};
  if (!cv.bat || !(cv.dat || []).length || L.session !== cv.session) return;
  if (typeof phienMo !== 'function' || !phienMo() || typeof reoChuong !== 'function' || (typeof cauHinhCu === 'function' && cauHinhCu(L))) return;
  const t = gioVN(), ph = t.getHours() * 60 + t.getMinutes();
  const gc = +cpV('chot_phut', 1410) || 1410;      // cùng giờ chốt với máy chủ (trước 01/01/2027 ghi cứng 14h25: chuông trễ 15 phút)
  if (ph < Math.floor(gc / 100) * 60 + gc % 100 || ph > 14 * 60 + 46) return;
  LIVE.vKeu = LIVE.vKeu || new Set();
  const vs = cpV('v_size', 0.3), nav = navHienTai();
  const moi = cv.dat.filter(x => x.duoc_mua && !LIVE.vKeu.has(cv.session + ':' + x.sym));
  moi.forEach(x => LIVE.vKeu.add(cv.session + ':' + x.sym));
  // BÁO NHƯNG KHÔNG VÀO (22/11/2026): mã cửa V đủ giá mà bộ máy không vào (trừ hết lượt phiên) — chuông riêng
  const kv = cv.dat.filter(x => !x.duoc_mua && x.khong_vao && x.khong_vao !== 'het_luot_v'
    && !LIVE.vKeu.has(cv.session + ':KV:' + x.sym + ':' + x.khong_vao));
  kv.forEach(x => LIVE.vKeu.add(cv.session + ':KV:' + x.sym + ':' + x.khong_vao));
  if (kv.length && !LIVE.firstLoad) reoChuong(kv.map(x => ({ sym: x.sym, price: (+x.gia).toFixed(2),
    viec: `ĐỦ ĐIỂM CỬA V — BỘ MÁY KHÔNG VÀO (${x.khong_vao_vi || LY_DO_KV[x.khong_vao] || x.khong_vao}) · cỡ PROD tham khảo ${dec(vs * 100, 0)}% NAV nếu tài khoản bạn còn chỗ` })), 'cuav');
  if (!moi.length || LIVE.firstLoad) return;
  reoChuong(moi.map(x => ({ sym: x.sym, price: (+x.gia).toFixed(2),
    viec: `vừa thủng nền rồi bật lại ≥ ${Math.round(cpV('v_up', 0.18) * 100)}% từ đáy (cần đóng cửa ≥ ${(+x.can).toFixed(2)}) · vol ${x.volr}× · cỡ ${dec(vs * 100, 0)}% NAV${nav ? ' ≈ ' + vnd(nav * vs) : ''}` })), 'cuav');
}

/* ---------- nạp live.json ---------- */
/* BÁO ĐÚNG GIỜ (13/11/2026, audit vào lệnh thực tế). Trước đây trang đọc live.json 120 giây/lần, qua GitHub
   Pages (dựng lại ~1 phút sau khi máy chủ ghi) -> chuông MUA DÒ trên web có thể tới sau 14h30, hết phiên
   khớp lệnh liên tục. Trong cửa sổ chốt (14h24–14h46): đọc 15 giây/lần và đọc thêm bản raw trên GitHub
   (có ngay khi máy chủ ghi), lấy bản mới hơn. */
function cuaSoChot() {
  const t = (typeof gioVN === 'function') ? gioVN() : new Date(), d = t.getDay(), p = t.getHours() * 60 + t.getMinutes();
  return d >= 1 && d <= 5 && !ngayNghi(t) && p >= 14 * 60 + 9 && p <= 14 * 60 + 46;
}
async function docLiveRaw() {
  const repo = (NSI.cfg || {}).repo;
  if (!repo || !/^[\w.-]+\/[\w.-]+$/.test(repo)) return null;
  try {
    const r = await fetch(`https://raw.githubusercontent.com/${repo}/main/live.json?t=${Date.now()}`, { cache: 'no-store' });
    if (!r.ok) return null;
    return await r.json();
  } catch (e) { return null; }
}
async function napLive() {
  let L = await docJSON('live.json');
  if (cuaSoChot()) {
    const R = await docLiveRaw();
    if (R && (!L || String(R.asof || '') > String(L.asof || ''))) L = R;
  }
  if (!L) {
    if (!LIVE.rtOn) { LIVE.data = null; LIVE.firstLoad = false; renderLiveBar(); }
    return;
  }
  LIVE.server = L;
  document.querySelectorAll('.bangcu-cho').forEach(o => { const h = noiSoLieuCu(); if (o.innerHTML !== h) o.innerHTML = h; });
  baoCuaV(L);
  // lệnh MUA DÒ mới trong phiên -> trang Danh mục hiện ngay dòng "chờ vào sổ" (29/09/2026)
  const _dsig = (L.hits || []).filter(h => h.mua_do || h.truot9).map(h => h.sym + (h.truot9 ? '!' : '')).join(',');
  if (_dsig !== LIVE._doSig) { LIVE._doSig = _dsig; veLaiTrang('danhmuc'); }
  // live.json quét bằng CẤU HÌNH CŨ (vd. cuối tuần sau khi đổi PROD, chưa có phiên
  // quét mới) -> KHÔNG coi là trạng thái hiện hành, không kêu chuông, nói thẳng.
  LIVE.stale = (typeof cauHinhCu === 'function') && cauHinhCu(L);
  if (LIVE.stale) {
    if (!LIVE.rtOn) { LIVE.data = null; LIVE.firstLoad = false; }
    renderLiveBar(); veLaiTrang('chuong');
    return;
  }
  chuongBan(L);
  // Khi lớp real-time đang chạy thì nó mới là nguồn chính. live.json của máy chủ
  // trễ 10–20 phút; để nó ghi đè lên số real-time là bảng nhảy lùi về quá khứ.
  // NGOẠI TRỪ khi máy chủ đã CHỐT PHIÊN (22/10/2026): sau giờ đóng cửa số của máy chủ là
  // số đóng cửa thật, còn nguồn real-time có thể kẹt ở giá trước ATC (21/10: ORS 14,55
  // KL 1,45× trong khi đóng cửa trần 14,65 KL 5,33×).
  if (LIVE.rtOn && !mayChuChotPhien(L)) return;
  LIVE.data = L;

  // Mã nào MỚI so với lần nạp trước? Hai loại đếm riêng, chuông đỏ ưu tiên.
  const key = (h, k) => k + ':' + h.sym + ':' + L.session;
  const mua = (L.hits || []).filter(h => h.level === 'MUA');
  const dm  = (L.hits || []).filter(h => h.level === 'DE_MAT');
  const muaMoi = mua.filter(h => !LIVE.seen.has(key(h, 'M')));
  const dmMoi  = dm.filter(h => !LIVE.seen.has(key(h, 'D')));
  mua.forEach(h => LIVE.seen.add(key(h, 'M')));
  dm.forEach(h => LIVE.seen.add(key(h, 'D')));

  // Lần nạp đầu tiên không kêu chuông — tránh giật mình khi vừa mở trang.
  if (!LIVE.firstLoad) {
    if (muaMoi.length) bangBao(muaMoi, 'mua');
    else if (dmMoi.length) bangBao(dmMoi, 'demat');
  }
  LIVE.firstLoad = false;
  renderLiveBar();
  veLaiTrang('chuong');
}

/* ============================================================================
   LỚP REAL-TIME — trình duyệt tự hỏi thẳng FireAnt, không chờ máy chủ.

   Vì sao phải có cầu nối: FireAnt không gửi kèm nhãn CORS nên trình duyệt bị
   chặn khi gọi thẳng. Cầu nối là một Worker mười mấy dòng trên Cloudflare, nhận
   một danh sách mã, hỏi FireAnt hộ, rồi trả về kèm nhãn cho phép. Đo được: một
   vòng khoảng 1 giây, chạy 45 giây một lần — tức trễ dưới một phút, không phải
   10–20 phút như lịch của GitHub.

   Không có cầu nối thì lớp này tự tắt, trang vẫn chạy bằng live.json như cũ.
   Địa chỉ cầu nối đặt trong config.json để đổi mà không phải dựng lại trang.
   ========================================================================== */
const RT = { timer: null, dang: false, loi: 0 };

function maCanTheoDoi() {
  const L = D.lookup || {};
  const s = new Set();
  Object.keys(L).forEach(k => { if (L[k].state === 'cho' || L[k].state === 'fa') s.add(k); });
  danhMuc().forEach(p => s.add(p.sym));                 // mã đang cầm phải có giá mới
  ((LIVE.data || {}).hits || []).forEach(h => s.add(h.sym));
  return [...s].slice(0, 60);                           // đủ dùng, đừng làm phiền cầu nối
}

async function napRealtime() {
  const cfg = cfgData();
  if (!cfg.proxy || RT.dang) return;
  const syms = maCanTheoDoi();
  if (!syms.length) return;
  RT.dang = true;
  try {
    const u = cfg.proxy.replace(/\/+$/, '') + '/quotes?syms=' + syms.join(',');
    const r = await fetch(u, { cache: 'no-store' });
    if (!r.ok) throw new Error(r.status);
    const j = await r.json();
    NSI.rt = j.rows || {};
    // Giờ trả về là giờ quốc tế. Đổi sang giờ máy người xem rồi mới hiển thị,
    // không thì thanh trạng thái ghi lệch 7 tiếng.
    const t = new Date(j.at || Date.now());
    NSI.rtAt = new Date(t.getTime() - t.getTimezoneOffset() * 60000)
      .toISOString().slice(0, 19);
    LIVE.rtOn = true;
    RT.loi = 0;
    tinhLaiTinHieu();
    renderLiveBar();
    veLaiTrang('danhmuc');
    veLaiTrang('chuong');
    veLaiTrang('hieusuat');     // bảng danh mục ở trang Hiệu suất cũng phải theo giá mới
  } catch (e) {
    RT.loi++;
    // Cầu nối hỏng bốn nhịp liên tiếp thì thôi, lùi về đọc live.json của máy chủ.
    if (RT.loi >= 4 && RT.timer) {
      clearInterval(RT.timer); RT.timer = null;
      LIVE.rtOn = false;
      if (LIVE.server) { LIVE.data = LIVE.server; renderLiveBar(); veLaiTrang('chuong'); }
    }
  } finally {
    RT.dang = false;
  }
}


/* ---- CỜ MÁY CHỦ CHO LỚP REAL-TIME (sửa 28/09/2026) ----------------------------
   Hai lớp trình duyệt (p11 + p13 VPS) tự tính lại mức tín hiệu từ giá nhanh, nhưng
   trước đây làm RƠI hai cờ của máy chủ:
     mua_do   : đủ ĐK1–8, ĐK9 tối mới có số -> PROD MUA DÒ lúc ATC (stage1 = 1,0)
     dang_cam : hệ thống ĐANG CẦM mã này -> không mua thêm
   Hệ quả: mã mua đỏ vẫn nằm ở "Sắp đủ · còn thiếu Cỡ lệnh mua…" (ĐK9 KHÔNG thể có
   trong phiên), còn mã đang cầm (BVH 28/09) thì trông như sắp mua. Máy chủ là nơi
   DUY NHẤT quyết định; hàm này chỉ chép cờ của nó sang bản ghi trình duyệt.      */
const ODK9 = /^Cỡ lệnh mua/;
function svHitsMap() {
  const m = {};
  ((LIVE.server || {}).hits || []).forEach(h => { if (h && h.sym) m[h.sym] = h; });
  return m;
}
const gioHM = x => String(x).replace(/(\d\d)$/, ':$1');
function apCoMayChu(h, sv, t) {
  const cam = !!((sv && sv.dang_cam && !daChotSo(h.sym)) || (t && t.dang_cam));
  h.dang_cam = cam;
  // bản ghi đã bị đổi thành DANG_CAM ở lần vẽ trước, nay sổ báo đã bán xong -> trả lại mức gốc
  if (!cam && h.level === 'DANG_CAM' && h._mucGoc) h.level = h._mucGoc;
  if (cam && h.level !== 'DANG_CAM') h._mucGoc = h.level;
  h.mua_do = !!(sv && sv.mua_do && !cam);
  h.truot9 = !!(sv && sv.truot9 && !cam);
  // luật tối đa 1 lệnh mua thử treo — máy chủ quyết, trình duyệt chỉ chép cờ (22/10/2026)
  h.khong_mua = (!cam && sv && sv.khong_mua) || null;
  h.khong_mua_vi = h.khong_mua ? (sv.khong_mua_vi || []) : [];
  // thứ tự ưu tiên khi nhiều mã cùng nổ (điểm + Vol/TB20, máy chủ xếp — 22/10/2026)
  h.uu_tien = (sv && sv.uu_tien) || null;
  h.n_ung_vien = (sv && sv.n_ung_vien) || null;
  // mã đã báo MUA DÒ trong phiên: không tự biến mất khi trượt 1 điều kiện (04/11/2026)
  h.da_bao_do = !!(sv && sv.da_bao_do);
  // 30/12/2026 (ca VBB): điểm theo số máy chủ chấm trong phiên (ô tra cứu là điểm tối qua: 41,4 so với 52,9), nhãn "chưa đạt cơ
  // bản" bỏ khi điểm đã đủ — trước đây một thẻ vừa ghi "không mua" vừa ghi "mua đủ lệnh". Mã chỉ đủ sau giờ chuông: không phải mua.
  if (sv && sv.score != null) h.score = sv.score;
  if (sv && (sv.mua_do || sv.level === 'MUA')) h.fa = false;
  if (sv && sv.tre) { h.tre = true; h.fa = false; h.level = 'DE_MAT'; h.miss = sv.miss || []; }
  // CHỐT 14:25 (05/11/2026): mã chốt lúc 14:25 = lệnh dò; trước 14:25 chỉ là đang dẫn, chưa mua
  h.chot = (sv && sv.chot) || null;
  h.chot_gia = (sv && sv.chot_gia) || null;
  h.cho_chot = (sv && sv.cho_chot) || null;
  if (h.cho_chot) h.mua_do = false;
  // BÁO NGAY KHI ĐỦ (31/12/2026): mã chuông đã báo trong phiên — giờ đủ (HHMM), giá lúc báo, KL lúc đó và dự phóng cả phiên
  h.ngay = (!cam && sv && sv.ngay) || null;
  if (h.ngay) { h.ngay_gia = sv.ngay_gia; h.ngay_volr = sv.ngay_volr; h.ngay_dp = sv.ngay_dp; h.ngay_tran = !!sv.ngay_tran; }
  // mua đỏ chỉ khi giá real-time VẪN đủ mọi điều kiện đo được trong phiên (ngoài ĐK9);
  // giá tụt khỏi ngưỡng sau lần quét của máy chủ -> quay về Sắp đủ
  const conThieu = (h.miss || []).filter(k => !ODK9.test(k));
  if (h.mua_do && !h.ngay && h.realtime_mapped && conThieu.length) h.mua_do = false;   // mã báo ngay: KL thật chưa đủ 2× là bình thường, vẫn giữ lượt
  if (h.level === 'MUA' && cam) h.level = 'DANG_CAM';
  else if (h.mua_do && h.level !== 'MUA') h.level = 'MUA_DO';
  else if (cam && (h.level === 'SAP_DU' || h.level === 'THEO_DOI')) h.level = 'DANG_CAM';
  // ĐK9 chưa có số trong phiên thì KHÔNG phải "còn thiếu" với lệnh mua đỏ / mã đang cầm
  if (h.mua_do || cam) h.miss = (h.miss || []).filter(k => !ODK9.test(k));
  return h;
}
const BAC_TH = { MUA: 0, MUA_DO: 0, SAP_DU: 1, DANG_CAM: 2, DE_MAT: 3, THEO_DOI: 4 };

/* Tính lại bốn điều kiện của phiên ngay trong trình duyệt, đúng bằng công thức
   máy chủ dùng. Ngưỡng lấy từ ô tra cứu đã nhúng sẵn trong trang (cập nhật mỗi
   tối), nên không cần tải thêm gì.                                            */
function tinhLaiTinHieu() {
  if (mayChuChotPhien()) { LIVE.data = LIVE.server; return; }
  const R = NSI.rt || {};
  const L = D.lookup || {};
  const hits = [], _svm = svHitsMap();
  Object.keys(R).forEach(sym => {
    const t = L[sym], r = R[sym];
    if (!t || !r || !r.price || !r.ref) return;
    const _sv = ((LIVE.server || {}).hits || []).some(h => h.sym === sym && h.level === 'MUA' && h.prod_ok);
    const _bd = !!(_svm[sym] && _svm[sym].da_bao_do);
    if (t.state !== 'cho' && t.state !== 'fa' && !_sv && !(_svm[sym] && _svm[sym].mua_do) && !_bd) return;
    const pct = r.price / r.ref - 1;
    const volr = t.vma20 ? r.vol / t.vma20 : 0;
    // Điều kiện 7 — cỡ lệnh mua so cỡ lệnh bán. Phải có, không thì lớp real-time
    // báo mua những phiên mà bộ máy chín lớp vốn không đụng tới, và Danh mục hệ
    // thống sẽ lệch với sổ chạy của bộ máy.
    const bavg = r.bc > 0 ? r.bq / r.bc : 0;
    const savg = r.sc > 0 ? r.sq / r.sc : 0;
    const oi = savg > 0 ? bavg / savg : 0;
    const oiMin = (LIVE.server && LIVE.server.ordimb_min) || cpDT();
    const cond = {
      'Biên độ tăng giá': pct * 100 >= t.thr,
      'Khối lượng ≥ 2× TB20': r.vol >= t.need_vol,
      'GTGD ≥ 15 tỷ': r.tv >= ((D.cfg_prod && D.cfg_prod.gtgd_min) || 15e9),
      'Đóng cửa nửa trên nến': r.hi > r.lo ? r.price >= (r.hi + r.lo) / 2 : true,
      [`Cỡ lệnh mua ≥ ${oiMin.toFixed(2)}× cỡ lệnh bán`]: oi >= oiMin,
    };
    const n = Object.values(cond).filter(Boolean).length;
    const cho = t.state === 'cho';
    // MUA chỉ khi máy chủ (signal_spec.py) đã chứng minh đủ mọi điều kiện PROD.
    const sv = ((LIVE.server || {}).hits || []).find(h => h.sym === sym && h.level === 'MUA' && h.prod_ok);
    let lvl = null;
    if (sv) lvl = 'MUA';
    else if (cho && n >= 4) lvl = 'SAP_DU';
    else if (pct * 100 >= (LIVE.data || {}).de_mat_pct || pct * 100 >= 2.5) lvl = 'DE_MAT';
    else if (cho && (volr >= 1.5 || pct * 100 >= t.thr * 0.5)) lvl = 'THEO_DOI';
    // đã báo mua dò trong phiên -> ít nhất ở 'Sắp đủ', ghi rõ thiếu gì (04/11/2026)
    if (_bd && (!lvl || lvl === 'DE_MAT' || lvl === 'THEO_DOI')) lvl = 'SAP_DU';
    if (!lvl) return;
    hits.push({
      sym, name: t.name, level: lvl, fa: t.state === 'fa',
      price: +(r.price / 1000).toFixed(2), ref: +(r.ref / 1000).toFixed(2),
      pct: +(pct * 100).toFixed(2), need_px: (giaCan(r.ref, t.thr, t.exch) || t.need_px * 1000) / 1000,
      volr: +volr.toFixed(2), volr_proj: +volr.toFixed(2), need_vol: t.need_vol,
      vol: r.vol, gtgd: +(r.tv / 1e9).toFixed(1), gtgd_proj: +(r.tv / 1e9).toFixed(1),
      score: t.score, base: t.base, ordimb: +oi.toFixed(2), ordimb_min: oiMin, cond, realtime_mapped: true,
      miss: Object.keys(cond).filter(k => !cond[k]).concat(_bd ? ((_svm[sym].miss || [])
        .filter(k => !/^(Biên độ|Khối lượng|GTGD phiên|Đóng cửa|Cỡ lệnh mua)/.test(k))) : []),
    });
    apCoMayChu(hits[hits.length - 1], _svm[sym], t);
  });
  hits.sort((a, b) => BAC_TH[a.level] - BAC_TH[b.level] || b.pct - a.pct);

  const cu = LIVE.server || LIVE.data || {};
  const mau = Object.values(R)[0] || {};
  // LOI CU: cau noi chi tra GIA, khong tra ngay phien — nen `mau.d` luon
  // undefined, roi xuong `cu.session` (do GitHub Actions ghi vao live.json) roi
  // `D.asof` (ngay dung trang). Ket qua: gia nhay real-time ma ngay dung im o
  // phien cu neu hom do Actions khong chay. `NSI.rtAt` da la gio that lay tu
  // cau noi, nen cat lay ngay o do moi la ngay phien that.
  const ses = mau.d || (NSI.rtAt ? NSI.rtAt.slice(0, 10) : null) || cu.session || D.asof;
  const truoc = new Set((cu.hits || []).filter(h => h.level === 'MUA').map(h => h.sym));
  LIVE.data = Object.assign({}, cu, {
    hits, session: ses, asof: NSI.rtAt, realtime: true,
    scanned: Object.keys(R).length, universe: cu.universe || Object.keys(L).length,
    n_mua: hits.filter(h => h.level === 'MUA' || h.level === 'MUA_DO').length,
    n_de_mat: hits.filter(h => h.level === 'DE_MAT').length,
  });
  // chuông cho mã VỪA đủ điểm mua trong nhịp này
  const moi = hits.filter(h => (h.level === 'MUA' || h.level === 'MUA_DO') && !truoc.has(h.sym)
                            && !LIVE.seen.has('M:' + h.sym + ':' + ses));
  hits.filter(h => h.level === 'MUA' || h.level === 'MUA_DO').forEach(h => LIVE.seen.add('M:' + h.sym + ':' + ses));
  if (!LIVE.firstLoad && moi.length) bangBao(moi, 'mua');
}

function batDauLive() {
  (async () => {
    const c = await docJSON('config.json');
    if (c) NSI.cfg = c;
    await Promise.all([napLive(), napSo()]);
    // Lớp real-time VPS không cần cầu nối nào cả — bật thẳng.
    // Cầu nối Cloudflare (nếu anh Sơn có dựng) giờ chỉ còn dùng để lấy nến
    // cho trang Chi tiết mã, không còn là điều kiện để có giá real-time.
    if (typeof docCaiDat === 'function') docCaiDat();
    if (typeof batRealtimeVPS === 'function') batRealtimeVPS();
  })();
  if (LIVE.timer) clearInterval(LIVE.timer);
  LIVE.timer = setInterval(() => { napLive(); napSo(); }, 120000);
  if (LIVE.timerNhanh) clearInterval(LIVE.timerNhanh);
  LIVE.timerNhanh = setInterval(() => { if (cuaSoChot()) napLive(); }, 15000);   // cửa sổ chốt: 15 giây/lần
  // báo ngay khi đủ (31/12/2026): chuông có thể kêu bất cứ lúc nào trong phiên -> 45 giây nạp một lần từ 9h15 tới giờ chốt
  if (LIVE.timerNgay) clearInterval(LIVE.timerNgay);
  LIVE.timerNgay = setInterval(() => { const t = gioVN(), p = t.getHours() * 60 + t.getMinutes();
    if (cpV('ngay_tu', null) && !document.hidden && phienMo() && p >= 555 && p < 850) napLive(); }, 45000);
  // quay lại tab thì nạp ngay, khỏi chờ hết chu kỳ
  document.addEventListener('visibilitychange', () => {
    if (!document.hidden) { napLive(); napSo(); if (typeof napVPS === 'function') napVPS(); }
  });
}

/* LUẬT THOÁT HÔM NAY trên trang Chuông báo (30/09/2026) — trước đây trang này chỉ có MUA / để mắt,
   tín hiệu BÁN không hiện ở đâu cả. Nguồn: live.json `exits` của máy chủ = exit_rules.decide trên
   sổ ghi tiến, giá đóng cửa TẠM TÍNH + đèn tạm tính của hôm nay, cập nhật mỗi nhịp quét. Liệt kê
   MỌI mã đang cầm: BÁN hôm nay (đỏ) / CHỜ bán ở T+3 (cam) / GIỮ (xám). */
function bangThoat() {
  const sv = LIVE.server || {};
  if (LIVE.stale) return '';
  const ex = (sv.exits || []).filter(x => !daChotSo(x.sym));
  const ss = sv.session ? ddmm(sv.session) : '';
  if (!ex.length) return `<h2>🔻 Luật thoát hôm nay</h2><p class="muted" style="margin-top:0">Sổ ghi tiến không cầm mã nào — không có lệnh bán.</p>`;
  const ban = ex.filter(x => x.exit_reason && x.sellable !== false);
  const cho = ex.filter(x => !x.exit_reason && x.pending_exit);
  const giu = ex.filter(x => !x.exit_reason && !x.pending_exit);
  // Máy chủ trả gain THEO LUẬT (giá ÷ giá vốn đã gồm phí mua − 1, chưa trừ phí bán).
  // Cột lãi hiện tiền THỰC NHẬN như mọi trang khác (09/10/2026: BVH lúc +14,1% lúc +14,4%).
  const laiTN = g => g == null ? null : ((1 + g / 100) * (1 - PHI_BAN) - 1) * 100;
  const dong = (x, mau, viec) => `<tr>
      <td class="sym">${esc(x.sym)}</td><td style="text-align:right">${x.price ?? '—'}</td>
      <td style="text-align:right" class="${laiTN(x.gain) >= 0 ? 'pos' : 'neg'}">${x.gain == null ? '—' : ((laiTN(x.gain) >= 0 ? '+' : '') + dec(laiTN(x.gain), 1) + '%')}</td>
      <td style="text-align:right">${x.peak_gain == null ? '—' : '+' + dec(x.peak_gain, 1) + '%'}</td>
      <td style="text-align:right">${x.profit_floor == null ? '—' : '+' + dec(x.profit_floor, 0) + '%'}</td>
      <td style="text-align:right">T+${x.held ?? '?'}</td>
      <td style="color:var(${mau});font-weight:650;white-space:normal;max-width:420px">${viec}</td></tr>`;
  return `<h2>🔻 Luật thoát hôm nay${ss ? ' — phiên ' + ss : ''}</h2>
    <p class="muted" style="margin-top:0">Máy chủ tính lại mỗi nhịp quét (${hhmm(sv.asof)}) bằng giá đóng cửa <b>tạm tính</b>${
      sv.den_tam_tinh && sv.den_tam_tinh.light ? ' và đèn tạm tính <b>' + (LIGHTNAME[sv.den_tam_tinh.light] || sv.den_tam_tinh.light) + '</b>' : ''}. Chốt thật theo giá đóng cửa; bán lúc <b>ATC</b>. Chuông kêu từ 14h00.</p>
    ${(!sv.den_tam_tinh && sv.den_tam_tinh_loi && sv.open) ? `<p style="margin-top:0;color:var(--warn)"><b>⚠ Chưa có đèn tạm tính hôm nay</b> — ${esc(sv.den_tam_tinh_loi)}. Cỡ lệnh mua trong phiên tạm tính theo đèn hôm qua; mọi luật bán vẫn báo bình thường.</p>` : ''}
    <div class="card tblwrap" style="${ban.length ? 'border-color:var(--critical)' : ''}"><table><thead><tr>
      <th>Mã</th><th style="text-align:right">Giá</th><th style="text-align:right" title="Đã trừ phí mua, phí bán và thuế">Lãi thực nhận</th><th style="text-align:right" title="Theo công thức của luật khoá lãi — chưa trừ phí bán">Đỉnh lãi (theo luật)</th>
      <th style="text-align:right" title="Theo công thức của luật khoá lãi — chưa trừ phí bán">Sàn khoá lãi (theo luật)</th><th style="text-align:right">Giữ</th><th>Việc phải làm</th></tr></thead><tbody>
      ${ban.map(x => dong(x, '--critical', '🔻 ' + esc(viecBan(x)))).join('')}
      ${cho.map(x => dong(x, '--warn', esc(x.action || ('CHỜ — ' + x.pending_exit)))).join('')}
      ${giu.map(x => dong(x, '--text-muted', esc(x.action || 'GIỮ'))).join('')}
    </tbody></table></div>`;
}

/* ============================================================================
   TRANG CHUÔNG BÁO — bản trực tiếp, vẽ từ live.json
   ========================================================================== */
function pageLiveTrucTiep(root, L) {
  // Chuan hoa TRUOC khi ve. live.json den tu may chu khac (repo public, workflow
  // rieng) nen co the thieu truong — mot ban live.json cu hoac hong khong duoc
  // phep lam trang trang. Da vap: `h.miss.length` no khi live.json thieu `miss`.
  L = L || {};
  L.hits = (L.hits || []).map(h => Object.assign({
    sym: '?', name: '', level: 'THEO_DOI', price: null, pct: 0, volr: 0, gtgd: 0,
    score: 0, miss: [], need_px: null, need_vol: null, ordimb: null, fa: false,
  }, h || {}));
  // bản ghi thẳng từ live.json (không có real-time): cờ đã nằm sẵn trong bản ghi
  L.hits.forEach(h => { if (!h.realtime_mapped) apCoMayChu(h, h.mua_do || h.dang_cam || h.truot9 || h.khong_mua || h.uu_tien ? h : null, (D.lookup || {})[h.sym]); });
  const theoUu = (a, b) => (a.uu_tien || 99) - (b.uu_tien || 99);
  // THU TU DU KIEN cho nhom 'Sap du' (22/10/2026): cung cong thuc R38 voi bo may
  // (hang diem CANSLIM + hang Vol/TB20 trong chinh nhom, hoa -> ma) — neu cung no thi vao theo thu tu nay.
  const hangPT = (rows, key) => {
    const n = rows.length, out = new Map();
    const o = rows.slice().sort((a, b) => ((+a[key] || 0) - (+b[key] || 0)) || (a.sym < b.sym ? -1 : a.sym > b.sym ? 1 : 0));
    o.forEach((h, r) => out.set(h.sym, n <= 1 ? 1 : r / (n - 1)));
    return out;
  };
  const xepDuKien = rows => {
    const a = hangPT(rows, 'score'), b = hangPT(rows, 'volr');
    rows.slice().sort((x, y) => ((a.get(y.sym) + b.get(y.sym)) - (a.get(x.sym) + b.get(x.sym))) || (x.sym < y.sym ? -1 : 1))
      .forEach((h, i) => { h.uu_tien_du_kien = i + 1; h.n_du_kien = rows.length; });
    return rows.sort((x, y) => x.uu_tien_du_kien - y.uu_tien_du_kien);
  };
  const last = D.regime[D.regime.length - 1];
  const muaHet = L.hits.filter(h => h.level === 'MUA' || h.level === 'MUA_DO');
  const mua = muaHet.filter(h => !h.khong_mua).sort(theoUu);
  const khongMua = muaHet.filter(h => h.khong_mua).sort(theoUu);
  const cam = L.hits.filter(h => h.level === 'DANG_CAM');
  // Nhóm 'Sắp đủ' (04/11/2026 — tách nhưng ghi rõ): số 'dự kiến' chỉ đánh trong các mã CHƯA có thứ tự
  // thật (mã đang mua dò mang số của máy chủ, không còn hai cái #1); mỗi mã ghi thêm nếu đủ thì đứng
  // trước hay sau mã đang giữ lượt mua dò — cùng công thức điểm + Vol/TB20 với bộ máy.
  const giuLuot = L.hits.find(h => h.uu_tien === 1 && !h.khong_mua && !h.dang_cam);
  const sapHet = L.hits.filter(h => h.level === 'SAP_DU');
  const sap = sapHet.filter(h => h.uu_tien).sort(theoUu).concat(xepDuKien(sapHet.filter(h => !h.uu_tien)));
  if (giuLuot) sap.forEach(h => {
    if (h.uu_tien || h.sym === giuLuot.sym) return;
    const a = hangPT([h, giuLuot], 'score'), b = hangPT([h, giuLuot], 'volr');
    const d = (a.get(h.sym) + b.get(h.sym)) - (a.get(giuLuot.sym) + b.get(giuLuot.sym));
    h.so_voi_giu = { sym: giuLuot.sym, truoc: !giuLuot.ngay && (d > 0 || (d === 0 && h.sym < giuLuot.sym)) };   // mã báo ngay giữ lượt cả phiên, không ai vượt
  });
  const dem = L.hits.filter(h => h.level === 'DE_MAT');
  const theo = L.hits.filter(h => h.level === 'THEO_DOI');
  const smul = { XANH: 1.0, VANG: 0.6, CAM: 0.35, DO: 0.2 }[last.light];

  const bang = (list, tieude, mota) => !list.length ? '' : `
    <h2>${tieude}</h2>
    
    <div class="card tblwrap${GON && _rong() && list.length > 14 && !veLaiTrang.het ? ' cat12' : ''}"><table class="the"><thead><tr>
      <th>Mã</th><th>Doanh nghiệp</th><th style="text-align:right">Giá</th>
      <th style="text-align:right">%</th><th style="text-align:right">Cần đạt</th>
      <th style="text-align:right">Vol/TB20</th><th style="text-align:right">GTGD</th>
      <th style="text-align:right">Điểm</th>
      <th style="text-align:center" title="Nhiều mã cùng đủ điểm mua: mua theo thứ tự này (điểm CANSLIM + Vol/TB20, giống bộ máy)">Thứ tự mua</th>
      <th>Còn thiếu</th></tr></thead><tbody>
      ${list.map(h => `<tr>
        <td class="sym">${esc(h.sym)}${h.khong_mua ? (h.khong_mua === 'max_unconf' ? '<div style="font-size:11px;font-weight:700" class="muted">KHÔNG MUA</div>' : '<div style="font-size:11px;font-weight:700" class="muted">ĐỦ ĐIỂM · KHÔNG VÀO</div>') : h.level === 'MUA_DO' ? (h.ngay ? `<div style="font-size:11px;font-weight:700;color:var(--critical)">MUA DÒ · báo ${gioHM(h.ngay)}</div>` : h.chot ? '<div style="font-size:11px;font-weight:700;color:var(--critical)">CHỐT MUA DÒ</div>' : '<div style="font-size:11px;font-weight:700;color:var(--critical)">MUA DÒ ATC</div>') : ''}${h.dang_cam ? '<div style="font-size:11px;font-weight:700" class="muted">ĐANG CẦM</div>' : ''}${h.cho_chot && h.uu_tien && !h.khong_mua ? `<div style="font-size:11px;font-weight:700;color:var(--warn)">ĐANG DẪN · chốt ${String(h.cho_chot).replace(/(\d\d)$/, ':$1')}</div>` : ''}${h.da_bao_do && !h.mua_do && !h.khong_mua && !h.dang_cam && h.level !== 'MUA' && h.level !== 'MUA_DO' ? '<div style="font-size:11px;font-weight:700;color:var(--warn)">ĐÃ BÁO DÒ</div>' : ''}</td>
        <td class="muted o-an" style="font-size:13px">${(h.name || '').slice(0, 34)}</td>
        <td style="text-align:right" data-l="Giá">${vn(h.price)}</td>
        <td style="text-align:right;font-weight:660" class="o-chinh ${h.pct >= 0 ? 'pos' : 'neg'}">${h.pct >= 0 ? '+' : ''}${vn(h.pct)}%</td>
        <td style="text-align:right" class="muted" data-l="Cần">≥ ${vn(h.need_px)}</td>
        <td style="text-align:right" data-l="Khối lượng">${vn(h.volr)}×${(() => { /* 27/11/2026 (GAS): mã DỰ PHÒNG hiện đúng số dự phóng mà LUẬT dùng (volr_proj_curve,
          = KL ÷ phần phiên đã qua — live_scan.du_phong_ok), không phải số theo đường KL trong ngày — trước đây trang ghi 1,68× mà chuông vẫn báo mua (luật thấy 1,82×) */
          const vp = (h.mua_do_du_phong && h.volr_proj_curve != null) ? h.volr_proj_curve : h.volr_proj;
          return L.open && vp !== h.volr ? ` <span class="muted" title="${h.mua_do_du_phong ? 'Dự phóng theo luật mua dự phòng ATC (cần ≥ 1,8×)' : 'Dự phóng KL cả phiên'}">→${vn(vp)}×</span>` : ''; })()}</td>
        <td style="text-align:right" class="o-an">${vn(h.gtgd)} tỷ</td>
        <td style="text-align:right;color:var(--text-primary);font-weight:640" data-l="Điểm">${vn(h.score)}</td>
        <td style="text-align:center;white-space:nowrap" data-l="Thứ tự mua"${h.uu_tien || h.uu_tien_du_kien ? '' : ' class="o-an"'}>${
          h.uu_tien ? (h.khong_mua
            ? `<span class="muted" style="font-weight:700">#${h.uu_tien}/${h.n_ung_vien}</span><div class="muted" style="font-size:11px">${h.khong_mua === 'max_unconf' ? 'hết lượt' : esc(lyDoKV(h))}</div>`
            : `<span style="font-size:17px;font-weight:780;color:var(--accent)">#${h.uu_tien}</span><span class="muted">/${h.n_ung_vien}</span>${h.uu_tien === 1 ? '<div style="font-size:11px;font-weight:700;color:var(--accent)">MUA TRƯỚC</div>' : ''}`)
          : h.uu_tien_du_kien ? `<span style="font-weight:700">#${h.uu_tien_du_kien}</span><span class="muted">/${h.n_du_kien}</span><div class="muted" style="font-size:11px">dự kiến</div>${h.so_voi_giu ? `<div style="font-size:11px;font-weight:650${h.so_voi_giu.truoc ? ';color:var(--critical)' : ''}" class="${h.so_voi_giu.truoc ? '' : 'muted'}">nếu đủ: ${h.so_voi_giu.truoc ? 'vượt ' + esc(h.so_voi_giu.sym) : 'sau ' + esc(h.so_voi_giu.sym)}</div>` : ''}`
          : '<span class="muted">—</span>'}</td>
        <td class="muted thieu o-dai" style="font-size:12.5px">${h.ordimb != null ? `<span class="${h.ordimb >= (h.ordimb_min || 1.2) ? 'pos' : 'neg'}" title="Cỡ lệnh mua ÷ cỡ lệnh bán — hệ đòi ≥ ${cpDTvi()}">Mua ÷ bán ${dec(h.ordimb)}×</span> · ` : ''}${h.fa ? '<b style="color:var(--warn)">chưa đạt cơ bản — không mua</b> · ' : ''}${
          h.khong_mua && h.khong_mua !== 'max_unconf' ? `<b>Đủ điểm mua — bộ máy không vào (${esc(lyDoKV(h))}).</b> Bộ máy bỏ qua mã này, mã kế tiếp giữ lượt; sổ hệ thống không ghi, không có nhắc bán. Cỡ PROD tham khảo ${coMuaDoTxt(h.sym)} nếu tài khoản bạn còn chỗ.`
          : h.khong_mua ? `<b>Hệ thống không mua mã này.</b> Đang có lệnh dò chưa xác nhận${h.khong_mua_vi.length ? ' (' + h.khong_mua_vi.map(esc).join(', ') + ')' : ''} — mỗi lúc chỉ giữ ${cpV('max_unconf', 1)} lệnh dò chờ xác nhận, mã ưu tiên cao hơn (điểm + Vol/TB20) được vào trước.`
          : h.level === 'MUA_DO' && h.ngay ? `<b style="color:var(--critical)">Đủ điều kiện lúc ${gioHM(h.ngay)}, giá lúc báo ${vn(+(h.ngay_gia / 1000).toFixed(2))} → đặt lệnh LO ngay · ${coMuaDoTxt(h.sym)}</b> · lúc báo KL ${vn(h.ngay_volr)}×, dự phóng cả phiên ${vn(h.ngay_dp)}×${h.ngay_tran ? ' · <b>đang ở giá trần, có thể không khớp</b>' : ''} · đóng cửa hụt KL ${cpSo(cpV('vol_floor', 2))}× / hụt giá hoặc tối không đạt ĐK9 thì bán 100% ATC T+${cpV("sell_from", 3)}`
          : h.level === 'MUA_DO' && h.chot ? `<b style="color:var(--critical)">Chốt lúc ${String(cpV('chot_phut', 1410)).replace(/(\d\d)$/, ':$1')} (giá ${h.chot_gia}) → đặt lệnh LO ngay · ${coMuaDoTxt(h.sym)}</b> · tối ~18–19h xác nhận ĐK9; không đạt thì bán 100% ATC T+${cpV('sell_from', 3)}`
          : h.cho_chot ? `Đang dẫn theo khối lượng dự phóng — <b>chưa mua</b>. ${String(h.cho_chot).replace(/(\d\d)$/, ':$1')} chốt bằng khối lượng khớp thật${h.miss.length ? ' · lúc này thiếu: ' + h.miss.join(' · ') : ''}`
          : h.level === 'MUA_DO' ? `<b style="color:var(--critical)">Đủ ĐK1–8 → mua đủ lệnh lúc ATC · ${coMuaDoTxt(h.sym)}</b> · tối ~18–19h xác nhận ĐK9 (cỡ lệnh mua ≥ ${String(h.ordimb_min || 1.4).replace('.', ',')}× cỡ lệnh bán); không đạt thì bán 100% ATC T+${cpV('sell_from', 3)}${h.miss.length ? ' · lưu ý: ' + h.miss.join(' · ') : ''}`
          : h.dang_cam ? '<b>Hệ thống đang cầm mã này — không mua thêm.</b> Luật thoát xem ở Danh mục hệ thống.'
          : h.da_bao_do && h.level === 'SAP_DU' && !h.uu_tien ? `<b>Đã báo mua dò trong phiên, giờ thiếu:</b> ${h.miss.length ? h.miss.join(' · ') : '—'} · chấm lại bằng số đóng cửa tối nay; không đủ thì bán 100% ATC T+${cpV('sell_from', 3)} nếu đã mua`
          : (h.miss.length ? (GON && h.level === 'THEO_DOI' ? thieuGon(h.miss) : '<span class="chidt">Còn thiếu: </span>' + h.miss.join(' · ')) : '—')}</td>
      </tr>`).join('')}
    </tbody></table></div>${GON && _rong() && list.length > 14 && !veLaiTrang.het ? `<button type="button" class="btn ghost xemhet" onclick="veLaiTrang.het=1;document.querySelectorAll('.cat12').forEach(o=>o.classList.remove('cat12'));this.remove()">Xem cả ${list.length} mã</button>` : ''}`;

  root.innerHTML = `
  <h1>${GON ? 'Chuông báo' : 'Hệ thống hôm nay'}</h1>
  ${bangSoLieuCu()}
  <div class="chtren"><div class="chphu">
  ${typeof bangLenhBan === 'function' ? bangLenhBan() : bangThoat()}
  ${typeof bangDieuKhienChuong === 'function' ? bangDieuKhienChuong() : ''}
  </div>
  <div class="card chden" style="display:flex;gap:26px;align-items:center;flex-wrap:wrap;margin-bottom:14px">
    <div><div class="muted" style="text-transform:uppercase;letter-spacing:.06em;font-weight:600;font-size:12px">Đèn thị trường</div>
      <div style="font-size:34px;font-weight:750;color:var(${LIGHTVAR[last.light]})">${LIGHTNAME[last.light].toUpperCase()}</div>
      <div class="muted">Cỡ vị thế ${Math.round(smul * 100)}% — tức ${dec(42 * smul, 1)}% NAV mỗi lệnh</div>
      ${(() => { const t = (LIVE.server || {}).den_tam_tinh; if (!t || !t.light) return '';
        const doi = t.light !== last.light;
        return `<div style="margin-top:6px;${doi ? 'color:var(--warn);font-weight:700' : ''}" class="${doi ? '' : 'muted'}">Đèn TẠM TÍNH hôm nay: ${LIGHTNAME[t.light] || t.light}${doi ? ' — khác đèn hôm qua' : ''}
          <span class="muted" style="font-weight:400"> · ${t.dcount} ngày phân phối · VNI ${t.vni}${t.vma50 ? ' / MA50 ' + t.vma50 : ''}</span></div>`; })()}</div>
    <div style="border-left:1px solid var(--line);padding-left:26px;display:grid;gap:6px">
      <div><span class="muted">G1 · chỉ số đều trọng số so MA200</span><br>
        <b class="${last.g1 >= (last.g1ma || 0) ? 'pos' : 'neg'}">${last.g1ma ? (last.g1 >= last.g1ma ? 'trên' : 'dưới') : '—'}</b></div>
      <div><span class="muted">G2 · VN-Index so MA50</span><br>
        <b class="${last.vni >= (last.vma50 || 0) ? 'pos' : 'neg'}">${last.vma50 ? (last.vni >= last.vma50 ? 'trên' : 'dưới') : '—'} ${last.vma50 ? last.vma50.toFixed(0) : ''}</b></div>
      <div><span class="muted">G3 · ngày phân phối / 25 phiên</span><br>
        <b class="${last.dd >= 5 ? 'neg' : last.dd >= 3 ? '' : 'pos'}">${last.dd}</b>
        <span class="muted"> · độ rộng ${pct(last.br50, 0)} số mã trên MA50</span></div>
    </div>
    <div style="border-left:1px solid var(--line);padding-left:26px">
      <div class="muted" style="text-transform:uppercase;letter-spacing:.06em;font-weight:600;font-size:12px">Tín hiệu</div>
      <div style="font-size:34px;font-weight:750;color:${mua.length ? 'var(--accent)' : 'var(--text-muted)'}">${mua.length}</div>
      <div class="muted">${sap.length} sắp đủ · ${dem.length} để mắt · ${theo.length} động đậy</div>
    </div>
  </div></div>


  ${mua.length ? bang(mua, '🔴 Đủ điểm mua', '')
    : '<h2>🔴 Đủ điểm mua</h2><p class="muted" style="margin-top:0">Chưa có mã nào.</p>'}

  ${bang(khongMua, '⛔ Đủ điểm mua — bộ máy không vào', '')}

  ${bang(sap, '🟠 Sắp đủ', L.open
      ? 'Còn thiếu một bước, hoặc dự phóng cho thấy sẽ đạt lúc đóng cửa. Cột Vol/TB20 hiện <b>giá trị hiện tại → dự phóng cuối phiên</b>. Cột <b>Thứ tự mua</b>: nếu nhiều mã cùng nổ, vào mã #1 trước (điểm CANSLIM + Vol/TB20, giống bộ máy).'
      : 'Còn thiếu một bước tại thời điểm đóng cửa. Cột <b>Thứ tự mua</b>: nếu nhiều mã cùng nổ, vào mã #1 trước.')}

  ${bang(cam, '⚪ Đang cầm — không mua thêm', 'Mã hệ thống đã nắm giữ. Hôm nay có nổ lại cũng không vào lệnh mới; theo dõi luật thoát ở Danh mục hệ thống.')}

  ${bang(dem, '🟡 Để mắt — đang tăng mạnh',
      `Mã trong watchlist đang tăng từ <b>${L.de_mat_pct || 2.5}%</b> trở lên. Đây <b>chưa phải lệnh</b> — chỉ để anh ngó chừng xem nó có đi tiếp thành phiên bùng nổ không. Nguyên tắc vào lệnh không đổi.`)}

  ${bang(theo, '🟡 Đang động đậy', 'Đã qua mọi cổng nhưng còn xa điểm mua. Để đây theo dõi.')}

  `;
  chamMau(root);
}
/* khách: chấm màu của web thay cho emoji. MUA = xanh thương hiệu, BÁN = đỏ: trước đây cả hai đều đỏ, liếc qua không phân biệt được */
function chamMau(root) {
  if (GON) root.querySelectorAll('h2').forEach(h => { const m = h.textContent.match(/^\s*(🔴|🟠|🟡|⚪|⛔|🔻|⚠️)\s*/u); if (!m) return;
    h.innerHTML = `<i class="chm" style="background:var(${{ '🔴': '--accent', '🔻': '--critical', '🟠': '--serious', '🟡': '--warn' }[m[1]] || '--text-muted'})"></i>` + h.innerHTML.replace(m[0].trim(), '').trimStart(); });
}
