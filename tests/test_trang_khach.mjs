// Trang Bắt đầu + phần che tên mã với khách (24/12/2026): chỉ là lớp hiển thị, không được đụng luật hay chuông.
import { readFileSync } from 'node:fs'; import assert from 'node:assert';
const p = f => readFileSync(new URL('../site/' + f, import.meta.url), 'utf8'), s = p('p28.js');
assert(!/LIVE\.data\s*=(?!=)|D\.\w+\s*=(?!=)|RTV\./.test(s), 'p28 không được ghi vào dữ liệu tín hiệu hay cài đặt chuông');
assert(/laQuanTri\(\)/.test(s), 'trang quản trị không bao giờ bị che');
assert(/\['batdau','Bắt đầu', pageBatDau\]/.test(p('p3.js')) && /const HOME = 'hieusuat'/.test(p('p3.js')));
const g = readFileSync(new URL('../site_ghep.py', import.meta.url), 'utf8');
assert(g.indexOf("'p28.js'") > g.indexOf("'p27.js'") && g.indexOf("'p28.js'") < g.indexOf("'p7.js'"), 'p28 phải nạp trước p7');
assert(/_khachXem\(\)\) return MA_QUEN/.test(p('p27.js')), 'dải mã cạnh ô tìm không lộ mã đang chờ mua cho khách');
assert(/KHOA_KHACH = false/.test(s), 'web đang mở free: không che gì với khách');
assert(/laKhach\(\) \|\| document/.test(s) && /sdt: +'0559 562 157'/.test(p('part2.js')) && !/\.cbar\{display:none\} /.test(p('part1.html').split('@media')[0]), 'thanh liên hệ phải hiện');
// Khách quay lại: mã xem lần trước chỉ được mở SAU khi nạp hết script, nếu không cả trang trắng (24/12/2026).
assert(/if \(init && L\[init\] && !hep\(\)\) setTimeout\(/.test(p('p10.js')), 'mở lại mã cũ phải nằm trong setTimeout');
// Bản gọn (24/12/2026): chỉ ẩn với khách, trang quản trị giữ đủ; hoãn vẽ lại lúc cuộn không được chạm phần tính tín hiệu hay chuông.
assert(/const GON = !laQuanTri\(\)/.test(p('part2.js')) && /body\.gon \.chiqt\{display:none!important\}/.test(p('part1.html')), 'chiqt chỉ ẩn dưới body.gon');
for (const [f, m] of [['p9.js', 'id="lenhthat"'], ['p12.js', 'Nhật ký sổ giao dịch thực tế'], ['p8.js', 'Nhật ký thay đổi']]) assert(p(f).includes(m) && p(f).includes('class="chiqt"'), f + ': bảng vẫn phải còn cho quản trị');
assert(!/LIVE\.data\s*=(?!=)|D\.\w+\s*=(?!=)|RTV\./.test(p('p29.js')), 'p29 chỉ là giao diện');
// p30 (hiệu ứng, 01/01/2027): chỉ hiển thị, nạp trước p7, và KHÔNG được sửa chữ của con số thật
assert(g.indexOf("'p30.js'") > g.indexOf("'p27.js'") && g.indexOf("'p30.js'") < g.indexOf("'p7.js'"), 'p30 phải nạp sau p27, trước p7');
assert(!/LIVE\.\w+\s*=(?!=)|D\.\w+\s*=(?!=)|RTV\.|\bb\.(textContent|innerHTML)\s*=(?!=)/.test(p('p30.js')) && /prefers-reduced-motion/.test(p('p30.js')) && /itChuyenDong/.test(p('p30.js')), 'p30 chỉ là giao diện');
const vl = p('p11.js'), hv = vl.slice(vl.indexOf('function veLaiTrang('), vl.indexOf('\n}\n', vl.indexOf('function veLaiTrang(')));
assert(hv.includes('veLaiTrang.cuon') && !/reoChuong|tinhLai|bao\(/.test(hv), 'hoãn vẽ trang tách khỏi chuông');
// 7 MB dữ liệu nằm lại trong trang làm Chrome đứng hình 12–14 giây khi có tiện ích đọc trang (đo 24/12/2026)
assert(/getElementById\('DATA'\)\.textContent = ''/.test(p('part2.js')), 'đọc DATA xong phải bỏ khỏi trang');
console.log('OK trang khách');
