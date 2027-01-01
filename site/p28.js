/* ==========================================================================
   p28 — TRANG "BẮT ĐẦU" + LỜI MỜI ĐĂNG KÝ CHO KHÁCH CHƯA ĐĂNG NHẬP (24/12/2026)
   Chỉ là lớp hiển thị cho KHÁCH. Không tính tín hiệu, không đụng luật mua bán, không đụng chuông.
     1. trang #batdau: web này là gì, vì sao có, một ngày dùng ra sao, mỗi trang trả lời câu gì, nút đi một vòng (p29)
     2. khách chưa đăng nhập: Chuông và Theo dõi vẫn hiện số thật, nhưng che tên mã; bài phân tích đọc trọn 3 mã
     3. khách đã đăng nhập: trang Bắt đầu đổi thành 3 việc làm trong ngày đầu
   Che ở đây là để mời đăng ký, KHÔNG phải bảo mật (người rành máy tính vẫn đọc được mã nguồn).
   24/12/2026: anh Sơn đang MỞ FREE cho mọi người, nên KHOA_KHACH = false, không che gì. Đóng/mở cả web vẫn là nút ở trang quản trị.
   Biết ai là khách: cổng đăng nhập chèn link /mo-tai-khoan cho người chưa đăng nhập; trang quản trị không có link này.
   ========================================================================== */
const KHOA_KHACH = false, SO_BAI_THU = 3, HANG_THU = 3;
const laKhach = () => !!document.querySelector('a[href="/mo-tai-khoan"]:not([data-bd])');
const nutDK = (chu, phu) => `<a class="btn bdnut${phu ? ' ghost' : ''}" data-bd="1" href="/mo-tai-khoan">${chu || 'Mở tài khoản miễn phí'}</a>`;
// chưa có phiên quét mới thì lấy bảng chấm sau phiên gần nhất (cùng bảng trang Chuông báo đang hiện)
const _hitKhach = lv => ((typeof LIVE !== 'undefined' && LIVE.data && LIVE.data.hits) || (D.alerts || {}).alerts || []).filter(h => lv.includes(h.level)).length;
const DEN_DE = {
  XANH: ['Thuận lợi', 'Hệ thống được mua bình thường.'],
  VANG: ['Cẩn thận', 'Hệ thống chỉ mua ít.'],
  CAM: ['Yếu', 'Hệ thống mua rất ít, ưu tiên giữ tiền.'],
  DO: ['Xấu', 'Hệ thống giữ tiền mặt là chính.'],
};
/* mỗi trang trả lời một câu hỏi (24/12/2026, anh Sơn: bỏ hỏi đáp, thay bằng hướng dẫn) */
const BD_TRANG = [
  ['toancanh', 'Toàn cảnh', 'Hôm nay thị trường thuận hay xấu?', 'Nhìn màu đèn trước. Bên dưới là giá đắt hay rẻ, lãi suất và khối ngoại.'],
  ['chuong', 'Chuông báo', 'Mã nào vừa đủ điều kiện mua?', 'Bật chuông một lần. Máy kêu khi có mã đủ điều kiện, kèm giá và khối lượng cần đạt.'],
  ['danhmuc', 'Danh mục hệ thống', 'Hệ thống đang giữ gì, khi nào bán?', 'Mỗi dòng một mã: giá mua, lãi lỗ hiện tại và việc cần làm.'],
  ['watchlist', 'Theo dõi', 'Mã nào tốt nhưng chưa tới lúc mua?', 'Các mã đã đạt về công ty, còn chờ một phiên tăng mạnh.'],
  ['bieudo', 'Chi tiết mã', 'Mã này đáng giá bao nhiêu?', 'Gõ mã để xem giá trị hợp lý ở ba kịch bản và rủi ro lớn nhất.'],
  ['nganh', 'So sánh trong ngành', 'Cùng ngành thì mã nào rẻ hơn?', 'Mã nằm càng gần góc trên bên trái thì lãi càng tốt mà giá càng rẻ.'],
  ['boloc', 'Bộ lọc', 'Vì sao một mã chưa được chọn?', 'Mỗi ô là một điều kiện. Nhìn ô nào chưa đạt là biết lý do.'],
  ['hieusuat', 'Hiệu suất', 'Luật này chạy trên dữ liệu cũ ra sao?', 'Luật chạy lại trên dữ liệu từ 2023, so với VN-Index, có đủ lệnh lãi và lệnh lỗ.'],
];

function pageBatDau(root) {
  const khach = laKhach(), R = (D.regime || []), L = R[R.length - 1] || {}, den = DEN_DE[L.light];
  const sap = _hitKhach(['MUA', 'MUA_DO', 'SAP_DU']), wl = ((D.watchlist || {}).members || []).filter(m => m.status === 'đạt').length;
  const ic = id => `<svg viewBox="0 0 24 24" aria-hidden="true">${(window.nsiIC || {})[id] || ''}</svg>`;
  const viec = (k, t, m, di) => { const x = _luu.doc('nsi_viec').includes(k); return `<li class="${x ? 'xong' : ''}"><button type="button" data-viec="${k}" data-di="${di}"><i aria-hidden="true">${x ? '✓' : ''}</i><span><b>${t}</b><small>${m}</small></span></button></li>`; };
  const moc = (gio, ten, loi, di) => `<li><button type="button" data-di="${di}"><time>${gio}</time><span class="bdic">${ic(di)}</span><b>${ten}</b><small>${loi}</small></button></li>`;
  root.innerHTML = `<div class="bdtren hai">
  <div class="bddau">
    <h1>${khach ? 'Web này canh cổ phiếu thay bạn' : 'Chào bạn. Làm 3 việc này là dùng được ngay.'}</h1>
    <p class="lead">${khach ? 'Mỗi phiên, máy chấm 180 cổ phiếu theo cùng một bộ luật. Mã nào đủ điều kiện mua hoặc tới lúc bán thì web báo cho bạn.' : 'Mỗi việc khoảng một phút.'}</p>
    ${khach ? '' : `<ol class="card bdviec">
    ${viec('chuong', 'Bật chuông', 'Có mã đủ điều kiện là máy bạn kêu.', 'chuong')}
    ${viec('sao', 'Đánh dấu mã bạn đang có', 'Bấm vào một mã rồi bấm ngôi sao. Lần sau mở web là thấy ngay.', 'watchlist')}
    ${viec('canh', 'Đọc Toàn cảnh hôm nay', 'Biết thị trường đang thuận hay xấu trước khi quyết định.', 'toancanh')}</ol>`}
    <div class="bdhang"><button type="button" class="btn${khach ? '' : ' ghost'} bdnut" data-vong="1">Dẫn tôi đi một vòng</button>${khach ? nutDK('', 1) : ''}</div>
    ${khach ? `<p class="bdnho">Web đang mở miễn phí, xem hết không cần tài khoản. Đã có tài khoản? <a data-bd="1" href="/dang-nhap">Đăng nhập</a></p>` : ''}
  </div>
  <div class="card bdnay">
    ${den ? `<div><span>Đèn thị trường${L.date ? ', phiên ' + L.date.slice(8) + '/' + L.date.slice(5, 7) : ''}</span><b style="color:var(${LIGHTVAR[L.light]})">${den[0]}</b><small>${den[1]}</small>
      <div class="bdden" aria-hidden="true">${['XANH', 'VANG', 'CAM', 'DO'].map(m => `<i class="${m === L.light ? 'on' : ''}" style="--m:var(${LIGHTVAR[m]})"><u></u>${DEN_DE[m][0]}</i>`).join('')}</div></div>` : ''}
    <div><span>Mã sắp đủ hoặc đủ điều kiện mua</span><b id="bdSap">${LIVE.data || (D.alerts || {}).alerts ? sap : '…'}</b><small>Xem ở Chuông báo.</small></div>
    <div><span>Mã tốt đang chờ điểm mua</span><b>${wl}</b><small>Xem ở trang Theo dõi.</small></div>
  </div>
  </div>

  <h2>Vì sao có web này</h2>
  <div class="bdvi">
    <div><p>Đi làm cả ngày, không ngồi canh bảng giá được.</p><i aria-hidden="true"></i><b>Máy canh thay. Có việc thì chuông kêu.</b></div>
    <div><p>Thấy giá chạy là nóng ruột, mua đuổi rồi bán vội.</p><i aria-hidden="true"></i><b>Mua và bán theo luật định sẵn, không theo cảm xúc.</b></div>
    <div><p>Tin nhiều quá, đọc xong vẫn không biết giá đang đắt hay rẻ.</p><i aria-hidden="true"></i><b>Mỗi mã gói lại trong 6 câu hỏi và một mức giá trị hợp lý.</b></div>
  </div>

  <h2>Một ngày dùng web</h2>
  <ol class="bdngay">
    ${moc('Trước 9:00', 'Xem đèn', 'Đỏ thì giữ tiền, xanh thì tìm mã.', 'toancanh')}
    ${moc('Trong phiên', 'Để chuông canh', 'Bạn cứ làm việc của mình.', 'chuong')}
    ${moc('Khi chuông kêu', 'Đọc mã đó', 'Giá đắt hay rẻ, rủi ro là gì.', 'bieudo')}
    ${moc('Khi đang giữ', 'Xem khi nào bán', 'Mỗi mã có sẵn điều kiện bán.', 'danhmuc')}
  </ol>

  <h2>Mỗi trang trả lời một câu hỏi</h2>
  <div class="bdtrang">${BD_TRANG.map(([id, ten, hoi, cach]) => `<button type="button" data-di="${id}"><span class="bdic">${ic(id)}</span><span><small>${ten}</small><b>${hoi}</b><span>${cach}</span></span></button>`).join('')}</div>

  <h2>Đọc trước khi dùng</h2>
  <ul class="bdluu"><li>Chuông báo không có nghĩa là chắc lãi. ${bdThang()}</li>
    <li>Con số ở trang Hiệu suất là chạy lại trên dữ liệu cũ, đã trừ phí. Quá khứ không bảo đảm tương lai.</li>
    <li>Web không bao giờ hỏi mật khẩu tài khoản chứng khoán hay nhờ bạn chuyển tiền.</li></ul>
  ${khach ? `<div class="bdhang">${nutDK()}<span class="bdnho" style="margin:0;align-self:center">Điền tên và số điện thoại, Nguyễn Sơn duyệt là vào được.</span></div>` : ''}
  <p class="muted bdnho">Nội dung để tham khảo. Bạn tự quyết định và tự chịu trách nhiệm với tiền của mình.</p>`;
}
function bdThang() {      // lấy đúng số đang hiện ở trang Hiệu suất, không gõ tay con số
  try {
    const C = chiSoKhung(khungHieuSuat()), n = C.deals, w = Math.round(n * C.winrate);
    if (n > 20 && w > 0) return `Từ 2023, chạy lại ${n} lệnh thì ${w} lệnh lãi, ${n - w} lệnh lỗ.`;
  } catch (e) { /* thiếu số thì chỉ nói chữ */ }
  return 'Có lệnh lãi và có lệnh lỗ, xem đủ ở trang Hiệu suất.';
}

/* ---------- che cho khách ---------- */
function bdMoi(id) {
  const sap = _hitKhach(['MUA', 'MUA_DO', 'SAP_DU']);
  const c = { chuong: [sap ? `Đang có ${sap} mã sắp đủ hoặc đủ điều kiện mua` : 'Hôm nay chưa có mã nào đủ điều kiện mua', sap ? 'Mở tài khoản miễn phí để xem tên mã và bật chuông.' : 'Mở tài khoản miễn phí để máy bạn kêu ngay khi có mã.'],
              watchlist: ['Bạn đang xem 3 mã đầu', 'Mở tài khoản miễn phí để xem đủ danh sách mã chờ điểm mua.'],
              bieudo: [`Bạn đã đọc hết ${SO_BAI_THU} bài phân tích thử`, 'Mở tài khoản miễn phí để đọc tất cả các mã.'] }[id];
  const e = document.createElement('div'); e.className = 'card bdmoi'; e.dataset.moi = id;
  e.innerHTML = `<div><b>${c[0]}</b><span>${c[1]}</span></div>${nutDK()}<a data-bd="1" href="/dang-nhap">Đã có tài khoản</a>`;
  return e;
}
/* nút Mở tài khoản: máy tính nằm trên đầu trang, điện thoại nằm trong thanh liên hệ ở đáy. Chỉ hiện với người chưa đăng nhập. */
function thanhLienHe() {
  if (!laKhach() || document.querySelector('.mtk')) return;
  document.body.classList.add('chuadn');
  const nut = l => { const a = document.createElement('a'); a.className = l; a.href = '/mo-tai-khoan'; a.dataset.bd = 1; a.textContent = 'Mở tài khoản'; return a; };
  document.getElementById('themebtn').before(nut('btn mtk'));
  document.getElementById('cbActs').append(nut('cbcta cbmo'));
}
function bdChe() {
  thanhLienHe();
  if (!KHOA_KHACH || typeof laQuanTri === 'function' && laQuanTri() || !laKhach()) return;
  document.body.classList.add('khach');
  for (const id of ['chuong', 'watchlist']) {
    const n = document.getElementById('pg-' + id), h = n && n.querySelector('h1');
    if (h && !n.querySelector('.bdmoi')) h.after(bdMoi(id));
  }
  const n = document.getElementById('pg-bieudo'), k = n && n.querySelector('.ptk');
  if (k && document.body.dataset.trang === 'bieudo' && typeof _chartSym !== 'undefined' && _chartSym) {
    const xem = _luu.doc('nsi_thu'), moi = !xem.includes(_chartSym);
    if (moi && xem.length < SO_BAI_THU) { xem.push(_chartSym); _luu.ghi('nsi_thu', xem); }
    const het = !xem.includes(_chartSym);
    k.classList.toggle('bdhet', het);
    const m = n.querySelector('.bdmoi');
    if (het && !m) k.before(bdMoi('bieudo')); else if (!het && m) m.remove();
  }
}
document.addEventListener('click', e => {
  const b = e.target.closest && e.target.closest('[data-di]'); if (!b || typeof go !== 'function') return;
  if (b.dataset.viec) { const v = _luu.doc('nsi_viec'); if (!v.includes(b.dataset.viec)) _luu.ghi('nsi_viec', [...v, b.dataset.viec]); if (secs.batdau) { secs.batdau.rendered = false; secs.batdau.node.innerHTML = ''; } }
  go(b.dataset.di);
});
document.addEventListener('DOMContentLoaded', () => {
  let cho = 0; const chay = () => { cho = 0; bdChe(); };
  bdChe(); veMaNhanh();
  if (secs.batdau && secs.batdau.rendered) { secs.batdau.node.innerHTML = ''; pageBatDau(secs.batdau.node); }
  // lần đầu ghé web, không theo link riêng nào: mở trang Bắt đầu. Các lần sau vào thẳng Hiệu suất như cũ.
  if (laKhach() && _bdVao === '' && !_luu.doc('nsi_den').length) go('batdau');
  _luu.ghi('nsi_den', [1]);
  const doi = setInterval(() => { const o = document.getElementById('bdSap'); if (LIVE.data) { if (o) o.textContent = _hitKhach(['MUA', 'MUA_DO', 'SAP_DU']); clearInterval(doi); } }, 700);
  setTimeout(() => clearInterval(doi), 20000);
  if (laKhach()) new MutationObserver(() => { if (!cho) cho = requestAnimationFrame(chay); }).observe(document.getElementById('main'), { childList: true, subtree: true });
});
const _bdVao = location.hash.slice(1);
