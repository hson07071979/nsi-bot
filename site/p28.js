/* ==========================================================================
   p28 — TRANG "BẮT ĐẦU" + LỜI MỜI ĐĂNG KÝ CHO KHÁCH CHƯA ĐĂNG NHẬP (24/12/2026)
   Chỉ là lớp hiển thị cho KHÁCH. Không tính tín hiệu, không đụng luật mua bán, không đụng chuông.
     1. trang #batdau: web này là gì, 3 sản phẩm, chưa / đã đăng ký xem được gì, 3 bước, hỏi đáp
     2. khách chưa đăng nhập: Chuông và Theo dõi vẫn hiện số thật, nhưng che tên mã; bài phân tích đọc trọn 3 mã
     3. khách đã đăng nhập: trang Bắt đầu đổi thành 3 việc làm trong ngày đầu
   Che ở đây là để mời đăng ký, KHÔNG phải bảo mật (người rành máy tính vẫn đọc được mã nguồn).
   24/12/2026: anh Sơn đang MỞ FREE cho mọi người, nên KHOA_KHACH = false, không che gì. Đóng/mở cả web vẫn là nút ở trang quản trị.
   Biết ai là khách: cổng đăng nhập chèn link /mo-tai-khoan cho người chưa đăng nhập; trang quản trị không có link này.
   ========================================================================== */
const KHOA_KHACH = false, SO_BAI_THU = 3, HANG_THU = 3;
const laKhach = () => !!document.querySelector('a[href="/mo-tai-khoan"]:not([data-bd])');
const nutDK = (chu, phu) => `<a class="btn bdnut${phu ? ' ghost' : ''}" data-bd="1" href="/mo-tai-khoan">${chu || 'Mở tài khoản miễn phí'}</a>`;
const _hitKhach = lv => ((typeof LIVE !== 'undefined' && LIVE.data && LIVE.data.hits) || []).filter(h => lv.includes(h.level)).length;
const DEN_DE = {
  XANH: ['Thuận lợi', 'Hệ thống được mua bình thường.'],
  VANG: ['Cẩn thận', 'Hệ thống chỉ mua ít.'],
  CAM: ['Yếu', 'Hệ thống mua rất ít, ưu tiên giữ tiền.'],
  DO: ['Xấu', 'Hệ thống giữ tiền mặt là chính.'],
};
const BD_VE = {
  chuong: '<path d="M18 8A6 6 0 1 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>',
  bai: '<path d="M6 3h9l4 4v14H6Z"/><path d="M15 3v4h4M9 12h7M9 16h7"/>',
  canh: '<path d="M4 17a8 8 0 1 1 16 0"/><path d="m12 17 4-5"/>',
};

function pageBatDau(root) {
  const khach = laKhach(), R = (D.regime || []), L = R[R.length - 1] || {}, den = DEN_DE[L.light];
  const sap = _hitKhach(['MUA', 'MUA_DO', 'SAP_DU']), wl = ((D.watchlist || {}).members || []).filter(m => m.status === 'đạt').length;
  const sp = (ve, ten, khi, co, nut, di) => `<article class="card bdsp"><svg viewBox="0 0 24 24" aria-hidden="true">${BD_VE[ve]}</svg>
      <h3>${ten}</h3><p>${khi}</p><p class="bdco">${co}</p><button type="button" class="btn ghost bdnut" data-di="${di}">${nut}</button></article>`;
  const hoi = (q, a) => `<details class="card bdhoi"><summary>${q}</summary><p>${a}</p></details>`;
  const viec = (k, t, m, di) => { const x = _luu.doc('nsi_viec').includes(k); return `<li class="${x ? 'xong' : ''}"><button type="button" data-viec="${k}" data-di="${di}"><i aria-hidden="true">${x ? '✓' : ''}</i><span><b>${t}</b><small>${m}</small></span></button></li>`; };
  root.innerHTML = `<div class="bdtren${khach ? ' hai' : ''}">
  <div class="bddau">
    <h1>${khach ? 'Hôm nay nên để ý mã nào, và khi nào thì nên thoát?' : 'Chào bạn. Làm 3 việc này là dùng được ngay.'}</h1>
    <p class="lead">${khach ? 'Máy quét 180 cổ phiếu mỗi phiên theo một bộ luật cố định rồi báo cho bạn. Bạn không cần biết phân tích, chỉ cần đọc.' : 'Mỗi việc khoảng một phút.'}</p>
    ${khach ? `<div class="bdhang">${nutDK()}<button type="button" class="btn ghost bdnut" data-di="hieusuat">Xem kết quả trước</button></div>
    <p class="bdnho">Web đang mở miễn phí, xem hết không cần tài khoản. Đã có tài khoản? <a data-bd="1" href="/dang-nhap">Đăng nhập</a></p>` : ''}
  </div>
  ${khach ? '' : `<ol class="card bdviec">
    ${viec('chuong', 'Bật chuông', 'Có mã đủ điều kiện là máy bạn kêu.', 'chuong')}
    ${viec('sao', 'Đánh dấu mã bạn đang có', 'Bấm vào một mã rồi bấm ngôi sao. Lần sau mở web là thấy ngay.', 'watchlist')}
    ${viec('canh', 'Đọc Toàn cảnh hôm nay', 'Biết thị trường đang thuận hay xấu trước khi quyết định.', 'toancanh')}</ol>`}
  <div class="card bdnay">
    ${den ? `<div><span>Thị trường hôm nay</span><b style="color:var(${LIGHTVAR[L.light]})">${den[0]}</b><small>${den[1]}</small></div>` : ''}
    <div><span>Mã sắp đủ hoặc đủ điều kiện mua</span><b id="bdSap">${LIVE.data ? sap : '…'}</b><small>${khach && KHOA_KHACH ? 'Mở tài khoản để xem tên mã.' : 'Xem ở Chuông báo.'}</small></div>
    <div><span>Mã tốt đang chờ điểm mua</span><b>${wl}</b><small>${khach && KHOA_KHACH ? `Xem trước ${HANG_THU} mã ở trang Theo dõi.` : 'Xem ở trang Theo dõi.'}</small></div>
  </div>
  </div>

  <h2>Ở đây có 3 thứ cho bạn</h2>
  <div class="bdba">
    ${sp('chuong', 'Chuông báo', 'Dùng khi bạn không có thời gian ngồi canh bảng giá.', 'Báo mã đủ điều kiện mua. Đang giữ thì báo khi nào nên bán.', 'Xem Chuông báo', 'chuong')}
    ${sp('bai', 'Phân tích từng mã', 'Dùng khi bạn đang giữ hoặc định mua một mã.', 'Công ty làm gì, giá đang đắt hay rẻ, rủi ro lớn nhất là gì.', 'Đọc thử một mã', 'phantich-VNM')}
    ${sp('canh', 'Toàn cảnh thị trường', 'Dùng khi bạn muốn biết hôm nay nên mạnh tay hay đứng ngoài.', 'Một đèn màu cho cả thị trường, kèm lý do ngắn.', 'Xem hôm nay', 'toancanh')}
  </div>

  ${khach && KHOA_KHACH ? `<h2>Đăng ký rồi được thêm gì?</h2>
  <div class="card tblwrap"><table class="bdso"><thead><tr><th></th><th>Chưa đăng ký</th><th>Đã đăng ký</th></tr></thead><tbody>
    <tr><td>Kết quả và lịch sử lệnh, cả lãi lẫn lỗ</td><td>Xem hết</td><td>Xem hết</td></tr>
    <tr><td>Toàn cảnh thị trường</td><td>Xem hết</td><td>Xem hết</td></tr>
    <tr><td>Mã đang có tín hiệu hôm nay</td><td>Che tên mã</td><td><b>Thấy tên mã</b></td></tr>
    <tr><td>Danh sách mã chờ điểm mua</td><td>${HANG_THU} mã đầu</td><td><b>Đủ ${wl} mã</b></td></tr>
    <tr><td>Bài phân tích từng mã</td><td>${SO_BAI_THU} mã</td><td><b>Tất cả</b></td></tr></tbody></table></div>` : ''}
  ${khach ? `<h2>Mở tài khoản thế nào?</h2>
  <p class="bdnho">Mở sẵn một tài khoản để khi web chỉ còn dành cho thành viên, bạn vẫn vào được.</p>
  <ol class="card bdbuoc"><li><b>Điền tên và số điện thoại.</b> Đặt một mật khẩu bạn nhớ được.</li>
    <li><b>Chờ Nguyễn Sơn duyệt.</b> Muốn nhanh thì bấm nút nhắn Zalo hiện ra sau khi gửi.</li>
    <li><b>Đăng nhập bằng số điện thoại.</b> Web sẽ chỉ bạn 3 việc đầu tiên.</li></ol>
  <div class="bdhang">${nutDK()}</div>` : ''}

  <h2>Câu hỏi hay gặp</h2>
  ${hoi('Có mất tiền không?', 'Hiện tại không. Web không yêu cầu bạn chuyển tiền hay cho mật khẩu tài khoản chứng khoán. Ai nhân danh web hỏi những thứ đó là lừa đảo.')}
  ${hoi('Chuông báo thì có chắc lãi không?', `Không. ${bdThang()} Hệ thống sống nhờ lệnh lãi lớn hơn lệnh lỗ, không nhờ lần nào cũng đúng.`)}
  ${hoi('Con số lợi nhuận trên web là tiền thật à?', 'Phần lớn là mô phỏng: lấy luật đang dùng chạy lại trên dữ liệu từ 2023, đã trừ phí. Quá khứ không bảo đảm tương lai. Sổ giao dịch thực tế được ghi riêng ở trang Danh mục.')}
  ${hoi('Tôi mới tinh, nên bắt đầu từ đâu?', 'Đọc Toàn cảnh để biết thị trường đang thuận hay xấu. Sau đó mở bài phân tích của một công ty bạn quen. Chưa cần mua gì cả.')}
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
