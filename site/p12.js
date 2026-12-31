/* ============================================================================
   MÔ HÌNH DỮ LIỆU CHUNG — mọi trang đọc từ đây, không trang nào tự bịa số.

   Có ĐÚNG BA nguồn nói về "hệ thống đang nắm giữ cái gì":

     1. portfolio.json  — máy chủ tự ghi. Hệ ra tín hiệu MUA là vào sổ, bộ thoát
                          tự bán. Không ai sửa được.
     2. manual.json     — anh Sơn nhập tay ở trang "Sổ tay của tôi" rồi đăng lên.
                          Lệnh anh vào chảy thẳng vào danh mục; mã anh theo dõi
                          chảy vào phần ghim thủ công của Watchlist.
     3. ghim.txt        — danh sách ghim trong repo private, vào qua watchlist.

   Ba nguồn gộp lại thành MỘT danh mục duy nhất mà khách hàng nhìn thấy, mỗi
   dòng có nhãn nguồn. Không có chuyện trang này thấy khác trang kia.

   Thứ tự dự phòng khi thiếu file (mở bằng file:// trên máy chẳng hạn):
        file tải về  ->  ảnh chụp nhúng sẵn trong trang  ->  bản nháp trong máy
   ========================================================================== */
const NSI = {
  pf: null,        // portfolio.json  (máy chủ ghi)
  manual: null,    // manual.json     (anh Sơn đăng)
  cfg: null,       // config.json     (địa chỉ cầu nối real-time, tên repo)
  rt: null,        // giá real-time vừa lấy về qua cầu nối
  rtAt: null,
};

/* trang có đang chạy trên máy chủ thật không (mở bằng file:// thì không) */
function LIVEOK() { return location.protocol === 'http:' || location.protocol === 'https:'; }

/* Tỷ trọng LÚC VÀO / LÚC NHỒI (trên NAV cùng phiên, sau khi khớp). Chỉ ghi nhận —
   luật nhồi PROD (pyr_caps=False) chỉ xét trần mã 50% + tiền mặt, không xét trần ngành 30%. */
function tyTrongVao(p) {
  const f = x => (Math.round(x * 10) / 10).toString().replace('.', ',') + '%';
  const a = [];
  if (p.x0) a.push(`vào ${f(p.x0.pos_pct)} · ngành ${f(p.x0.sector_pct)}`);
  if (p.xp) a.push(`nhồi → ${f(p.xp.pos_pct)} · ngành ${f(p.xp.sector_pct)}${p.xp.sector_pct > 30.5 ? ' (vượt 30%)' : ''}`);
  return a.length ? `<div class="muted" style="font-size:11.5px;white-space:nowrap">${a.join('<br>')}</div>` : '';
}

/* ĐIỀU KIỆN 9 CỦA PHIÊN MUA — số dòng tiền có vào tối ngày mua (bản dựng ~19h30).
   Đạt → giữ lệnh dò như lệnh thường. Trượt → bán TOÀN BỘ lúc ATC phiên bán được đầu tiên (T+3). */
function oDK9(p) {
  if (p.nguon === 'tay' || p.nguon === 'nhap') return '<span class="muted">—</span>';
  const so = x => String(x).replace('.', ',');
  const f = x => x == null ? '' : ' ' + so((Math.round(x * 100) / 100).toFixed(2));
  const nguong = so(p.ordimb_min || cpV('ordimb_min', 1.4));
  const SF = cpV('sell_from', 3), giu = p.held;
  const pill = (txt, v) => `<span class="vclpill" style="color:var(${v});border-color:color-mix(in srgb,var(${v}) 45%,transparent);font-weight:700">${txt}</span>`;
  // CUA V (R50, 11/11/2026): mua thang, khong qua lenh do -> khong co Dieu kien 9
  if (p.door === 'V' || p.cond9 === 'CUA_V') return pill('CỬA V', '--good') + '<div class="muted" style="font-size:11.5px">mua thẳng · không qua lệnh dò</div>';
  if (p.cond9 === 'DAT') return pill('✓ ĐẠT', '--good') + `<div class="muted" style="font-size:11.5px">OrdImb${f(p.ordimb)} ≥ ${nguong} · giữ</div>`;
  if (p.cond9 === 'TRUOT') {
    const con = giu == null ? null : SF - giu;
    const ngay = (p.earliest_sell && /^\d{4}-/.test(p.earliest_sell)) ? ' (' + ddmm(p.earliest_sell) + ')' : '';
    const khi = (con != null && con > 0) ? `bán 100% ATC T+${SF}${ngay} · còn ${con} phiên` : 'BÁN 100% ATC HÔM NAY';
    return pill('✗ TRƯỢT', '--critical') + `<div style="font-size:11.5px;color:var(--critical);font-weight:600;white-space:normal;max-width:220px">OrdImb${f(p.ordimb)} &lt; ${nguong} → ${khi}</div>`;
  }
  if (giu === 0) return pill('… CHỜ SỐ', '--text-muted') + '<div class="muted" style="font-size:11.5px">ĐK9 có vào tối nay (~19h30)</div>';
  return pill('? CHƯA CÓ SỐ', '--warn') + '<div class="muted" style="font-size:11.5px">thiếu dữ liệu dòng tiền phiên mua</div>';
}

/* BÁN BAO NHIÊU — theo đúng luật đang nổ (100% vị thế; 1/3 chỉ còn nếu bật lại luật Đèn Cam — đã bỏ 30/09) + các lần đã bán trước đó. */
function oBanBaoNhieu(p, v) {
  const pct = x => (Math.round(x * 10) / 10).toString().replace('.', ',') + '%';
  const nav = p.navGoc, a = [];
  const phan = v && v.phan != null ? v.phan : null;
  if (v && phan != null && (v.m === 'thoat' || v.m === 'ha') && p.sh) {
    const sh = phan < 1 ? Math.floor(p.sh * phan / 100) * 100 : p.sh;
    const tien = p.last ? sh * p.last * 1000 : null;
    const se = v.t === 'TRƯỢT ĐK9';   // chưa tới T+3: đây là lệnh ĐÃ LÊN LỊCH, chưa bán được hôm nay
    a.push(`<b style="color:var(--critical)">${se ? `Sẽ bán ${phan < 1 ? '1/3' : '100%'} vị thế ở T+${cpV('sell_from', 3)}` : `Bán ${phan < 1 ? '1/3' : '100%'} vị thế`}</b>`);
    a.push(`${num(sh)} cp${tien && nav ? ' ≈ ' + pct(100 * tien / nav) + ' NAV' : ''}`);
    if (phan < 1) a.push(`<span class="muted">còn giữ ${num(p.sh - sh)} cp</span>`);
  } else if (v && v.t === 'KHOÁ LÃI ĐÃ THỦNG' && p.sh) {
    a.push(`<b style="color:var(--serious)">Sẽ bán 100% ở T+${cpV('sell_from', 3)} nếu vẫn dưới sàn</b>`, `${num(p.sh)} cp`);
  } else if (p.sh) {
    a.push('<span class="muted">Chưa bán</span>');
  }
  (p.daBan || []).filter(t => t.frac != null && t.frac < 1).forEach(t => {
    a.push(`<span style="color:var(--serious)">Đã bán ${t.frac < 0.5 ? '1/3' : pct(100 * t.frac)} ngày ${ddmm(t.date)}${t.sh ? ' (' + num(t.sh) + ' cp' + (t.pct_nav != null ? ' ≈ ' + pct(t.pct_nav) + ' NAV' : '') + ')' : ''} — ${esc(String(t.reason || '').split(' — ')[0])}</span>`);
  });
  return a.length ? `<div style="font-size:12px;line-height:1.35;white-space:normal;min-width:180px;max-width:250px">${a.join('<br>')}</div>` : '—';
}

/* Tệp máy chủ (portfolio.json / live.json) mang prod_config_hash khác bản dựng đang
   xem = trạng thái của CẤU HÌNH CŨ. Không được coi là trạng thái hiện hành. */
function cauHinhCu(o) {
  const h = (D.cfg_prod || {}).prod_config_hash;
  return !!(o && h && o.prod_config_hash && o.prod_config_hash !== h);
}

/* ---------- đọc ba nguồn, luôn trả về vật thể dùng được ---------- */
function pfData() {
  return NSI.pf || D.portfolio || null;
}
/* 23/12/2026 (audit UX): sổ tối chốt phiên XONG và đã bán hẳn mã này, nhưng live.json là bản quét chạy
   TRƯỚC khi sổ chốt (20:45 so với 21:31) nên vẫn ghi "phải BÁN 100%" tới lần quét đầu phiên sau.
   Chỉ đúng khi sổ đã chốt tới (hoặc qua) phiên của bản quét, mã không còn trong open và có dòng bán.
   Trong phiên thì live.session > session_done -> luôn false, nên chuông bán trong phiên không đổi. */
function daChotSo(sym) {
  const F = pfData(), S = (typeof LIVE !== 'undefined' && LIVE.server) || null;
  if (!F || !S || !F.session_done || !S.session || F.session_done < S.session) return false;
  if ((F.open || []).some(p => p.sym === sym)) return false;
  return (F.closed || []).some(t => t.sym === sym && t.exit && t.exit >= S.session);
}
function manualData() {
  // Bản ĐÃ ĐĂNG — thứ khách hàng đọc được. Nháp trong máy anh Sơn không tính ở đây.
  const pick = o => o && typeof o === 'object'
    ? { trades: o.trades || [], watch: o.watch || o.syms || [],
        an: o.an || [], loai: o.loai || [], updated: o.updated || null }
    : null;
  return pick(NSI.manual) || pick(D.manual)
      || { trades: [], watch: [], an: [], loai: [], updated: null };
}
function manualDraft() {
  // Bản NHÁP trong trình duyệt anh Sơn — hiện kèm nhãn "chưa đăng", chỉ mình anh thấy.
  try { return nsiLoad(); } catch (e) { return { trades: [], watch: [], an: [], loai: [] }; }
}
/* gộp đã đăng + nháp, nháp nào chưa có trong bản đăng thì gắn cờ chuaDang */
function manualGop() {
  const pub = manualData(), dr = manualDraft();
  const kT = t => t.sym + '|' + (t.buy_d || '');
  const kW = w => w.sym;
  const coT = new Set(pub.trades.map(kT)), coW = new Set(pub.watch.map(kW));
  const coL = new Set((pub.loai || []).map(kW));
  return {
    updated: pub.updated,
    // Mã anh Sơn ẩn khỏi danh mục. Gộp bản đã đăng với bản nháp: ẩn một mã ở
    // máy anh là thấy hiệu lực NGAY, không phải chờ đăng lên trang mới thấy.
    an: [...new Set([...(pub.an || []), ...(dr.an || [])])],
    trades: pub.trades.map(t => ({ ...t, chuaDang: false }))
      .concat(dr.trades.filter(t => !coT.has(kT(t))).map(t => ({ ...t, chuaDang: true }))),
    watch: pub.watch.map(w => ({ ...w, chuaDang: false }))
      .concat(dr.watch.filter(w => !coW.has(kW(w))).map(w => ({ ...w, chuaDang: true }))),
    // Mã anh Sơn LOẠI — chi phối chính bộ máy (manual.py đọc khoá này), khác
    // hẳn `an` ở trên vốn chỉ giấu khỏi bảng danh mục.
    loai: (pub.loai || []).map(w => ({ ...w, chuaDang: false }))
      .concat((dr.loai || []).filter(w => !coL.has(kW(w))).map(w => ({ ...w, chuaDang: true }))),
  };
}
function cfgData() {
  return NSI.cfg || D.config || {};
}

/* Giá mới nhất của một mã — real-time trước, rồi tới nến, rồi tới bộ lọc.
   TRẢ VỀ LUÔN LUÔN THEO NGHÌN ĐỒNG (13,85), không bao giờ theo đồng (13850).

   Lỗi đã sửa ở đây: `NSI.rt[sym].price` để theo ĐỒNG vì nó giữ nguyên khuôn của
   cầu nối FireAnt cũ, còn ba nguồn dự phòng phía dưới đều theo NGHÌN ĐỒNG. Nhánh
   đầu tiên vì thế trả về số lớn gấp 1.000 lần ba nhánh kia. Hậu quả trên trang
   Danh mục: giá hiện tại 13850.00, giá trị 1.522 tỷ, lãi +94.566%, tỷ trọng
   24.371% tài khoản — trong khi số thật là 13,85 · 1,52 tỷ · −5,33%.
   Chia ngay tại đây, một chỗ duy nhất, để mọi nơi gọi hàm này đều nhận cùng đơn vị. */
/* ngày không hưởng quyền: máy chủ gửi hệ số đưa giá của tối qua về thang giá hôm nay (live.json['quyen']).
   Chỉ dùng khi trang đang có giá của chính phiên đó, còn hiện giá đóng cửa tối qua thì hai bên đã cùng thang. */
function heSoQuyen(sym) {
  const L = (typeof LIVE !== 'undefined' && LIVE.server) || {}, r = (NSI.rt || {})[sym];
  return (r && r.price && L.quyen && L.session > (D.asof || '')) ? (+L.quyen[sym] || 1) : 1;
}
/* số phiên đã giữ TÍNH CẢ hôm nay. Sổ ghi số của tối qua (asof); trong phiên mới thì hôm nay là một phiên nữa — thiếu bước này thì
   đúng ngày T+3 trang ghi "chưa bán được" trong khi chuông điện thoại báo BÁN. */
function giuHomNay(held, asof) {
  const L = (typeof LIVE !== 'undefined' && LIVE.server && !LIVE.stale) ? LIVE.server : null;
  return held == null ? null : +held + (L && L.session && asof && L.session > asof ? 1 : 0);
}
function giaMoiNhat(sym) {
  const r = (NSI.rt || {})[sym];
  if (r && r.price) return r.price / 1000;
  const c = (D.candles || {})[sym];
  if (c && c.bars && c.bars.length) return c.bars[c.bars.length - 1][4];
  const x = (D.lookup || {})[sym];
  if (x && x.price) return x.price;
  const q = (((D.screener || {}).rows) || []).find(y => y.sym === sym);
  return q ? q.price : null;
}
function nganhCua(sym) {
  const x = (D.lookup || {})[sym];
  return (x && x.sector) || '—';
}
function tenCua(sym) {
  const x = (D.lookup || {})[sym];
  return (x && x.name) || '';
}

/* ============================================================================
   DANH MỤC HỆ THỐNG — MỘT cuốn sổ duy nhất

   Nguyên tắc: bảng này trả lời đúng một câu — "ngay lúc này hệ thống đang cầm
   mã nào, bao nhiêu cổ, bao nhiêu tiền". Vị thế nào ĐÃ ĐÓNG HẲN thì biến khỏi
   đây và sang Lệnh đã đóng. Vị thế bị BÁN MỘT PHẦN (ví dụ đèn Cam hạ 1/3) thì
   phần bán sang Lệnh đã đóng, phần CÒN CẦM vẫn nằm nguyên ở đây — chứ không
   biến mất như bản trước.

   Ba nguồn, gộp lại, khử trùng theo mã:
     1. sổ chạy của hệ thống  (D.open_positions — bộ máy chín lớp, chạy liên tục
        từ 02/01/2019 tới phiên gần nhất). Đây là sổ CHÍNH.
     2. sổ ghi tiến (portfolio.json) — bản ghi có dấu thời gian trên GitHub.
     3. sổ tay anh Sơn (manual.json).
   Trùng mã thì lấy sổ chính, vì nó biết cả số cổ lẫn phần đã hạ.
   ========================================================================== */
function danhMuc() {
  const out = [];
  // Mã anh Sơn đã ẩn ở Sổ tay. Vì sao cần: sổ chạy của bộ máy (D.open_positions)
  // là kết quả BACKTEST — nó nói "hệ thống đang cầm ORS mua 21/08". Anh Sơn ngoài
  // đời có thể không cầm mã đó, và trước đây không có cách nào gỡ nó khỏi trang
  // khách hàng: vào Sổ tay xoá cũng vô ích, vì Sổ tay chỉ quản `manual.json` còn
  // ORS đến từ nguồn khác. Danh sách `an` là chỗ để gỡ, và nó CHỈ giấu khỏi màn
  // hình — không đụng một chữ nào vào sổ backtest.
  const an = new Set((manualGop().an || []).map(s => String(s).toUpperCase()));
  const them = (o) => {
    if (an.has(String(o.sym).toUpperCase())) return;
    if (!out.some(x => x.sym === o.sym)) out.push(o);
  };

  // 1. sổ chạy của hệ thống — có số cổ nên tính được tiền
  (D.open_positions || []).forEach(p => {
    const px = giaMoiNhat(p.sym) || (p.last / 1000);
    // entry_px = gia von DA GOM phi mua, theo thang gia hien tai. laiSauPhi() cong phi
    // mua lan nua -> bo phi ra truoc (truoc day lai/lo bi tru phi mua hai lan).
    const hq = heSoQuyen(p.sym);
    const von = p.entry_px * hq / 1000 / (1 + PHI_MUA);
    const kKH = heSoKH();     // trang khách: quy về tài khoản mẫu 1 tỷ đầu 2023 (=1 ở trang quản trị)
    const shK = p.shares ? (kKH === 1 ? p.shares : Math.max(100, Math.round(p.shares * kKH / 100) * 100)) : null;
    them({
      sym: p.sym, name: tenCua(p.sym), sector: p.sector || nganhCua(p.sym),
      // 26/11/2026 (VPI): giá vốn hiện = giá vốn ĐIỀU CHỈNH (cùng thang với giá hiện tại và lãi/lỗ, cùng số với
      // trang Chuông). Trước đây hiện giá khớp gốc 57,40 cạnh giá 57,20 mà lãi +9% -> trông như lỗi.
      entry: p.entry, entry_px: von, entry_goc: p.entry_raw ? p.entry_raw / 1000 : null, last: px, sh: shK,
      pnl: laiSauPhi(von, px) * 100,
      tien: p.shares ? p.shares * px / hq * 1000 * kKH : null,
      // NAV của CHÍNH quyển sổ sinh ra dòng này. Sổ chạy của bộ máy xuất phát
      // 1 tỷ từ 02/01/2019 và đã lãi lên vài tỷ; sổ ghi tiến mới mở, vẫn 1 tỷ.
      // Chia chung một mẫu số thì cột "% tài khoản" vô nghĩa: BSR vào đúng 25%
      // NAV của sổ ghi tiền nhưng hiện ra 4% vì bị chia cho NAV của bộ máy.
      navGoc: ((D.prod || {}).metrics || {}).final_nav * kKH || null,   // trang khách: quy về tài khoản mẫu
      held: giuHomNay(p.held, D.asof), peak: p.peak ?? null, nguon: 'auto', bomay: true, book_id: 'HE_THONG', probe_fail: !!p.probe_fail,
      hard: p.hard || null,     // vị thế mở / mua thêm bằng lệnh Hard (28/10/2026)
      door: p.door || null,     // 'V' = vào bằng cửa V (11/11/2026) — có thêm trần thời gian 40 phiên
      // luật thoát (exit_rules): gain theo quy ước bộ máy = giá ÷ giá vốn đã gồm phí mua − 1
      gainR: px ? (px * 1000) / (p.entry_px * hq) - 1 : null, b10: p.b10 || 0, b20: p.b20 || 0, part: !!p.part, light: p.light || null,
      srv: p.action || null,
      // ĐK9 của phiên mua (số tối ngày mua) + các lần đã bán một phần (27/09/2026)
      ordimb: p.ordimb ?? null, cond9: p.probe_fail ? 'TRUOT' : (p.cond9 || null), ordimb_min: p.ordimb_min ?? null,
      daBan: (p.sold_parts || []).map(t => ({ date: t.date, frac: t.frac, sh: t.sh, reason: t.reason, pnl: t.pnl_pct })),
      // bộ máy ghi tỷ trọng dạng phân số [mã, ngành, tổng] trên NAV
      x0: p.x0 ? { pos_pct: p.x0[0] * 100, sector_pct: p.x0[1] * 100, total_pct: p.x0[2] * 100 } : null,
      xp: p.xp ? { pos_pct: p.xp[0] * 100, sector_pct: p.xp[1] * 100, total_pct: p.xp[2] * 100, date: p.pyr_date || null } : null,
    });
  });

  // 2. sổ ghi tiến — mã nào hệ thống có mà sổ chính chưa kịp ghi
  const F = pfData();
  (F && F.open || []).forEach(p => {
    const px = giaMoiNhat(p.sym) || p.last || (p.entry_px / 1000), hq = heSoQuyen(p.sym);
    them({
      sym: p.sym, name: p.name || tenCua(p.sym), sector: p.sector || nganhCua(p.sym),
      entry: p.entry, entry_px: p.entry_px * hq / 1000, last: px, sh: p.sh || null,
      pnl: laiSauPhi(p.entry_px * hq / 1000, px) * 100,
      tien: p.sh ? p.sh * px / hq * 1000 : null,
      navGoc: (F && F.nav) || null,      // NAV của sổ ghi tiến, không phải của bộ máy
      held: giuHomNay(p.held, p.last_done), peak: (p.peak || 0) * 100, light: p.light, nguon: 'ghitien', book_id: 'SO_GHI_TIEN', probe_fail: !!p.probe_fail,
      hard: p.hard || null, door: p.door || null,
      gainR: (px && p.cost_px) ? (px * 1000) / (p.cost_px * hq) - 1 : null, b10: p.b10 || 0, b20: p.b20 || 0, part: !!p.part,
      srv: p.action || null,
      x0: p.x0 || null, xp: p.xp || null,     // sổ ghi tiến ghi sẵn phần trăm
      ordimb: p.ordimb ?? null, ordimb_min: p.ordimb_min ?? null, earliest_sell: p.earliest_sell || null,
      cond9: p.probe_fail ? 'TRUOT' : (p.cond9 || (p.ordimb == null ? null : (p.ordimb >= (p.ordimb_min || cpV('ordimb_min', 1.4)) ? 'DAT' : 'TRUOT'))),
      daBan: ((F && F.closed) || []).filter(c => c.sym === p.sym && c.entry === p.entry)
        .map(c => ({ date: c.exit, frac: c.phan, sh: c.sh, reason: c.reason, pnl: c.pnl_pct, pct_nav: c.pct_nav })),
    });
  });

  // 3. sổ tay anh Sơn
  manualGop().trades.filter(t => !t.sell_px).forEach(t => {
    const px = giaMoiNhat(t.sym);
    them({
      sym: t.sym, name: tenCua(t.sym), sector: nganhCua(t.sym),
      entry: t.buy_d, entry_px: +t.buy_px, last: px, sh: t.sh || null,
      pnl: px ? laiSauPhi(t.buy_px, px) * 100 : null,
      tien: (t.sh && px) ? t.sh * px * 1000 : null,
      held: null, peak: null, light: null, navGoc: null,   // lệnh tay: không có sổ riêng để so
      note: t.note || '', nguon: t.chuaDang ? 'nhap' : 'tay', book_id: 'TAY',
    });
  });

  out.sort((a, b) => String(b.entry).localeCompare(String(a.entry)));
  return out;
}

/* Giá trị tài khoản của sổ chính — vốn 1 tỷ từ 02/01/2019 chạy liên tục tới nay.
   Chỉ cộng cổ phiếu của CHÍNH sổ đó (cờ `bomay`); lệnh anh Sơn nhập tay và mã
   sổ ghi tiến bắt thêm không cộng vào, không thì phép tính tiền mặt sai. */
function taiKhoan() {
  const M = (D.prod || {}).metrics || {};
  const nav = M.final_nav ? M.final_nav * heSoKH() : null;
  const cp = danhMuc().filter(x => x.bomay && x.tien).reduce((a, x) => a + x.tien, 0);
  return { nav, nav0: 1e9, cp, tien: nav ? Math.max(0, nav - cp) : null, tu: heSoKH() === 1 ? '02/01/2019' : '01/2023' };
}

function lichSuThat() {
  const out = [];
  const F = pfData();
  (F && F.closed || []).forEach(c => out.push({
    sym: c.sym, sector: c.sector || nganhCua(c.sym), entry: c.entry, exit: c.exit,
    entry_px: c.entry_px, exit_px: c.exit_px, pnl: c.pnl_pct, pnl_vnd: c.pnl_vnd,
    held: c.held, reason: c.reason, peak: c.peak, nguon: 'ghitien', phan: c.phan, pct_nav: c.pct_nav, sh: c.sh,
    hard: c.hard || null,
  }));
  manualGop().trades.filter(t => t.sell_px).forEach(t => out.push({
    sym: t.sym, sector: nganhCua(t.sym), entry: t.buy_d, exit: t.sell_d,
    entry_px: +t.buy_px, exit_px: +t.sell_px,
    pnl: laiSauPhi(t.buy_px, t.sell_px) * 100,
    pnl_vnd: t.sh ? Math.round(t.sh * ((+t.sell_px) * 1000 * (1 - PHI_BAN) - (+t.buy_px) * 1000 * (1 + PHI_MUA))) : null,
    held: null, reason: t.note || 'Anh Sơn tự đóng', peak: null,
    nguon: t.chuaDang ? 'nhap' : 'tay',
  }));
  out.sort((a, b) => String(b.exit).localeCompare(String(a.exit)));
  return out;
}

/* mã anh Sơn ghim tay ở Sổ tay — chảy vào Watchlist */
function ghimThuCong() {
  const G = manualGop();
  // Loại thắng ghim: một mã vừa ghim vừa loại thì không được hiện ở mục ghim
  // nữa, đúng như manual.py xử lý phía máy chủ.
  const bo = new Set((G.loai || []).map(w => String(w.sym).toUpperCase()));
  return G.watch.filter(w => !bo.has(String(w.sym).toUpperCase())).map(w => ({
    sym: w.sym, note: w.note || '', added: w.added || '', chuaDang: !!w.chuaDang,
    sector: nganhCua(w.sym), price: giaMoiNhat(w.sym),
    look: (D.lookup || {})[w.sym] || null,
  }));
}

/* mã anh Sơn loại tay ở Sổ tay — không bao giờ vào watchlist, không kêu chuông */
function loaiThuCong() {
  return (manualGop().loai || []).map(w => ({
    sym: w.sym, note: w.note || '', added: w.added || '', chuaDang: !!w.chuaDang,
    look: (D.lookup || {})[w.sym] || null,
  }));
}

/* dấu B / S vẽ trên biểu đồ nến — gộp backtest + sổ thật + sổ tay */
function dauMuaBan(sym) {
  // 03/10/2026 (anh Sơn): dấu trên biểu đồ = ĐÚNG các lệnh ở bảng Lịch sử lệnh (trang Hiệu suất)
  // + vị thế hệ thống đang cầm. Không trộn sổ ghi tiến (cấu hình cũ, ngày bán khác) để
  // khỏi có dấu "lạ". Lệnh Sổ tay của anh Sơn chỉ hiện ở trang quản trị.
  const m = [];
  const tatCa = (D.marks || {})[sym];
  (tatCa || ((D.candles || {})[sym] || {}).marks || []).forEach(x => m.push(x));
  (D.open_positions || []).forEach(p => {
    if (p.sym !== sym) return;
    const raw = p.entry_raw ? p.entry_raw / 1000 : p.entry_px / 1000 / (1 + PHI_MUA);
    m.push({ t: 'B', d: p.entry, px: +raw.toFixed(2), pxa: +raw.toFixed(2) });
  });
  if (laQuanTri()) manualGop().trades.forEach(t => {
    if (t.sym !== sym) return;
    if (t.buy_d) m.push({ t: 'B', d: t.buy_d, px: t.buy_px, sotay: true });
    if (t.sell_d) m.push({ t: 'S', d: t.sell_d, px: t.sell_px, sotay: true });
  });
  return m;
}

/* trang quản trị (nsi-quantri) hoặc máy anh Sơn mở file trực tiếp — chỉ ở đây mới hiện Sổ tay */
function laQuanTri() {
  const h = location.hostname || '';
  return /nsi-quantri/.test(h) || location.protocol === 'file:' || h === 'localhost' || h === '127.0.0.1';
}

/* bảng danh mục rút gọn — dùng chung cho trang Hiệu suất và trang Chuông báo,
   để ba trang không bao giờ nói khác nhau về cùng một chuyện */
function bangDanhMucNgan() {
  const dm = danhMuc();
  if (!dm.length) {
    const l = (D.regime[D.regime.length - 1] || {}).light;
    return `<p style="margin:0">Hệ thống đang giữ tiền mặt, không cầm mã nào.
      Đèn thị trường hiện <b style="color:var(${LIGHTVAR[l] || '--text-muted'})">${LIGHTNAME[l] || '—'}</b>.</p>`;
  }
  return `<div class="tblwrap"><table><thead><tr>
      <th>Mã</th><th>Ngành</th><th>Ngày mua</th><th style="text-align:right">Giá vốn</th>
      <th style="text-align:right">Hiện tại</th><th style="text-align:right">Số cổ</th>
      <th style="text-align:right">Giá trị</th><th style="text-align:right">Lãi/lỗ</th>
      <th>ĐK9 tối ngày mua</th><th>Bán bao nhiêu</th>
      <th>Nguồn</th></tr></thead><tbody>
      ${dm.map(p => `<tr><td class="sym">${esc(p.sym)}</td>
        <td class="muted" style="font-size:13px">${(p.sector || '').slice(0, 24)}</td>
        <td>${ddmm(p.entry)}</td>
        <td style="text-align:right">${dec(+p.entry_px)}${(p.entry_goc && Math.abs(p.entry_goc / p.entry_px - 1) > 0.01) ? `<div class="muted" style="font-size:11.5px" title="Giá khớp lúc mua ${dec(+p.entry_goc)}; mã đã chia cổ tức / phát hành thêm nên giá vốn được điều chỉnh cùng thang với giá hiện tại">gốc ${dec(+p.entry_goc)} · đã điều chỉnh quyền</div>` : ''}</td>
        <td style="text-align:right">${p.last != null ? dec(+p.last) : '—'}</td>
        <td style="text-align:right" class="muted">${p.sh ? num(p.sh) : '—'}</td>
        <td style="text-align:right">${p.tien ? vnd(p.tien) : '—'}</td>
        <td style="text-align:right;font-weight:640" class="${p.pnl == null ? '' : cls(p.pnl)}">${
          p.pnl == null ? '—' : (p.pnl >= 0 ? '+' : '') + dec(p.pnl) + '%'}</td>
        <td>${oDK9(p)}</td><td>${oBanBaoNhieu(p, vieccanlam(p))}</td>
        <td>${nhanNguon(p.nguon)}</td></tr>`).join('')}
    </tbody></table></div>
    `;
}

/* LỆNH MUA DÒ HÔM NAY — CHƯA VÀO SỔ (29/09/2026)
   Sổ hệ thống (D.open_positions) và sổ ghi tiến chỉ ghi lệnh sau bản dựng tối, nên từ lúc
   báo MUA DÒ (14h) tới ~20h mã vừa mua không có trong Danh mục — PVT 29/09. Khối này lấy
   thẳng từ máy chủ quét (live.json) các mã MUA DÒ / đã mua dò mà trượt ĐK9 của phiên
   CHƯA dựng, kèm cỡ lệnh % NAV và tiền. Bản dựng tối vào sổ xong thì khối tự biến mất. */
function lenhDoHomNay(daCo) {
  const L = LIVE.server || {};
  if (!L.session || !(L.session > (D.asof || '')) || (LIVE.stale)) return [];
  return (L.hits || []).filter(h => (h.mua_do || h.truot9) && !h.dang_cam && !daCo.has(h.sym))
    .map(h => ({ h, co: (typeof coMuaDo === 'function') ? coMuaDo(h.sym) : null }));
}
function bangLenhDo(ds) {
  if (!ds.length) return '';
  const SF = cpV('sell_from', 3), sess = (LIVE.server || {}).session;
  // trong phiên (chưa hết ATC): lệnh SẼ mua ATC, còn có thể rớt nếu tới đóng cửa không đủ ĐK1–8
  const dangPhien = !!(LIVE.server || {}).open && ((LIVE.server || {}).frac || 0) < 1;
  return `<div class="card" style="border-color:var(--critical);margin-bottom:14px">
    <b style="color:var(--critical)">🟠 Lệnh MUA DÒ phiên ${ddmm(sess)} — ${dangPhien
      ? 'ĐANG ĐỦ ĐK1–8: mua đủ lệnh lúc ATC hôm nay (rớt điều kiện trước đóng cửa thì dòng này tự mất)'
      : 'hệ thống đã mua lúc ATC, CHỜ VÀO SỔ tối nay'}</b>
    <div class="muted" style="font-size:12.5px;margin:4px 0 8px">Bộ máy mua đủ lệnh lúc ATC khi đạt ĐK1–8; sổ ghi lệnh sau bản dựng tối (~19h30–21h30) cùng số Điều kiện 9. Cỡ lệnh theo bộ chia vốn trên NAV sổ hệ thống.</div>
    <div class="tblwrap"><table><thead><tr><th>Mã</th><th style="text-align:right">Giá</th><th style="text-align:right">%</th>
      <th style="text-align:right">Cỡ lệnh</th><th style="text-align:right">Tiền</th><th>Điều kiện 9</th></tr></thead><tbody>
      ${ds.map(({ h, co }) => `<tr><td class="sym">${esc(h.sym)}</td>
        <td style="text-align:right">${h.price}</td>
        <td style="text-align:right" class="${h.pct >= 0 ? 'pos' : 'neg'}">${h.pct >= 0 ? '+' : ''}${dec(h.pct, 2)}%</td>
        <td style="text-align:right;font-weight:700">${co ? dec(co.pct, 1) + '% NAV' : '—'}</td>
        <td style="text-align:right">${co && co.tien ? vnd(co.tien) : '—'}</td>
        <td style="font-size:12.5px">${h.truot9
          ? `<b style="color:var(--critical)">✗ TRƯỢT</b> OrdImb ${dec(h.ordimb, 2)} &lt; ${dec(h.ordimb_min || cpV('ordimb_min', 1.4), 2)} → bán 100% ATC T+${SF} (số tạm, tối chốt lại)`
          : '<span class="muted">… chờ số tối nay</span>'}</td></tr>`).join('')}
    </tbody></table></div></div>`;
}

/* ============================================================================
   TRANG DANH MỤC HỆ THỐNG
   ========================================================================== */
const tyd = x => (x / 1e9).toFixed(3).replace('.', ',') + ' tỷ';

function nhanNguon(n) {
  if (n === 'auto') return '<span class="tag B" style="margin-left:6px">Hệ thống</span>';
  if (n === 'ghitien') return '<span class="tag B" style="margin-left:6px" title="Sổ ghi tiến (portfolio.json) — NAV riêng của sổ này">Sổ ghi tiến</span>';
  if (n === 'nhap') return '<span class="tag A" style="margin-left:6px" title="Mới nhập trong máy anh, khách hàng chưa thấy — nhớ bấm Đăng lên trang">Chưa đăng</span>';
  return '<span class="tag C" style="margin-left:6px">Anh Sơn nhập</span>';
}

function pageSoLenh(root) {
  const F = pfData();
  const dm = danhMuc();
  const ls = lichSuThat();
  const M2 = manualData();
  const chuaDang = danhMuc().filter(x => x.nguon === 'nhap').length
                 + ghimThuCong().filter(x => x.chuaDang).length;
  const TK = taiKhoan();
  const nav = TK.nav;
  const nav0 = TK.nav0;
  const lai = nav ? nav / nav0 - 1 : null;
  const thang = ls.filter(c => c.pnl > 0);
  const thua = ls.filter(c => c.pnl <= 0);
  const tbT = thang.length ? thang.reduce((a, c) => a + c.pnl, 0) / thang.length : 0;
  const tbL = thua.length ? thua.reduce((a, c) => a + c.pnl, 0) / thua.length : 0;
  const nTay = dm.filter(x => x.nguon === 'tay').length;

  const bangMo = !dm.length
    ? `<div class="card"><p style="margin:0">Hệ thống đang giữ tiền mặt, không cầm mã nào.
       ${LIVEOK() ? '' : '<span class="muted">(Trang đang mở từ file trên máy nên chỉ thấy ảnh chụp tối qua.)</span>'}</p></div>`
    : `<div class="card tblwrap"><table class="the"><thead><tr>
        <th>Mã</th><th>Doanh nghiệp</th><th>Ngày mua</th><th style="text-align:right">Giá vốn</th>
        <th style="text-align:right">Hiện tại</th><th style="text-align:right">Số cổ</th>
        <th style="text-align:right">Giá trị</th><th style="text-align:right">% tài khoản</th>
        <th style="text-align:right">Lãi/lỗ</th>
        <th title="Điều kiện 9 (dòng tiền) của PHIÊN MUA — số có vào tối ngày mua">ĐK9 tối ngày mua</th>
        <th title="Luật thoát đã được dịch thành một việc phải làm">Việc cần làm</th>
        <th title="Bán bao nhiêu phần vị thế / bao nhiêu % NAV; các lần đã bán một phần">Bán bao nhiêu</th>
        <th>Nguồn</th></tr></thead><tbody>
        ${dm.map(p => `<tr>
          <td class="sym">${esc(p.sym)}${p.hard ? ' ' + nhanHard(p.hard) : ''}${((D.lookup||{})[p.sym]||{}).tim
            ? ` <span title="Đèn tím — ${((D.lookup||{})[p.sym]||{}).tim_vi||''}" style="color:var(--s7)">●</span>` : ''}</td>
          <td class="muted o-an" style="font-size:13px">${(p.name || '').slice(0, 30)}</td>
          <td data-l="Mua">${ddmm(p.entry)}</td>
          <td style="text-align:right" data-l="Giá vốn">${dec(+p.entry_px)}${(p.entry_goc && Math.abs(p.entry_goc / p.entry_px - 1) > 0.01) ? `<div class="muted" style="font-size:11.5px" title="Giá khớp lúc mua ${dec(+p.entry_goc)}; mã đã chia cổ tức / phát hành thêm nên giá vốn được điều chỉnh cùng thang với giá hiện tại">gốc ${dec(+p.entry_goc)} · đã điều chỉnh quyền</div>` : ''}</td>
          <td style="text-align:right" data-l="Hiện tại">${p.last != null ? dec(+p.last) : '—'}</td>
          <td style="text-align:right" class="muted" data-l="Số cổ">${p.sh ? num(p.sh) : '—'}</td>
          <td class="o-an" style="text-align:right;font-weight:640">${p.tien ? vnd(p.tien) : '—'}</td>
          <td style="text-align:right" class="muted" data-l="Tỷ trọng" title="${
            p.navGoc ? escA('Tính trên NAV của sổ sinh ra vị thế này: ' + tyd(p.navGoc)) : ''}">${
            (p.tien && p.navGoc) ? Math.round(100 * p.tien / p.navGoc) + '%' : '—'}${tyTrongVao(p)}</td>
          <td style="text-align:right;font-weight:660" class="o-chinh ${p.pnl == null ? '' : cls(p.pnl)}">${
            p.pnl == null ? '—' : (p.pnl >= 0 ? '+' : '') + dec(p.pnl) + '%'}</td>
          <td class="o-dai" data-l="Lệnh mua so lệnh bán">${oDK9(p)}</td>
          ${(() => { const v = vieccanlam(p);
            return `<td class="o-dai"><span class="vclpill" style="color:var(${VCLMAU[v.m]});border-color:color-mix(in srgb,var(${VCLMAU[v.m]}) 45%,transparent)"
              title="${escA(v.ly)}">${v.v}</span></td><td class="o-dai">${oBanBaoNhieu(p, v)}</td>`; })()}
          <td class="o-an">${nhanNguon(p.nguon)}</td></tr>`).join('')}
      </tbody></table></div>
      `;

  const bangDong = !ls.length ? '' : `
    <h2>Vừa đóng</h2>
    
    <div class="card tblwrap"><table class="the"><thead><tr>
      <th>Mã</th><th>Mua</th><th>Bán</th><th style="text-align:right">Giá vốn</th>
      <th style="text-align:right">Giá bán</th><th style="text-align:right">Lãi/lỗ</th>
      <th style="text-align:right">Giữ</th><th class="chiqt">Phần bán</th><th>Lý do bán</th><th class="chiqt">Nguồn</th></tr></thead><tbody>
      ${ls.map(c => `<tr>
        <td class="sym">${esc(c.sym)}</td><td data-l="Mua">${ddmm(c.entry)}<span class="chidt"> giá ${dec(+c.entry_px)}</span></td><td data-l="Bán">${ddmm(c.exit)}<span class="chidt"> giá ${dec(+c.exit_px)}</span></td>
        <td class="o-an" style="text-align:right">${dec(+c.entry_px)}</td>
        <td class="o-an" style="text-align:right">${dec(+c.exit_px)}</td>
        <td style="text-align:right;font-weight:660" class="o-chinh ${cls(c.pnl)}">${c.pnl >= 0 ? '+' : ''}${dec(c.pnl)}%</td>
        <td style="text-align:right" class="muted" data-l="Giữ">${c.held == null ? '—' : c.held + ' phiên'}</td>
        <td class="o-an chiqt" style="font-size:12.5px">${c.phan == null ? '—' : (c.phan < 1 ? '<b style="color:var(--serious)">1/3</b>' : '100%')}${
          c.sh ? `<div class="muted" style="font-size:11px">${num(c.sh)} cp${c.pct_nav != null ? ' ≈ ' + dec(c.pct_nav, 1) + '% NAV' : ''}</div>` : ''}</td>
        <td class="muted o-dai" style="font-size:12.5px">${c.hard ? nhanHard(c.hard) + ' ' : ''}${esc(lyDoKhach(c.reason))}</td>
        <td class="o-an chiqt">${nhanNguon(c.nguon)}</td></tr>`).join('')}
    </tbody></table></div>`;

  // 03/10/2026 (anh Sơn): nhật ký chỉ còn dòng MUA / BÁN, mỗi dòng một câu ngắn.
  const nkDong = nhatKyNgan(F);
  const nhatKy = !nkDong.length ? '' : `
    <div class="chiqt"><h2>Nhật ký sổ giao dịch thực tế</h2>
    <div class="card nk">${nkDong.slice(0, 40).map(x => `
      <div class="nkd"><b>${x.ngay}</b> · <span class="${x.mua ? 'nkm' : 'nkb'}">${x.mua ? 'MUA' : 'BÁN'}</span> <b class="sym">${esc(x.sym)}</b> ${x.gia}${x.them ? ` · <span class="${x.cls || ''}">${x.them}</span>` : ''}</div>`).join('')}</div></div>`;

  const lenhDo = lenhDoHomNay(new Set(dm.map(x => x.sym)));
  root.innerHTML = `
  <h1>Danh mục hệ thống</h1>
  ${bangLenhDo(lenhDo)}
  ${cauHinhCu(F) ? `<div class="card" style="border-color:var(--s5)"><b>SỔ GHI TIẾN CHỜ CẬP NHẬT CẤU HÌNH MỚI</b></div>` : ''}

  <div class="grid kpis">
    ${kpi('Đang nắm giữ', `${dm.length} mã`, [
        `${dm.filter(x => x.book_id === 'HE_THONG').length} sổ hệ thống`,
        dm.some(x => x.book_id === 'SO_GHI_TIEN') ? `${dm.filter(x => x.book_id === 'SO_GHI_TIEN').length} sổ ghi tiến` : '',
        nTay ? `${nTay} anh nhập` : ''].filter(Boolean).join(' · '))}
    ${kpi('Giá trị cổ phiếu', TK.cp ? vnd(TK.cp) : '—', nav ? `${Math.round(100 * TK.cp / nav)}% tài khoản` : '')}
    ${nav != null ? kpi('Giá trị tài khoản', tyd(nav), TK.tu === '01/2023' ? `tài khoản mẫu ${tyd(nav0)} đầu năm 2023` : `xuất phát ${tyd(nav0)} ngày 02/01/2019`) : ''}
    ${nav != null ? kpi('Tiền mặt', tyd(TK.tien), `${Math.round(100 * TK.tien / nav)}% tài khoản`) : ''}
    ${lai != null ? kpi('Lãi/lỗ tổng', (lai >= 0 ? '+' : '') + dec(lai * 100, 1) + '%', 'từ ' + TK.tu, cls(lai)) : ''}
    ${kpi('Đèn thị trường', LIGHTNAME[(D.regime[D.regime.length - 1] || {}).light] || '—', 'phiên gần nhất')}
  </div>

  ${chuaDang ? `` : ''}

  ${ls.length ? `` : ''}

  <h2>Đang nắm giữ</h2>
  ${bangMo}
  ${typeof obsPathSection === 'function' ? obsPathSection(dm) : ''}
  ${bangDong}
  ${nhatKy}

  `;
}


/* nhật ký ngắn: rút từ F.log chỉ các dòng MUA / BÁN; bỏ nâng cấp, hoàn tác, dựng lại sổ.
   Lệnh bán đã bị HOÀN TÁC thì không hiện. */
function nhatKyNgan(F) {
  const log = (F && F.log) || [];
  const hoan = new Set();
  log.forEach(d => (d.items || []).forEach(x => {
    const m = /^HOÀN TÁC .*?([A-Z0-9]{3,4}) ngày (\d{4}-\d{2}-\d{2})/.exec(String(x));
    if (m) hoan.add(m[1] + '|' + m[2]);
  }));
  const so = v => (+v).toFixed(2).replace('.', ',');
  const out = [];
  log.forEach(d => (d.items || []).forEach(x0 => {
    const x = String(x0);
    let m = /^MUA ([A-Z0-9]{3,4}) ([\d.]+) ×[^(]*\(([\d.]+)% NAV/.exec(x);
    if (m) { out.push({ date: d.date, ngay: ddmm(d.date), mua: true, sym: m[1], gia: so(m[2]),
                        them: m[3].replace('.', ',') + '% tài khoản' }); return; }
    m = /^BÁN ([A-Z0-9]{3,4}) ([\d.]+)(.*)$/.exec(x);
    if (m) {
      if (hoan.has(m[1] + '|' + d.date)) return;
      const l = /lãi\/lỗ sau phí ([-+]?[\d.]+)%/.exec(m[3]);
      const phan = /— (\d+)% vị thế/.exec(m[3]);
      const v = l ? +l[1] : null;
      let them = v == null ? '' : (v >= 0 ? 'lãi +' : 'lỗ −') + Math.abs(v).toFixed(1).replace('.', ',') + '%';
      if (phan && +phan[1] < 100) them = 'bán ' + (+phan[1] < 45 ? '1/3' : phan[1] + '%') + (them ? ' · ' + them : '');
      out.push({ date: d.date, ngay: ddmm(d.date), mua: false, sym: m[1], gia: so(m[2]), them,
                 cls: v == null ? '' : (v >= 0 ? 'pos' : 'neg') });
    }
  }));
  out.sort((a, b) => a.date < b.date ? 1 : a.date > b.date ? -1 : (a.mua === b.mua ? 0 : a.mua ? 1 : -1));
  return out;
}
