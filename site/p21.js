/* ============================================================================
   LỆNH BÁN — VIỆC TỪNG MÃ ĐANG CẦM (03/10/2026, anh Sơn)
   Mỗi tối máy chủ tính sẵn cho phiên tới (exit_rules.ke_hoach_ban, đúng luật thoát
   của hệ thống): giá ĐÓNG CỬA bao nhiêu thì BÁN HẾT ATC. Trong phiên trang so giá
   real-time VPS (15 giây/lần) với ngưỡng đó; giá xuống dưới ngưỡng thì kêu chuông.
   Mã trong Sổ tay của anh Sơn chỉ hiện ở trang quản trị.
   ========================================================================== */
const LB = { keu: new Set() };

function phienKeTiep(d) {               // ngày làm việc kế tiếp sau d (bỏ T7, CN)
  const t = new Date(d + 'T00:00:00Z');
  do { t.setUTCDate(t.getUTCDate() + 1); } while (t.getUTCDay() === 0 || t.getUTCDay() === 6 || (D.nghi || []).includes(t.toISOString().slice(0, 10)));
  return t.toISOString().slice(0, 10);
}

/* ngày không hưởng quyền: giá vốn, ngưỡng và các mốc của tối qua về thang giá hôm nay (cùng phép với live_scan.quy_doi_quyen) */
function quyDoi(k) {
  const q = heSoQuyen(k.sym); if (q === 1) return {};
  const n = v => v == null ? v : v * q, m = {};
  Object.keys(k.moc || {}).forEach(a => { m[a] = n(k.moc[a]); });
  return { nguong: n(k.nguong), gia_von: n(k.gia_von), moc: m };
}
function dongKeHoach() {
  const out = [], co = new Set();
  const them = (k, nguon, sh) => { if (!k || co.has(nguon + k.sym)) return; co.add(nguon + k.sym); out.push(Object.assign({ nguon, sh }, k, quyDoi(k))); };
  (((D.book || {}).positions) || []).forEach(p => them(p.ke_hoach, 'he', p.shares));
  (D.open_positions || []).forEach(p => them(p.ke_hoach, 'he', p.shares));
  if (typeof laQuanTri === 'function' && laQuanTri()) (D.ke_hoach_so_tay || []).forEach(k => them(k, 'sotay', k.sh));
  // mã sổ giao dịch thực tế mà sổ hệ thống không có: lấy dòng luật thoát của máy chủ
  const coMa = new Set(out.map(x => x.sym));
  // 25/11/2026 (lỗi TCH): trước đây giá vốn = null, ngưỡng = null, lãi = số máy chủ (chưa trừ phí bán, trễ tới
  // 5 phút) -> trang ghi "GIỮ +2,2%" trong khi giá 12,85 đã thủng sàn. Nay: giá vốn lấy từ sổ (cost_px, đã gồm
  // phí mua), ngưỡng = giá đóng cửa cao nhất mà luật thoát bật (máy chủ tính bằng exit_rules.ke_hoach_ban,
  // cùng hàm với sổ hệ thống), và so ngưỡng với giá real-time 15 giây/lần như sổ hệ thống.
  const F = (typeof pfData === 'function') ? pfData() : null;
  const vonSo = {}; ((F && F.open) || []).forEach(p => { if (p.cost_px) vonSo[p.sym] = p.cost_px / 1000; });
  (((typeof LIVE !== 'undefined' && LIVE.server) || {}).exits || []).forEach(x => {
    if (coMa.has(x.sym) || daChotSo(x.sym)) return;
    const coNg = x.nguong != null && x.sellable !== false;
    out.push({ sym: x.sym, nguon: 'so', server: x, gia_von: x.cost_px || vonSo[x.sym] || null,
               viec: coNg ? 'NGUONG' : (x.exit_reason ? 'BAN' : 'GIU'), sh: x.sh,
               ly_do: x.exit_reason || x.pending_exit || (coNg ? (x.ly_do_nguong || 'luật thoát của sổ') : null),
               nguong: coNg ? x.nguong : null, peak: x.peak_gain, moc: {} });
  });
  return out;
}

function trangThaiBan(k) {
  const p = giaMoiNhat(k.sym);
  const t = (typeof gioVN === 'function') ? gioVN() : new Date();
  const ph = t.getHours() * 60 + t.getMinutes();
  const mo = (typeof phienMo === 'function') && phienMo();
  const atc = mo && ph >= 14 * 60 + 15;
  const so = v => v == null ? '—' : (+v).toFixed(2).replace('.', ',');
  const ly = k.ly_do ? String(k.ly_do) : '';
  let viec, mau = '--text-muted', duoi = false;
  if (k.viec === 'BAN') {
    viec = `BÁN HẾT ATC${ly ? ' — ' + ly : ''}`; mau = '--critical'; duoi = true;
  } else if (k.viec === 'CHUA_BAN_DUOC') {
    viec = `GIỮ — chưa bán được (bán được từ phiên thứ ${k.sell_from} sau ngày mua)${ly ? ' · ' + ly : ''}`;
  } else if (k.viec === 'NGUONG' && k.nguong != null) {
    duoi = p != null && p <= k.nguong;
    if (duoi) {
      viec = atc ? `BÁN HẾT ATC NGAY — giá ${so(p)} dưới ngưỡng ${so(k.nguong)} (${ly})`
                 : `⚠ GIÁ ĐANG DƯỚI NGƯỠNG — đóng cửa ≤ ${so(k.nguong)} thì BÁN HẾT ATC (${ly})`;
      mau = '--critical';
    } else {
      const cach = p ? (k.nguong / p - 1) * 100 : null;
      const sat = cach != null && cach > -2;     // 25/11/2026: cách ngưỡng ≤ 2% -> ATC có thể đẩy thủng
      viec = `${sat ? '⚠ SÁT NGƯỠNG — ' : 'GIỮ — '}đóng cửa ≤ ${so(k.nguong)} thì BÁN HẾT ATC${cach != null ? ` (cách ${cach.toFixed(1).replace('.', ',')}%)` : ''} · ${ly}`;
      mau = sat ? '--critical' : cach != null && cach > -3 ? '--warn' : '--text-secondary';
      if (sat && atc) duoi = true;               // từ 14h15: sát ngưỡng cũng kêu chuông
    }
  } else if (k.server) {
    viec = k.server.action || 'GIỮ'; mau = k.server.exit_reason ? '--critical' : '--text-secondary';
    duoi = !!k.server.exit_reason;
  } else viec = 'GIỮ';
  const von = k.gia_von;
  const lai = (p != null && von) ? (p * (1 - (typeof PHI_BAN !== 'undefined' ? PHI_BAN : 0.0025)) / von - 1) * 100 : (k.server ? k.server.gain : null);
  return { p, lai, viec, mau, duoi };
}

function bangLenhBan() {
  const ds = dongKeHoach();
  const phien = D.asof ? phienKeTiep(D.asof) : '';
  const so = v => v == null ? '—' : (+v).toFixed(2).replace('.', ',');
  const pc = v => v == null ? '—' : (v >= 0 ? '+' : '') + (+v).toFixed(1).replace('.', ',') + '%';
  if (!ds.length) return `<h2>🔻 Lệnh bán${phien ? ' — phiên ' + ddmm(phien) : ''}</h2>
    <div class="card"><p style="margin:0">Không cầm mã nào — không có lệnh bán.</p></div>`;
  const rows = ds.map(k => Object.assign({ k }, trangThaiBan(k)))
    .sort((a, b) => (b.duoi - a.duoi) || String(a.k.sym).localeCompare(b.k.sym));
  const nhan = { he: 'Hệ thống', so: 'Sổ thực tế', sotay: 'Sổ tay' };
  const moc = m => {
    const a = [];
    if (m.khoa_lai != null) a.push(`khoá lãi ${so(m.khoa_lai)}`);
    if (m.momentum != null) a.push(`cần lãi 1%: ${so(m.momentum)}`);
    if (m.cat_lo != null) a.push(`cắt lỗ ${so(m.cat_lo)}`);
    if (m.ma10 != null) a.push(`TB10 ${so(m.ma10)}`);
    if (m.ma30 != null) a.push(`TB30 ${so(m.ma30)}`);
    return a.join(' · ');
  };
  return `<h2>🔻 Lệnh bán — phiên ${ddmm(phien)}</h2>
    <div class="card tblwrap lban"><table class="the"><thead><tr>
      <th>Mã</th><th class="r">Giá vốn</th><th class="r">Giá hiện tại</th><th class="r" title="Tiền thực nhận nếu bán ở giá hiện tại: đã trừ phí mua, phí bán và thuế">Lãi thực nhận</th>
      <th class="r" title="Lãi cao nhất theo giá đóng cửa, theo công thức của luật khoá lãi (chưa trừ phí bán)">Đỉnh lãi (theo luật)</th><th class="r">Ngưỡng bán</th><th>Việc hôm nay</th></tr></thead><tbody>
      ${rows.map(x => `<tr class="${x.duoi ? 'lbdo' : ''}">
        <td class="sym">${esc(x.k.sym)}<div class="lbn ${x.k.nguon}">${nhan[x.k.nguon] || ''}</div></td>
        <td class="r" data-l="Giá vốn">${so(x.k.gia_von)}</td>
        <td class="r" data-l="Giá hiện tại"><b>${so(x.p)}</b></td>
        <td class="r o-chinh ${x.lai == null ? '' : x.lai >= 0 ? 'pos' : 'neg'}">${pc(x.lai)}</td>
        <td class="r" data-l="Đỉnh lãi">${x.k.peak != null ? pc(x.k.peak) : '—'}</td>
        <td class="r" data-l="Ngưỡng bán"><b>${x.k.nguong != null ? '≤ ' + so(x.k.nguong) : (x.k.viec === 'BAN' ? 'mọi giá' : '—')}</b></td>
        <td class="o-dai" style="white-space:normal;min-width:280px"><div style="color:var(${x.mau});font-weight:650">${esc(x.viec)}</div>
          ${x.k.moc && moc(x.k.moc) ? `<div class="muted" style="font-size:12px">${moc(x.k.moc)}</div>` : ''}</td></tr>`).join('')}
    </tbody></table></div>`;
}

/* chuông: giá real-time xuống dưới ngưỡng (hoặc mã phải bán hôm nay) -> kêu một lần mỗi mã mỗi phiên */
function kiemTraNguongBan() {
  if (typeof phienMo !== 'function' || !phienMo() || typeof reoChuong !== 'function') return;
  const hom = (typeof gioVN === 'function' ? gioVN() : new Date()).toISOString().slice(0, 10);
  const moi = [];
  dongKeHoach().forEach(k => {
    // 25/11/2026: sổ thực tế cũng kêu ở trình duyệt (trước đây bỏ qua, trông vào máy chủ 5 phút/lần)
    const s = trangThaiBan(k);
    const key = 'LB:' + k.nguon + ':' + k.sym + ':' + hom + ':' + (/SÁT NGƯỠNG/.test(s.viec) ? 'S' : 'B');   // sát rồi thủng: kêu lại
    if (s.duoi && !LB.keu.has(key)) { LB.keu.add(key); moi.push({ sym: k.sym, price: s.p == null ? '' : s.p.toFixed(2), viec: s.viec }); }
  });
  if (moi.length) reoChuong(moi, 'ban');
}
setInterval(kiemTraNguongBan, 15000);

/* ============================================================================
   CHUÔNG LỆNH NHỒI (13/11/2026, anh Sơn: "lệnh nhồi cũng báo đi")
   Chép đúng nhoi_live.xet (Python, live_scan dùng chung) — tests/test_nhoi_live.py phát lại lịch sử.
   Luật = engine2 lớp 9: phiên 4–7 sau ngày mua · lãi ≥ 10% (giá vốn gồm phí mua) · giá ≥ 99,9% đỉnh
   10 phiên (gồm đỉnh trong phiên) · đèn Xanh · 1 lần · không nhồi cửa V / lệnh dò trượt / đã bán một phần
   · thêm 50% số cổ đang cầm (lô 100) · sau nhồi ≤ 50% NAV một mã, đủ tiền mặt.
   Kêu từ giờ chốt (14h10, R58) tới 14h45 để kịp đặt ATC. Bộ máy tối xét lại bằng giá đóng cửa và đèn của chính phiên đó.
   ========================================================================== */
const NHOI = { keu: new Set() };
function nhoiXet(vt, g, cao, h9, den, nav, cash) {
  const L = Object.assign({ pyr_gain: 0.10, pyr_win: [4, 7], pyr_frac: 0.5, pyr_near: 0.999, pyr_lights: ['XANH'] },
                          (D.nhoi || {}).luat || {});
  const ly = [];
  if (vt.pyr) ly.push('đã nhồi');
  if (vt.door === 'V') ly.push('cửa V');
  if (vt.probe_fail) ly.push('lệnh dò trượt');
  if (vt.part) ly.push('đã bán một phần');
  const h = vt.held_next;
  if (h == null || h < L.pyr_win[0] || h > L.pyr_win[1]) ly.push('ngoài phiên 4–7');
  if (!L.pyr_lights.includes(den)) ly.push('đèn chưa Xanh');
  const canLai = (vt.last_raw > 0 && vt.gain_last != null) ? vt.last_raw * (1 + L.pyr_gain) / (1 + vt.gain_last) : null;
  const dinh = Math.max(+h9 || 0, +cao || 0, +g || 0);
  const canDinh = dinh > 0 ? L.pyr_near * dinh : null;
  if (canLai == null || !g) ly.push('thiếu giá');
  else { if (g < canLai - 1e-6) ly.push('lãi chưa đủ 10%'); if (canDinh != null && g < canDinh - 1e-6) ly.push('chưa sát đỉnh 10 phiên'); }
  const them = Math.floor(((vt.sh || 0) * L.pyr_frac) / 100) * 100;
  let pct = null, tien = null;
  if (g && them >= 100 && nav) {
    const mp = cpV('max_pos', 0.5);
    if (((vt.sh || 0) + them) * g > nav * mp) ly.push('vượt trần một mã');
    if (cash != null && them * g * (1 + PHI_MUA) > cash) ly.push('không đủ tiền mặt');
    tien = them * g; pct = tien / nav * 100;
  } else if (them < 100) ly.push('dưới 100 cổ');
  return { ok: !ly.length, ly, canLai, canDinh, them, pct, tien };
}
function dongNhoi() {
  const N = D.nhoi || {}, out = [];
  if (!N.bat) return out;
  const F = pfData();
  ((F && F.open) || []).forEach(p => {
    if (p.last_done !== N.asof || !p.sh) return;
    out.push({ nguon: 'so', nav: F.nav, cash: F.cash, vt: { sym: p.sym, held_next: (+p.held || 0) + 1,
      gain_last: p.gain != null ? p.gain / 100 : null, last_raw: (+p.last || 0) * 1000, sh: +p.sh,
      pyr: !!p.pyr, door: p.door || null, probe_fail: !!p.probe_fail, part: !!p.part } });
  });
  const co = new Set(out.map(x => x.vt.sym)), B = D.book || {};
  (N.he_thong || []).forEach(v => { if (!co.has(v.sym)) out.push({ nguon: 'he', nav: B.nav && B.nav * heSoKH(), cash: B.cash != null ? B.cash * heSoKH() : null,
    vt: Object.assign({}, v, { sh: heSoKH() === 1 ? v.sh : Math.max(100, Math.round((v.sh || 0) * heSoKH() / 100) * 100) }) }); });
  return out;
}
/* NAV và tiền mặt lúc này (01/01/2027, ca GAS 06/01/2026): bộ máy xét trần 50% NAV bằng NAV của chính phiên đó,
   và lệnh mua mới trong phiên được dùng tiền trước lệnh nhồi. */
function navHomNay(x) {
  const F = pfData(), rt = NSI.rt || {}; let nav = x.nav, cash = x.cash;
  if (x.nguon === 'so' && F && nav) ((F.open) || []).forEach(p => { const r = rt[p.sym]; if (r && r.price && r.ref && p.last && p.sh) nav += p.sh * p.last * 1000 * (r.price / r.ref - 1); });
  const sv = (typeof LIVE !== 'undefined' && LIVE.server && !LIVE.stale) ? LIVE.server : null;
  if (cash != null && nav && sv && sv.session > (D.asof || '')) cash += (x.nav || 0) * (+sv.ban_nay || 0) - nav * (+sv.mua_nay || 0);
  return { nav, cash };
}
function denNhoi() {
  const sv = (typeof LIVE !== 'undefined' && LIVE.server && !LIVE.stale) ? LIVE.server : null;
  const tt = (sv && sv.session > (D.asof || '') && sv.den_tam_tinh) ? sv.den_tam_tinh.light : null;
  return tt || ((D.regime && D.regime.length) ? D.regime[D.regime.length - 1].light : null);
}
function kiemTraNhoi() {
  if (typeof phienMo !== 'function' || !phienMo() || typeof reoChuong !== 'function') return;
  const t = gioVN(), ph = t.getHours() * 60 + t.getMinutes();
  const gc = +cpV('chot_phut', 1410);      // cùng giờ chốt với máy chủ
  if (ph < Math.floor(gc / 100) * 60 + gc % 100 || ph > 14 * 60 + 45) return;
  const hom = t.toISOString().slice(0, 10), den = denNhoi(), moi = [];
  dongNhoi().forEach(x => {
    const r = (NSI.rt || {})[x.vt.sym]; if (!r || !r.price) return;
    const h9 = (((D.nhoi || {}).gia || {})[x.vt.sym] || {}).h9;
    const hq = heSoQuyen(x.vt.sym), nn = navHomNay(x), k = nhoiXet(Object.assign({}, x.vt, { last_raw: x.vt.last_raw * hq, sh: Math.floor((x.vt.sh || 0) / hq) }), r.price, r.hi, h9 && h9 * hq, den, nn.nav, nn.cash);
    const key = 'NH:' + x.vt.sym + ':' + hom;
    if (k.ok && !NHOI.keu.has(key)) {
      NHOI.keu.add(key);
      moi.push({ sym: x.vt.sym, price: (r.price / 1000).toFixed(2),
        viec: `MUA THÊM ATC ${k.them.toLocaleString('vi-VN')} cổ ≈ ${dec(k.pct, 1)}% NAV${k.tien ? ' ≈ ' + vnd(k.tien) : ''} — phiên thứ ${x.vt.held_next}, lãi ≥ 10%, sát đỉnh 10 phiên, đèn Xanh` });
    }
  });
  if (moi.length) reoChuong(moi, 'nhoi');
}
setInterval(kiemTraNhoi, 15000);
