/* ==========================================================================
   p31 — HÀNH TRÌNH "HỆ THỐNG CÓ HỢP VỚI BẠN?" (02/01/2027, anh Sơn)
   Khách hay hỏi "cho anh một mã". Trang này hỏi lại trước: tiền gì, chịu lỗ tới đâu; cho họ sống thử từ một ngày bất kỳ;
   rồi mới nói hợp hay chưa và % NAV. Chỉ là lớp hiển thị: không tính tín hiệu, không đụng chuông, không đụng cỡ lệnh PROD.
     · Đang chỉ mở ở trang quản trị (p3.js: 'qt'). Anh Sơn duyệt thì bỏ 'qt'.
     · % NAV đọc thẳng cấu hình PROD (cpV). Anh Sơn đổi thì sửa HT_NAV, không sửa chỗ khác.
     · Câu trả lời chỉ nằm trên máy của khách (localStorage), không gửi đi đâu.
   ========================================================================== */
const HT_NAV = null;   // null = theo PROD. Muốn khác: { XANH: 30, VANG: 25, CAM: 15, DO: 8, V: 30 } (% tài khoản mỗi lệnh)
const HT_KY = [[3, 63], [6, 125], [12, 250]];   // tháng, số phiên
const HT_HAT = 8;      // số lần gieo "hụt lệnh" ở kịch bản khó
const HT_HOI = [
  ['lau', 'Khoản này để yên được bao lâu?', [['ngan', 'Dưới 6 tháng'], ['vua', '6 đến 12 tháng'], ['dai', 'Trên 1 năm']]],
  ['vay', 'Trong đó có tiền vay không?', [['khong', 'Không, tiền của tôi'], ['co', 'Có vay hoặc margin']]],
  ['muc', 'Bạn muốn khoản này làm gì?', [['luot', 'Mua bán theo nhịp, giữ vài ngày tới vài tháng'], ['tich', 'Tích sản, giữ nhiều năm'], ['chua', 'Chưa biết, muốn được tư vấn']]],
  ['dat', 'Đang trong giờ giao dịch, chuông kêu thì bạn đặt lệnh được không?', [['duoc', 'Được, trong vài phút'], ['luc', 'Lúc được lúc không'], ['khong', 'Không, tôi bận cả ngày']]],
];
const HT_BUOC = ['Khoản tiền', 'Mức lỗ chịu được', 'Thử một ngày', 'Kết quả'];
const HT_MAU = {   // chỉ hiện ở trang quản trị, để anh Sơn rà nhanh từng trường hợp
  'Lướt theo nhịp, tiền nhàn rỗi': { tien: 200, lau: 'dai', vay: 'khong', muc: 'luot', dat: 'duoc', lo: 15 },
  'Muốn lãi nhưng sợ lỗ': { tien: 50, lau: 'vua', vay: 'khong', muc: 'chua', dat: 'luc', lo: 5 },
  'Đang lỗ, có margin': { tien: 300, lau: 'ngan', vay: 'co', muc: 'chua', dat: 'khong', lo: 10 },
  'Tích sản': { tien: 500, lau: 'dai', vay: 'khong', muc: 'tich', dat: 'khong', lo: 20 },
};
const HT_MD = { buoc: 0, tien: 100, lau: '', vay: '', muc: '', dat: '', lo: 10, daLo: 0, cam: '', ky: 12, kho: 1, vao: null, luot: null };
let HT = Object.assign({}, HT_MD);
const htNho = { doc() { try { return JSON.parse(localStorage.getItem('nsi_hop') || '{}') || {}; } catch (e) { return {}; } }, ghi() { try { localStorage.setItem('nsi_hop', JSON.stringify(HT)); } catch (e) { /* máy chặn lưu thì thôi */ } } };
const htS = (x, d = 0) => (+x).toFixed(d).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.');
const htP = (x, d = 1) => (x > 0.0005 ? '+' : x < -0.0005 ? '−' : '') + htS(Math.abs(x * 100), d) + '%';
const htT = tr => tr >= 1000 ? htS(tr / 1000, tr % 1000 ? 2 : 0).replace(/(,\d*?)0+$/, '$1').replace(/,$/, '') + ' tỷ' : htS(tr, tr < 20 && tr % 1 ? 1 : 0) + ' triệu';
const htN = i => dates[i].split('-').reverse().join('/');

/* ---------- chạy lại cho một khách có tiền mặt cuối phiên s, chỉ nhận lệnh mua SAU phiên s ---------- */
const htGieo = (s, k) => { let x = Math.imul(s * 7919 + k * 104729 + 1, 2654435761) >>> 0; x ^= x >>> 15; x = Math.imul(x, 2246822519) >>> 0; x ^= x >>> 13; return (x >>> 0) / 4294967296; };
function htTheoNgay(hat) {     // hat = null: như chạy lại; hat = số: trượt giá 0,2% mỗi chiều + hụt một nửa số lệnh mua sát giá trần
  const kho = htTheoNgay.kho = htTheoNgay.kho || {}, k = hat == null ? 'x' : hat;
  if (kho[k]) return kho[k];
  const m = {};
  D.hanh_trinh.lenh.forEach((t, j) => {
    if (hat != null && t[3] && htGieo(hat + 1, j) < 0.5) return;
    const v = hat == null ? t[5] : t[5].map((x, i) => i === 0 ? x : x * (i === t[5].length - 1 ? 0.998 * 0.998 : 0.998));
    (m[t[0]] = m[t[0]] || []).push({ a: t[0], b: t[1], w: t[2], v, ma: t[4] });
  });
  return (kho[k] = m);
}
function htChay(s, h, hat, giuDuong) {
  const moi = htTheoNgay(hat); let tien = 1, mo = [], day = 1, cur = 1; const duong = giuDuong ? [1] : null, ds = giuDuong ? [] : null;
  for (let d = s + 1; d <= s + h; d++) {
    if (mo.length) { let bo = 0; for (const p of mo) if (p.b === d) { tien += p.c * p.v[p.v.length - 1]; bo = 1; } if (bo) mo = mo.filter(p => p.b !== d); }
    cur = tien; for (const p of mo) cur += p.c * p.v[d - p.a];
    const them = moi[d];
    if (them) for (const t of them) { const c = t.w * cur; tien -= c; mo.push({ a: t.a, b: t.b, v: t.v, c }); if (ds) ds.push(t.ma); }
    if (cur < day) day = cur;
    if (duong) duong.push(cur);
  }
  return { cuoi: cur - 1, day: day - 1, duong, ds };
}
const htDau = () => Math.max(0, dates.findIndex(d => d >= D.hanh_trinh.tu) - 1);
function htPhanBo(ky, kho) {   // mọi ngày vào có đủ số phiên phía sau. Kịch bản khó: đếm ĐỦ mọi lượt gieo, không lấy trung bình (lấy giữa sẽ giấu mất lượt lỗ)
  const c = htPhanBo.kho = htPhanBo.kho || {}, k = ky + '|' + kho; if (c[k]) return c[k];
  const h = HT_KY.find(x => x[0] === ky)[1], i0 = htDau(), n = dates.length - 1 - h, hat = kho ? HT_HAT : 1, lai = [];
  let dayNhat = 0, xau = 0, tot = 0;
  for (let s = i0; s <= n; s++) for (let g = 0; g < hat; g++) {
    const r = htChay(s, h, kho ? g : null), j = lai.push(r.cuoi) - 1;
    if (r.cuoi < lai[xau]) xau = j; if (r.cuoi > lai[tot]) tot = j; if (r.day < dayNhat) dayNhat = r.day;
  }
  const sx = [...lai].sort((a, b) => a - b), q = p => sx[Math.round((sx.length - 1) * p)], cho = j => [i0 + Math.floor(j / hat), j % hat];
  return (c[k] = { h, i0, n, lai, hat, giua: q(.5), xau: lai[xau], tot: lai[tot], tyle: lai.filter(x => x > 0).length / lai.length, dayNhat, oXau: cho(xau), oTot: cho(tot) });
}
const htMot = (s, ky, kho) => htChay(s, HT_KY.find(x => x[0] === ky)[1], kho ? (HT.luot == null ? s % HT_HAT : HT.luot) : null, true);

/* ---------- % NAV mỗi lệnh: PROD hiện tại ---------- */
function htNav() {
  if (HT_NAV) return Object.assign({ prod: false }, HT_NAV);
  const g = cpV('base_size', .42), tr = Math.min(cpV('sector_cap', .3), cpV('max_pos', .5)), m = cpV('size_map', { XANH: 1, VANG: .6, CAM: .35, DO: .2 });
  const o = { prod: true, V: cpV('v_size', .3) * 100 };
  for (const k of ['XANH', 'VANG', 'CAM', 'DO']) o[k] = Math.min(g * m[k], tr) * 100;
  return o;
}

// câu giải thích đi theo số thật: hai đèn cùng cỡ thì nói cùng cỡ (R66: Cam có thể lên bằng Vàng)
function htCauDen(N) {
  const k = ['XANH', 'VANG', 'CAM', 'DO'], bang = k.filter((x, i) => (i && Math.abs(N[x] - N[k[i - 1]]) < .05) || (i < 3 && Math.abs(N[x] - N[k[i + 1]]) < .05));
  if (!bang.length) return 'Mức này đi theo đèn thị trường. Thị trường càng xấu, mỗi lệnh càng nhỏ.';
  if (bang.length === 4) return 'Hiện mọi màu đèn vào cùng cỡ.';
  return `Mức này đi theo đèn thị trường. Đèn ${bang.map(x => LIGHTNAME[x]).join(' và ')} vào cùng cỡ.`;
}

/* ---------- xét hợp hay chưa. Ngưỡng lỗ lấy từ chính kết quả chạy lại, không gõ tay ---------- */
function htXet() {
  const B = htPhanBo(12, 1), sau = Math.ceil(-B.dayNhat * 100), chan = [], can = [], ok = [];
  if (HT.vay === 'co') chan.push(['Có tiền vay', 'Hệ thống có lúc thua nhiều lệnh liền. Tiền vay thì bạn có thể bị buộc bán đúng lúc đó.']);
  else ok.push(['Tiền của mình', 'Thua vài lệnh vẫn đi tiếp được.']);
  if (HT.lau === 'ngan') chan.push(['Sắp cần tới tiền', `Vào rồi rút sau 3 tháng, cứ 10 lượt thử thì khoảng ${Math.round((1 - htPhanBo(3, 1).tyle) * 10)} lượt chưa có lãi.`]);
  else ok.push(['Đủ thời gian', HT.lau === 'dai' ? 'Để được trên một năm.' : 'Để được từ 6 tháng.']);
  if (HT.muc === 'tich') chan.push(['Bạn muốn tích sản', 'Hệ thống này mua rồi bán theo nhịp, phần lớn lệnh chỉ giữ vài ngày. Tích sản nên chọn công ty theo giá trị hợp lý.']);
  else if (HT.muc === 'chua') can.push(['Chưa rõ mục đích', 'Nói chuyện với Sơn trước để chọn đúng cách đầu tư.']);
  else ok.push(['Đúng kiểu đầu tư', 'Mua bán theo nhịp là việc hệ thống làm.']);
  if (HT.dat === 'khong') chan.push(['Không đặt lệnh kịp', 'Nhiều mã lên sát giá trần ngay sau khi báo. Chậm là hụt.']);
  else if (HT.dat === 'luc') can.push(['Có lúc đặt lệnh không kịp', `Chạy lại với một nửa số lệnh sát giá trần bị hụt, mức lãi giữa sau 12 tháng còn ${htP(B.giua, 0)} thay vì ${htP(htPhanBo(12, 0).giua, 0)}.`]);
  else ok.push(['Đặt lệnh kịp', 'Bật chuông để nhận ngay.']);
  if (HT.lo < sau) chan.push([`Bạn chỉ chịu được lỗ ${HT.lo}%`, `Ở kịch bản khó, có khách từng lỗ tới ${sau}% so với vốn. Lúc đó bạn dễ bỏ ngang.`]);
  else if (HT.lo < sau * 1.5) can.push([`Mức chịu lỗ ${HT.lo}% hơi sát`, `Ở kịch bản khó từng lỗ tới ${sau}%. Ngoài đời có thể sâu hơn.`]);
  else ok.push([`Chịu được lỗ ${HT.lo}%`, `Sâu hơn mức ${sau}% từng gặp ở kịch bản khó.`]);
  return { chan, can, ok, muc: chan.length ? 'chua' : can.length ? 'can' : 'hop' };
}

/* ---------- vẽ ---------- */
const HT_CSS = `
.ht{max-width:1120px;margin:0 auto}.ht h1{font-size:clamp(28px,3.4vw,44px);line-height:1.2;letter-spacing:-.02em;margin:0 0 10px;text-wrap:balance}.ht h2{font-size:clamp(22px,2.2vw,28px);line-height:1.3;margin:0 0 8px;text-wrap:balance}
.ht p{font-size:16.5px;max-width:64ch;margin:0 0 12px;color:var(--text-secondary)}.ht small{font-size:14px;color:var(--text-muted)}
.htqt{display:flex;flex-wrap:wrap;gap:8px;align-items:center;padding:12px 16px;margin:0 0 26px;border:1px dashed var(--line);border-radius:12px;font-size:14.5px;color:var(--text-secondary)}.htqt b{color:var(--text-primary);margin-right:4px}.htqt button{min-height:40px;padding:0 13px;border:1px solid var(--line);border-radius:10px;background:var(--surface-1);color:var(--text-primary);font:inherit;cursor:pointer}.htqt button:hover{border-color:var(--accent)}
.htdg{list-style:none;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));margin:0 0 34px;padding:0}.htdg button{all:unset;box-sizing:border-box;display:block;width:100%;min-height:44px;padding-top:16px;position:relative;font-size:15px;color:var(--text-muted);cursor:pointer}.htdg button::before{content:'';position:absolute;left:0;right:0;top:5px;height:2px;background:var(--line)}.htdg button::after{content:'';position:absolute;left:0;top:0;width:12px;height:12px;border-radius:50%;background:var(--bg);border:2px solid var(--line);box-sizing:border-box}
.htdg .qua button::before{background:var(--accent)}.htdg .qua button::after,.htdg .nay button::after{background:var(--accent);border-color:var(--accent)}.htdg .nay button{color:var(--text-primary);font-weight:650}.htdg button:disabled{cursor:default}.htdg li:last-child button::before{display:none}
.htdg button:focus-visible,.ht input:focus-visible,.htc:focus-within,.htqt button:focus-visible,.ht summary:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
.hthoi{border:0;margin:0;padding:22px 0;border-top:1px solid var(--line);min-width:0}.hthoi legend,.htlab{font-size:18px;font-weight:600;padding:0;margin:0 0 12px;float:left;width:100%;color:var(--text-primary)}.hthoi legend+*,.hthoi .httien{clear:both}
.htcs{display:flex;flex-wrap:wrap;gap:10px}.htc{display:flex;align-items:center;min-height:48px;padding:8px 18px;border:1.5px solid var(--line);border-radius:12px;background:var(--surface-1);font-size:16px;cursor:pointer;transition:border-color .15s,background .15s}.htc:hover{border-color:var(--accent)}.htc input{position:absolute;opacity:0;width:1px;height:1px}.htc:has(:checked){border-color:var(--accent);background:color-mix(in srgb,var(--accent) 12%,var(--surface-1));font-weight:600}
.httien{display:flex;align-items:baseline;gap:10px;font-size:20px}.httien input{width:6.2ch;font:inherit;font-size:36px;font-weight:700;padding:2px 0;border:0;border-bottom:2px solid var(--accent);border-radius:0;background:none;color:var(--text-primary);font-variant-numeric:tabular-nums}
.ht input[type=range]{width:100%;height:44px;margin:0;accent-color:var(--accent);cursor:pointer}.ht details{border-top:1px solid var(--line);padding:16px 0}.ht summary{cursor:pointer;font-size:16.5px;font-weight:600;min-height:32px}.ht textarea,.ht input[type=date]{font:inherit;font-size:16px;color:var(--text-primary);background:var(--surface-1);border:1.5px solid var(--line);border-radius:10px;padding:10px 12px;min-height:46px;color-scheme:inherit}.ht textarea{width:100%;max-width:640px;box-sizing:border-box;margin-top:10px}
.htnut{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-top:26px}.htnut .btn,.ht .btn{min-height:48px;padding:0 22px;border-radius:12px;font-size:16px;font-weight:600;display:inline-flex;align-items:center;justify-content:center}.htnut .btn:disabled{opacity:.45;cursor:not-allowed}.htthieu{color:var(--text-secondary);font-size:15px}
.htlo{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:44px;align-items:center}.htcot{display:grid;grid-template-columns:1fr 1fr;gap:20px;height:290px;align-items:end}.htcot>div{display:flex;flex-direction:column;justify-content:flex-end;height:100%;text-align:center;font-size:16px;color:var(--text-secondary)}.htcot b{display:block;font-size:22px;color:var(--text-primary);font-variant-numeric:tabular-nums;margin-bottom:8px}.htcot i{display:block;background:var(--accent);border-radius:8px 8px 0 0;transition:height .25s}.htcot u{display:grid;place-items:center;text-decoration:none;font-size:15px;color:var(--text-secondary);border:1.5px dashed var(--text-muted);border-bottom:0;border-radius:8px 8px 0 0;box-sizing:border-box;overflow:hidden;transition:height .25s}.htcot u+i{border-radius:0}.htcot span{padding-top:8px;border-top:1px solid var(--line)}
.htso{font-size:clamp(34px,4vw,54px);font-weight:750;line-height:1.2;letter-spacing:-.02em;color:var(--text-primary);font-variant-numeric:tabular-nums}
.htdk{display:flex;flex-wrap:wrap;gap:12px 22px;align-items:center;margin:16px 0}.ht .seg button{min-height:44px;padding:0 15px;font-size:15px}.ht .mini2{min-height:44px;padding:0 15px;border:1px solid var(--line);border-radius:10px;background:var(--surface-1);color:var(--text-primary);font:inherit;font-size:15px;cursor:pointer}.ht .mini2:hover{border-color:var(--accent)}
.htkq{font-size:clamp(20px,2.2vw,27px)!important;line-height:1.4;color:var(--text-primary)!important;max-width:44ch!important;text-wrap:pretty;min-height:2.8em}.htkq b{font-variant-numeric:tabular-nums}.htsvg{display:block;width:100%;overflow:visible;touch-action:pan-y}.htsvg text{font-size:13.5px;fill:var(--text-secondary);font-family:inherit}.htbd{margin-top:38px}.htbd button{all:unset}
.htba{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin:20px 0 0}.htba div{border-top:2px solid var(--line);padding-top:10px}.htba dt{font-size:15px;color:var(--text-secondary)}.htba dd{margin:2px 0 0;font-size:25px;font-weight:700;font-variant-numeric:tabular-nums}.htba{padding:0}
.htly{list-style:none;padding:0;margin:20px 0 0;display:grid;gap:0}.htly li{display:grid;grid-template-columns:28px minmax(0,1fr);gap:12px;padding:14px 0;border-top:1px solid var(--line);font-size:16px;color:var(--text-secondary);line-height:1.5}.htly svg{width:24px;height:24px;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;margin-top:1px}.htly b{display:block;color:var(--text-primary);font-size:17px}.htly .k svg{stroke:var(--serious)}.htly .c svg{stroke:var(--warn)}.htly .o svg{stroke:var(--good)}
.htnav{margin-top:42px}.htden{display:grid;grid-template-columns:1.55fr 1fr;gap:34px;align-items:start;margin-top:18px}.htnay .htso{color:var(--accent)}.htbang{width:100%;border-collapse:collapse;font-size:16px}.htbang td{padding:12px 8px;border-top:1px solid var(--line);white-space:normal!important}.htbang td:nth-child(n+2){text-align:right;font-variant-numeric:tabular-nums}.htbang tr.nay td{font-weight:700;background:color-mix(in srgb,var(--accent) 10%,transparent)}.htbang i{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:9px}.htbang small{display:block;font-weight:400}
.htluu{margin-top:30px;padding-top:16px;border-top:1px solid var(--line)}.htluu p,.htghi{font-size:15px!important;color:var(--text-muted)!important}
@media(max-width:760px){.htdg button{font-size:13.5px;line-height:1.3;padding-right:6px}.htlo,.htden{grid-template-columns:minmax(0,1fr);gap:24px}.htcot{height:230px}.htba{grid-template-columns:minmax(0,1fr);gap:0}.htba div{display:flex;justify-content:space-between;align-items:baseline;gap:12px;border-top:1px solid var(--line);padding:10px 0}.htba dd{margin:0;font-size:21px}.htcs{flex-direction:column}.htc{width:100%;box-sizing:border-box}.htnut .btn{flex:1 1 100%}.htkq{min-height:4.2em}}
@media(prefers-reduced-motion:reduce){.ht *{transition:none!important}}`;
const HT_IC = { k: '<path d="M6 6l12 12M18 6 6 18"/>', c: '<path d="M12 4v10M12 19v.5"/>', o: '<path d="m5 12.5 4.5 4.5L19 7.5"/>' };

function pageHopKhong(root) {
  if (!document.getElementById('htcss')) { const s = document.createElement('style'); s.id = 'htcss'; s.textContent = HT_CSS; document.head.append(s); }
  if (!D.hanh_trinh || !(D.hanh_trinh.lenh || []).length) {
    root.innerHTML = '<div class="ht"><h1>Hệ thống có hợp với bạn?</h1><p>Chưa có số liệu để chạy thử. Trang tự mở sau bản cập nhật tối.</p></div>'; return;
  }
  const cu = htNho.doc(); for (const k in HT_MD) if (cu[k] !== undefined && typeof cu[k] === typeof HT_MD[k] || (k === 'vao' || k === 'luot') && Number.isInteger(cu[k])) HT[k] = cu[k];
  if (HT.buoc > 0 && !htDu()) HT.buoc = 0;
  root.innerHTML = '<div class="ht"></div>'; htVe(root.firstChild);
}
const htDu = () => HT.tien > 0 && HT_HOI.every(([k, , o]) => o.some(x => x[0] === HT[k]));
function htVe(r, tuBuoc) {
  const qt = typeof laQuanTri === 'function' && laQuanTri(), b = HT.buoc;
  r.innerHTML = `${qt ? `<div class="htqt"><b>Chỉ anh Sơn thấy trang này.</b> Xem thử với khách: ${Object.keys(HT_MAU).map(k => `<button type="button" data-mau="${esc(k)}">${esc(k)}</button>`).join('')}</div>` : ''}
    <ol class="htdg" aria-label="Các bước">${HT_BUOC.map((t, i) => `<li class="${i < b ? 'qua' : i === b ? 'nay' : ''}"><button type="button" data-b="${i}"${i === b ? ' aria-current="step"' : ''}${i > 0 && !htDu() ? ' disabled' : ''}>${t}</button></li>`).join('')}</ol>
    <div id="htth">${[htB1, htB2, htB3, htB4][b]()}</div>`;
  r.onclick = e => {
    const t = e.target.closest('[data-b],[data-mau]'); if (!t || t.disabled) return;
    if (t.dataset.mau) { HT = Object.assign({}, HT_MD, HT_MAU[t.dataset.mau], { daLo: 1, buoc: 3 }); } else HT.buoc = +t.dataset.b;
    htNho.ghi(); htVe(r, true);
  };
  [htG1, htG2, htG3, htG4][b](r);
  if (tuBuoc) { const h = r.querySelector('#htth h1,#htth h2'); scrollTo({ top: 0, behavior: 'instant' }); if (h) { h.tabIndex = -1; h.style.outline = 'none'; h.focus({ preventScroll: true }); } }
}

/* --- 1. khoản tiền --- */
function htB1() {
  return `<h1>Trước khi hỏi mua mã nào, xem hệ thống có hợp với bạn không</h1>
    <p>Cùng một mã, người này mua được mà người kia không nên. Trả lời vài câu, rồi thử xem nếu bạn vào ở một ngày bất kỳ thì tiền ra sao. Khoảng 2 phút.</p>
    <div class="hthoi"><label class="htlab" for="httien">Bạn định bỏ vào bao nhiêu?</label><div class="httien"><input id="httien" type="text" inputmode="numeric" autocomplete="off" value="${htS(HT.tien)}"><span>triệu đồng</span></div></div>
    ${HT_HOI.map(([k, hoi, o]) => `<fieldset class="hthoi"><legend>${hoi}</legend><div class="htcs">${o.map(([v, t]) => `<label class="htc"><input type="radio" name="ht_${k}" value="${v}"${HT[k] === v ? ' checked' : ''}>${t}</label>`).join('')}</div></fieldset>`).join('')}
    <details${HT.cam ? ' open' : ''}><summary>Bạn đang cầm mã nào, hay đang lỗ? (không bắt buộc)</summary><p style="margin-top:10px">Ghi mã, giá mua, còn bao nhiêu tiền mặt, mỗi tháng thêm được bao nhiêu. Sơn cần mấy ý này mới tư vấn được.</p>
      <textarea id="htcam" rows="3" maxlength="400" aria-label="Mã đang cầm và tiền mặt còn lại" placeholder="Ví dụ: HPG giá 30, chiếm nửa tài khoản, còn 20 triệu tiền mặt">${esc(HT.cam)}</textarea></details>
    <div class="htnut"><button type="button" class="btn" data-b="1" id="httiep">Tiếp: mức lỗ chịu được</button><span class="htthieu" id="htthieu" role="status"></span></div>
    <p class="htghi" style="margin-top:14px">Câu trả lời chỉ lưu trên máy của bạn.</p>`;
}
function htG1(r) {
  const dat = () => { const thieu = HT_HOI.filter(([k]) => !HT[k]).length, tien = HT.tien > 0, ok = htDu();
    r.querySelector('#httiep').disabled = !ok; r.querySelector('#htthieu').textContent = ok ? '' : !tien ? 'Nhập số tiền trước.' : `Còn ${thieu} câu chưa chọn.`;
    r.querySelectorAll('.htdg button').forEach((b, i) => { b.disabled = i > 0 && !ok; }); htNho.ghi(); };
  const i = r.querySelector('#httien');
  i.oninput = () => { const n = Math.min(100000, +i.value.replace(/\D/g, '') || 0); HT.tien = n; i.value = n ? htS(n) : ''; dat(); };
  r.querySelector('#htcam').oninput = e => { HT.cam = e.target.value; htNho.ghi(); };
  r.querySelectorAll('.htc input').forEach(o => { o.onchange = () => { HT[o.name.slice(3)] = o.value; dat(); }; });
  dat();
}

/* --- 2. mức lỗ chịu được --- */
function htB2() {
  return `<h2>Lỗ tới đâu thì bạn mất ngủ?</h2><p>Nghĩ bằng tiền, đừng nghĩ bằng phần trăm. Kéo tới mức mà thấp hơn nữa là bạn sẽ bán hết.</p>
    <div class="htlo"><div><div class="htso" id="htlos"></div><p id="htlop"></p><input type="range" id="htlo" min="3" max="30" step="1" value="${HT.lo}" aria-label="Mức lỗ chịu được, phần trăm"><div style="display:flex;justify-content:space-between"><small>Lỗ 3%</small><small>Lỗ 30%</small></div></div>
      <div class="htcot" aria-hidden="true"><div><b>${htT(HT.tien)}</b><i style="height:200px;max-height:78%"></i><span>Lúc bỏ vào</span></div><div><b id="htcon"></b><u id="htmat"></u><i id="htconc"></i><span>Lúc tệ nhất</span></div></div></div>
    <div class="htnut"><button type="button" class="btn" data-b="2">Tiếp: thử một ngày</button><button type="button" class="btn ghost" data-b="0">Quay lại</button></div>`;
}
function htG2(r) {
  const q = s => r.querySelector(s), cao = r.querySelector('.htcot i').getBoundingClientRect().height || 180;
  const dat = () => { const mat = HT.tien * HT.lo / 100;
    q('#htlos').textContent = '−' + htT(mat); q('#htlop').textContent = `${htT(HT.tien)} còn ${htT(HT.tien - mat)}, tức là lỗ ${HT.lo}%.`;
    q('#htcon').textContent = htT(HT.tien - mat); q('#htmat').style.height = cao * HT.lo / 100 + 'px'; q('#htconc').style.height = cao * (1 - HT.lo / 100) + 'px';
    q('#htlo').setAttribute('aria-valuetext', `Lỗ ${HT.lo}%, mất ${htT(mat)}`); };
  q('#htlo').oninput = e => { HT.lo = +e.target.value; HT.daLo = 1; dat(); htNho.ghi(); }; dat();
}

/* --- 3. thử một ngày --- */
function htB3() {
  return `<h2>Nếu bạn vào ở một ngày bất kỳ</h2><p>Không ai chọn được ngày đẹp. Kéo thanh, chọn ngày, hoặc bốc đại một ngày từ 2023 tới nay. Bạn bắt đầu bằng tiền mặt và chỉ mua các lệnh báo sau ngày đó.</p>
    <div class="htdk"><div class="seg" id="htky" role="group" aria-label="Giữ bao lâu">${HT_KY.map(([t]) => `<button type="button" data-v="${t}">${t} tháng</button>`).join('')}</div>
      <div class="seg" id="htkho" role="group" aria-label="Kịch bản"><button type="button" data-v="1">Kịch bản khó</button><button type="button" data-v="0">Khớp đủ mọi lệnh</button></div></div>
    <p class="htghi" id="htkhog"></p>
    <p class="htkq" id="htkq" aria-live="polite"></p><div id="htve"></div>
    <input type="range" id="htvao" aria-label="Ngày vào">
    <div class="htdk" style="margin-top:4px"><input type="date" id="htng" aria-label="Chọn ngày vào"><button type="button" class="mini2" data-boc="bat">Bốc một ngày</button><button type="button" class="mini2" data-boc="xau">Ngày xui nhất</button><button type="button" class="mini2" data-boc="tot">Ngày may nhất</button></div>
    <div class="htbd"><h2 id="htbt"></h2><p id="htbp"></p><div id="htpb"></div><dl class="htba" id="htba"></dl></div>
    <p class="htghi" style="margin-top:22px">Đây là chạy lại trên dữ liệu cũ, và luật được chỉnh trên chính dữ liệu đó nên kết quả đẹp hơn thực tế. Các ngày vào gần nhau cho kết quả gần giống nhau. Từ 2023 tới nay cũng chưa có cú sập sâu như năm 2022.</p>
    <div class="htnut"><button type="button" class="btn" data-b="3">Xem kết quả của tôi</button><button type="button" class="btn ghost" data-b="1">Quay lại</button></div>`;
}
function htG3(r) {
  const q = s => r.querySelector(s), keo = q('#htvao'), ng = q('#htng'); let B, cho = 0;
  const khung = () => { B = htPhanBo(HT.ky, HT.kho); keo.min = B.i0; keo.max = B.n; ng.min = dates[B.i0]; ng.max = dates[B.n];
    if (HT.vao == null) HT.vao = B.i0 + Math.floor((B.n - B.i0) / 2); HT.vao = Math.max(B.i0, Math.min(B.n, HT.vao));
    for (const [id, v] of [['#htky', HT.ky], ['#htkho', HT.kho]]) q(id).querySelectorAll('button').forEach(b => { const o = +b.dataset.v === v; b.classList.toggle('on', o); b.setAttribute('aria-pressed', o); });
    q('#htkhog').textContent = HT.kho ? 'Kịch bản khó: mua đắt hơn, bán rẻ hơn 0,2% mỗi lần, và hụt một nửa số lệnh ở phiên giá tăng sát trần.' : 'Khớp đủ mọi lệnh: giống số ở trang Hiệu suất. Ngoài đời khó đạt vì nhiều lệnh mua ở giá trần.';
    q('#htbt').textContent = `Gộp cả ${htS(B.n - B.i0 + 1)} ngày vào, giữ ${HT.ky} tháng`;
    q('#htbp').textContent = `Cột càng cao thì mức lãi lỗ đó càng hay gặp. Cột đậm là lượt bạn đang xem.${HT.kho ? ` Mỗi ngày thử ${B.hat} lượt, mỗi lượt hụt những lệnh khác nhau.` : ''}`;
    q('#htba').innerHTML = [['Có lãi', B.tyle === 1 ? 'Mọi ngày, trong 4 năm này' : `${htS(Math.floor(B.tyle * 1000) / 10, 1)}% ${HT.kho ? 'số lượt' : 'số ngày'}`], ['Mức ở giữa', htP(B.giua)], ['Xui nhất', htP(B.xau)]].map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join(''); ve(); };
  const ve = () => { cho = 0; const s = HT.vao, m = htMot(s, HT.ky, HT.kho), vn = benchCurve[s + B.h] / benchCurve[s] - 1; keo.value = s; ng.value = dates[s]; keo.setAttribute('aria-valuetext', htN(s));
    const sau = HT.tien * (1 + m.cuoi), lo = m.day < -HT.lo / 100;
    q('#htkq').innerHTML = `Vào ngày <b>${htN(s)}</b>, sau ${HT.ky} tháng ${htT(HT.tien)} thành <b>${htT(Math.round(sau * 10) / 10 >= 20 ? Math.round(sau) : Math.round(sau * 10) / 10)}</b> (${htP(m.cuoi)}). ${m.day < -.0005 ? `Lúc tệ nhất lỗ ${htS(-m.day * 100, 1)}%${lo ? ', quá mức bạn chịu được' : ''}.` : 'Chưa lúc nào dưới vốn.'}`;
    q('#htve').innerHTML = htDuong(s, B.h, m, vn); q('#htpb').innerHTML = htCot(B, m.cuoi); htNho.ghi(); };
  const hen = () => { if (!cho) cho = requestAnimationFrame(ve); };
  keo.oninput = () => { HT.vao = +keo.value; HT.luot = null; hen(); };
  ng.onchange = () => { if (!ng.value) return; let i = dates.findIndex(d => d >= ng.value); HT.luot = null; HT.vao = Math.max(B.i0, Math.min(B.n, i < 0 ? B.n : i)); hen(); };
  q('#htky').onclick = e => { const b = e.target.closest('button'); if (b) { HT.ky = +b.dataset.v; khung(); } };
  q('#htkho').onclick = e => { const b = e.target.closest('button'); if (b) { HT.kho = +b.dataset.v; khung(); } };
  r.querySelectorAll('[data-boc]').forEach(b => { b.onclick = () => { const k = b.dataset.boc; [HT.vao, HT.luot] = k === 'xau' ? B.oXau : k === 'tot' ? B.oTot : [B.i0 + Math.floor(Math.random() * (B.n - B.i0 + 1)), Math.floor(Math.random() * HT_HAT)]; hen(); }; });
  let rong = innerWidth; const doi = () => { if (!q('#htve') || !r.isConnected) return removeEventListener('resize', doi); if (innerWidth !== rong) { rong = innerWidth; hen(); } }; addEventListener('resize', doi);
  khung();
}
const htRong = () => { const o = document.getElementById('htve'); return Math.max(300, Math.min(1120, o ? o.clientWidth : 800)); };
function htDuong(s, h, m, vnc) {
  const W = htRong(), hep = W < 620, H = hep ? 250 : 330, L = hep ? 6 : 8, R = hep ? 92 : 128, T = 14, Bt = 30, bot = m.duong, vn = []; for (let i = 0; i <= h; i++) vn.push(benchCurve[s + i] / benchCurve[s]);
  const nguong = 1 - HT.lo / 100; let lo = Math.min(nguong, ...bot, ...vn) - .03, hi = Math.max(1.05, ...bot, ...vn) + .01;
  const x = i => L + (W - L - R) * i / h, y = v => T + (H - T - Bt) * (1 - (v - lo) / (hi - lo)), d = a => a.map((v, i) => (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(v).toFixed(1)).join('');
  // nhãn cuối đường: tách nhau ít nhất 34px
  const e = [{ t: 'Theo hệ thống', p: bot[h] - 1, c: 'var(--accent)', y: y(bot[h]) }, { t: 'VN-Index', p: vnc, c: 'var(--text-muted)', y: y(vn[h]) }].sort((a, b) => a.y - b.y);
  if (e[1].y - e[0].y < 38) { const g = (e[0].y + e[1].y) / 2; e[0].y = g - 19; e[1].y = g + 19; } if (e[1].y > H - Bt - 14) { const k = e[1].y - (H - Bt - 14); e[1].y -= k; e[0].y = Math.min(e[0].y, e[1].y - 38); } if (e[0].y < T + 4) { e[0].y = T + 4; e[1].y = Math.max(e[1].y, e[0].y + 38); }
  const yv = y(1), yn = y(nguong);
  return `<svg class="htsvg" viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="Tiền của bạn từ ${htN(s)} tới ${htN(s + h)}: theo hệ thống ${htP(m.cuoi)}, VN-Index ${htP(vnc)}">
    <line x1="${L}" x2="${W - R}" y1="${yv}" y2="${yv}" stroke="var(--line)" stroke-width="1.5"/><line x1="${L}" x2="${W - R}" y1="${yn}" y2="${yn}" stroke="var(--serious)" stroke-width="1.5" stroke-dasharray="5 5"/>
    <path d="${d(vn)}" fill="none" stroke="var(--text-muted)" stroke-width="1.8" opacity=".75"/><path d="${d(bot)}" fill="none" stroke="var(--accent)" stroke-width="3" stroke-linejoin="round"/>
    <text x="${L}" y="${yn + 17}" style="fill:var(--serious)">Mức bạn chịu được: −${HT.lo}%</text>
    ${e.map(o => `<circle cx="${x(h)}" cy="${y((o.t === 'VN-Index' ? vn : bot)[h])}" r="4" fill="${o.c}"/><text x="${W - R + 12}" y="${o.y}" style="fill:${o.c === 'var(--accent)' ? o.c : 'var(--text-secondary)'};font-weight:600">${o.t}</text><text x="${W - R + 12}" y="${o.y + 17}" style="fill:var(--text-primary);font-weight:700">${htP(o.p)}</text>`).join('')}
    <text x="${L}" y="${H - 6}">${htN(s)}</text><text x="${W - R}" y="${H - 6}" text-anchor="end">${htN(s + h)}</text></svg>`;
}
function htCot(B, chon) {
  const W = htRong(), hep = W < 620, H = 190, Bt = 30, T = 22, rg = B.tot - B.xau, bc = [.01, .02, .025, .05, .1, .2].find(x => rg / x <= (hep ? 18 : 30)) || .25, a = Math.floor(B.xau / bc + 1e-9), z = Math.floor(B.tot / bc + 1e-9), c = Array(z - a + 1).fill(0);
  B.lai.forEach(v => c[Math.floor(v / bc + 1e-9) - a]++); const mx = Math.max(...c), w = W / c.length, k = Math.floor(chon / bc + 1e-9) - a, y = n => (H - T - Bt) * n / mx;
  const x0 = -a * w, nhan = [0, c.length].map(i => (i + a) * bc);
  return `<svg class="htsvg" viewBox="0 0 ${W} ${H}" height="${H}" role="img" aria-label="Phân bố kết quả: ${htS(B.tyle * 100, 1)}% số lượt có lãi, giữa ${htP(B.giua)}, xui nhất ${htP(B.xau)}">
    ${c.map((n, i) => n ? `<rect x="${(i * w + 1.5).toFixed(1)}" width="${(w - 3).toFixed(1)}" y="${(H - Bt - Math.max(2, y(n))).toFixed(1)}" height="${Math.max(2, y(n)).toFixed(1)}" rx="2" fill="${i + a < 0 ? 'var(--serious)' : 'var(--accent)'}" opacity="${i === k ? 1 : .32}"><title>${htP((i + a) * bc, 0)} tới ${htP((i + a + 1) * bc, 0)}: ${n} lượt</title></rect>` : '').join('')}
    <line x1="0" x2="${W}" y1="${H - Bt}" y2="${H - Bt}" stroke="var(--line)"/>${a < 0 ? `<line x1="${x0}" x2="${x0}" y1="${T - 6}" y2="${H - Bt + 5}" stroke="var(--text-secondary)" stroke-width="1.5"/><text x="${Math.max(x0, 24)}" y="${H - 8}" text-anchor="middle">Hoà vốn</text>` : `<text x="0" y="${H - 8}">${htP(nhan[0], 0)}</text>`}
    <text x="${Math.max(30, Math.min(W - 30, (k + .5) * w))}" y="13" text-anchor="middle" style="fill:var(--text-primary);font-weight:700">${htP(chon)}</text><text x="${W}" y="${H - 8}" text-anchor="end">${htP(nhan[1], 0)}</text></svg>`;
}

/* --- 4. kết quả --- */
const HT_CHU = {
  hop: ['Hợp với cách bạn đầu tư', 'Hợp nghĩa là bạn theo được luật, không có nghĩa là chắc lãi.'],
  can: ['Có thể hợp, nhưng xem lại mấy chỗ này', 'Nói chuyện với Sơn trước khi bỏ tiền vào.'],
  chua: ['Lúc này chưa hợp', 'Đừng mua theo chuông bằng khoản tiền này. Xem lý do bên dưới.'],
};
function htB4() {
  const X = htXet(), N = htNav(), R = D.regime || [], L = R[R.length - 1] || {}, den = L.light || 'DO', tien = p => htT(Math.round(HT.tien * p) / 100), pc = p => htS(p, p % 1 ? 1 : 0) + '%';
  const li = (a, k) => a.map(([t, m]) => `<li class="${k}"><svg viewBox="0 0 24 24" aria-hidden="true">${HT_IC[k]}</svg><span><b>${t}</b>${m}</span></li>`).join('');
  const nth = cpV('nth_mul', null);
  return `<h1>${HT_CHU[X.muc][0]}</h1><p>${HT_CHU[X.muc][1]}</p><ul class="htly">${li(X.chan, 'k')}${li(X.can, 'c')}${li(X.ok, 'o')}</ul>
    <div class="htnav"><h2>% NAV khuyến nghị cho mỗi lệnh</h2><p>${X.muc === 'chua' ? 'Đây là mức hệ thống đang dùng, để bạn tham khảo. Bạn chưa nên áp dụng lúc này.' : htCauDen(N)}</p>
      <div class="htden"><table class="htbang"><tbody>${['XANH', 'VANG', 'CAM', 'DO'].map(k => `<tr class="${k === den ? 'nay' : ''}"><td><i style="background:var(${LIGHTVAR[k]})"></i>Đèn ${LIGHTNAME[k]}${k === den ? ' (hiện tại)' : ''}</td><td>${pc(N[k])}</td><td>${tien(N[k])}</td></tr>`).join('')}
        <tr><td>Mã bật lại sau cú rơi mạnh<small>Mọi màu đèn</small></td><td>${pc(N.V)}</td><td>${tien(N.V)}</td></tr></tbody></table>
        <div class="htnay"><div class="htso">${pc(N[den])}</div><p>tài khoản cho một lệnh mới, khoảng <b>${tien(N[den])}</b>. Đèn đang ${LIGHTNAME[den]}${L.date ? `, phiên ${L.date.split('-').reverse().join('/')}` : ''}.</p></div></div>
      <p class="htghi" style="margin-top:14px">${nth ? `Đang giữ từ ${nth[0]} mã thì lệnh sau còn một nửa. ` : ''}Nền giá rất chặt thì có thể lớn hơn một chút, mã có cờ rủi ro thì nhỏ hơn. Mỗi lần chuông kêu đều ghi sẵn % của lệnh đó, cứ theo số trên chuông.</p></div>
    <div class="htnut">${X.muc === 'hop' ? '<button type="button" class="btn" data-di="chuong">Bật chuông báo</button>' : HT.muc === 'tich' ? '<button type="button" class="btn" data-di="bieudo">Xem giá trị hợp lý từng mã</button>' : ''}<button type="button" class="btn${X.muc === 'hop' || HT.muc === 'tich' ? ' ghost' : ''}" id="htchep">Chép câu trả lời để gửi Sơn</button><a class="btn ghost" href="https://zalo.me/${esc(LIENHE.zalo)}" target="_blank" rel="noopener">Mở Zalo Nguyễn Sơn</a><button type="button" class="btn ghost" data-b="0">Sửa câu trả lời</button></div><p class="htthieu" id="htbao" role="status" style="margin-top:10px"></p>
    <div class="htluu"><p>Nội dung để tham khảo, không phải cam kết lợi nhuận. Kết quả chạy lại không bảo đảm tương lai. Bạn tự quyết định với tiền của mình.</p></div>`;
}
function htTomTat() {
  const X = htXet(), t = k => { const h = HT_HOI.find(x => x[0] === k); return (h[2].find(o => o[0] === HT[k]) || [])[1]; };
  return [`Chào Sơn, mình vừa làm phần "Có hợp với bạn?" trên web.`, `- Số tiền: ${htT(HT.tien)}`, `- Để được: ${t('lau')}`, `- Tiền vay: ${t('vay')}`, `- Mục đích: ${t('muc')}`, `- Đặt lệnh trong phiên: ${t('dat')}`, `- Chịu lỗ tối đa: ${HT.lo}% (${htT(HT.tien * HT.lo / 100)})`, HT.cam.trim() ? `- Đang cầm: ${HT.cam.trim()}` : '', `- Web trả lời: ${HT_CHU[X.muc][0]}`].filter(Boolean).join('\n');
}
function htG4(r) {
  r.querySelector('#htchep').onclick = async () => {
    const s = htTomTat(), bao = r.querySelector('#htbao'); let ok = false;
    try { await navigator.clipboard.writeText(s); ok = true; } catch (e) { const a = document.createElement('textarea'); a.value = s; a.style.cssText = 'position:fixed;opacity:0'; document.body.append(a); a.select(); try { ok = document.execCommand('copy'); } catch (e2) { /* trình duyệt chặn */ } a.remove(); }
    bao.textContent = ok ? 'Đã chép. Mở Zalo rồi dán vào là xong.' : 'Máy không cho chép tự động. Bạn chụp màn hình trang này gửi Sơn nhé.';
  };
}
