/* ==========================================================================
   p29 — BẢN GỌN CHO KHÁCH TRÊN MÁY TÍNH + ĐI MỘT VÒNG (24/12/2026, anh Sơn: "hơn 2/3 màn hình không phải nội dung")
   Chỉ là hiển thị cho khách (GON). Trang quản trị không chạy file này.
     1. nút tìm mã trên đầu trang: thanh tìm không còn dính, bấm nút hoặc phím / thì mở ra
     2. "Đi một vòng": dẫn khách qua 6 trang, mỗi trang chỉ đúng một chỗ cần nhìn
   ========================================================================== */
const _rong = () => !!(window.matchMedia && matchMedia('(min-width:701px)').matches);
function moTim() {
  const i = document.getElementById('lkIn'); if (!i) return;
  if (document.body.dataset.trang !== 'bieudo' || scrollY > 60) document.body.classList.add('timma');
  i.focus({ preventScroll: true }); i.select();
}
/* ---------- đi một vòng ---------- */
const VONG = [
  ['toancanh', '.ptrec', 'Xem đèn trước', 'Màu đèn cho biết thị trường đang thuận hay xấu. Đèn đỏ thì hệ thống giữ tiền mặt là chính.'],
  ['chuong', '.rtbox', 'Bật chuông', 'Có mã đủ điều kiện mua là máy bạn kêu. Bảng bên dưới cho biết từng mã còn thiếu gì.'],
  ['bieudo', '#lkIn', 'Tìm một mã', 'Gõ mã bạn đang giữ hoặc định mua. Trang hiện giá, tài chính và giá trị hợp lý của mã đó.'],
  ['watchlist', '#wt', 'Mã đang chờ điểm mua', 'Đây là các mã đã đạt điều kiện về công ty. Hệ thống còn chờ một phiên tăng mạnh mới mua.'],
  ['danhmuc', '#dangcam', 'Mã hệ thống đang giữ', 'Mua giá nào, lãi hay lỗ, khi nào bán đều ở đây. Trống nghĩa là hệ thống đang giữ tiền mặt.'],
  ['hieusuat', '#heq', 'Kết quả', 'Luật đang dùng được chạy lại trên dữ liệu cũ, so với VN-Index. Có lệnh lãi và lệnh lỗ, xem đủ ở bảng bên dưới.'],
];
let _vong = null;
function diMotVong(b) {
  if (!VONG[b]) return dungVong();
  const [trang, cho, ten, loi] = VONG[b], cuoi = b === VONG.length - 1;
  if (!_vong) { _vong = document.createElement('div'); _vong.className = 'vong'; _vong.setAttribute('role', 'dialog'); _vong.setAttribute('aria-label', 'Hướng dẫn'); document.body.append(_vong);
    _vong.onclick = e => { const n = e.target.closest('button'); if (n) n.dataset.b ? diMotVong(+n.dataset.b) : dungVong(); }; }
  document.querySelectorAll('.vongsang').forEach(o => o.classList.remove('vongsang'));
  go(trang);
  _vong.innerHTML = `<div class="vgi">${VONG.map((_, i) => `<i class="${i <= b ? 'on' : ''}"></i>`).join('')}</div><b>${ten}</b><p>${loi}</p>
    <div class="vgn"><button type="button" class="vgx">Thôi</button>${b ? `<button type="button" class="btn ghost" data-b="${b - 1}">Lùi</button>` : ''}<button type="button" class="btn"${cuoi ? '' : ` data-b="${b + 1}"`}>${cuoi ? 'Xong' : 'Tiếp'}</button></div>`;
  _vong.querySelector('.btn:not(.ghost)').focus({ preventScroll: true });
  let lan = 0; const tim = () => { if (!_vong || document.body.dataset.trang !== trang) return; const o = document.querySelector(cho === '#dangcam' ? '#pg-danhmuc h2 + .card' : cho);
    if (!o || !o.offsetParent) { if (lan++ < 25) setTimeout(tim, 200); return; }
    const t = cho === '#lkIn' ? o.closest('.lkwrap') : o; t.classList.add('vongsang');
    if (cho === '#lkIn') scrollTo({ top: 0 }); else scrollTo({ top: Math.max(0, t.getBoundingClientRect().top + scrollY - 130), behavior: itChuyenDong() ? 'auto' : 'smooth' }); };
  setTimeout(tim, 120);
}
function dungVong() { if (_vong) { _vong.remove(); const n = document.querySelector('[data-vong]'); if (n && n.offsetParent) n.focus({ preventScroll: true }); } _vong = null; document.querySelectorAll('.vongsang').forEach(o => o.classList.remove('vongsang')); }

if (GON) document.addEventListener('DOMContentLoaded', () => {
  const nut = document.createElement('button'); nut.type = 'button'; nut.className = 'timnut'; nut.setAttribute('aria-label', 'Tìm mã'); nut.title = 'Tìm mã (phím /)';
  nut.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m16.5 16.5 4 4"/></svg><span>Tìm mã</span>';
  nut.onclick = moTim; document.getElementById('mktPill').before(nut);
  // rút ngắn hai tên dài để menu không bị cắt
  if (_rong()) for (const [id, t] of [['danhmuc', 'Danh mục'], ['nganh', 'So sánh']]) { const b = document.querySelector(`#tabs [data-id="${id}"]`), n = b && [...b.childNodes].find(x => x.nodeType === 3 && x.textContent.trim()); if (n) n.textContent = t; }
  // liên hệ: màn rộng thì số điện thoại và Zalo nằm hẳn trên đầu trang (không che số liệu), màn vừa thì là viên nhỏ góc phải
  const cb = document.querySelector('.cbar'), rong = matchMedia('(min-width:1240px)');
  const dat = () => { if (rong.matches) document.getElementById('themebtn').before(cb); else document.querySelector('header.top').after(cb); document.body.classList.toggle('lhtren', rong.matches); const m = document.querySelector('.mtk'); if (m && rong.matches) cb.after(m); };
  dat(); setTimeout(dat, 0); rong.addEventListener('change', dat);
  cb.title = 'Nguyễn Hoàng Sơn · gọi hoặc nhắn Zalo';
  const ft = document.querySelector('footer .wrap'); if (ft) ft.insertAdjacentHTML('afterbegin', `<div class="ftlh"><b>${esc(LIENHE.ten)}</b> <a href="tel:${esc(LIENHE.zalo)}">${esc(LIENHE.sdt)}</a> <a href="${escA(document.getElementById('cbCta').href)}" target="_blank" rel="noopener noreferrer">Nhắn Zalo</a></div>`);
  const dong = () => document.body.classList.remove('timma');
  document.getElementById('lkIn').addEventListener('blur', () => setTimeout(dong, 250));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { dungVong(); dong(); } });
  document.addEventListener('click', e => { if (e.target.closest && e.target.closest('[data-vong]')) diMotVong(0); });
});
