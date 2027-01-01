
/* ---------- WATCHLIST ---------- */
function pageWatchlist(root){
  const W=D.watchlist||{members:[],added:[],removed:[],rules:{}};
  const R=W.rules||{};
  const fit=W.members.filter(m=>m.status==='đạt');
  const pin=W.members.filter(m=>m.status!=='đạt');
  // Nhóm "chưa đạt về cơ bản": qua hết mọi cổng TRỪ điểm số, điểm 40–45.
  // Để riêng hẳn, KHÔNG nằm trong danh sách mua. Nguyên tắc mua vẫn đòi điểm ≥ 45.
  const fa=((D.screener||{}).fa_watchlist)||[];
  root.innerHTML=`
  <h1>Watchlist</h1>

  <div class="grid kpis chiqt" style="margin-bottom:16px">
    ${kpi('Đang theo dõi', W.members.length, `${fit.length} đạt chuẩn · ${pin.length} ghim thủ công`)}
    ${kpi('Vừa thêm', W.added.length, W.added.length? W.added.slice(0,4).map(a=>a.sym).join(' · '):'—','pos')}
    ${kpi('Vừa loại', W.removed.length, W.removed.length? W.removed.slice(0,4).map(a=>a.sym).join(' · '):'—', W.removed.length?'neg':'')}
    ${kpi('Chưa đạt cơ bản', fa.length, 'để riêng, không vào danh sách mua', fa.length?'warn':'')}
  </div>

  <div id="danhDau">${typeof khoiDanhDau === 'function' ? khoiDanhDau() : ''}</div>

  <h2>Danh sách mua (${fit.length})</h2>
  
  <div class="tblwrap full wtbang"><table id="wt" class="the"><thead><tr>
    <th data-k="sym">Mã</th><th data-k="sector">Ngành</th><th data-k="price" style="text-align:right">Giá</th>
    <th data-k="score" style="text-align:right">Điểm</th><th class="chiqt" data-k="fund" style="text-align:right">Cơ bản</th>
    <th class="chiqt" data-k="tech" style="text-align:right">Kỹ thuật</th><th data-k="base" style="text-align:right">Nền %</th>
    <th data-k="rs" style="text-align:right">RS</th><th data-k="gtgd20" style="text-align:right">GTGD</th>
    <th data-k="ordimb20" style="text-align:right">Dòng tiền</th><th data-k="roe" style="text-align:right">ROE</th>
    <th data-k="rev_yoy" style="text-align:right">DThu YoY</th><th data-k="npat_yoy" style="text-align:right">LNST YoY</th>
    <th>Hạng</th></tr></thead><tbody id="wtb"></tbody></table></div>

  ${(D.screener.watchlist||[]).some(m=>m.tim) ? `` : ''}

  <div class="chiqt">${typeof soiCFO === 'function' ? soiCFO() : ''}

  <h2>Chưa đạt về cơ bản — FA (${fa.length})</h2>
  
  <div class="card tblwrap">${fa.length? `<table><thead><tr><th>Mã</th><th>Ngành</th>
    <th style="text-align:right">Giá</th><th style="text-align:right">Điểm</th>
    <th style="text-align:right">Cơ bản</th><th style="text-align:right">Kỹ thuật</th>
    <th style="text-align:right">Nền %</th><th style="text-align:right">RS</th>
    <th style="text-align:right">GTGD</th><th style="text-align:right">ROE</th>
    <th style="text-align:right">DThu YoY</th><th style="text-align:right">LNST YoY</th></tr></thead><tbody>
    ${fa.map(m=>`<tr><td class="sym">${esc(m.sym)}${m.tim?' <span title="Đèn tím — '+(m.tim_vi||'')+'" style="color:var(--s7)">●</span>':''}</td><td>${esc(m.sector) || ''}</td>
      <td style="text-align:right">${vn(m.price)}</td>
      <td style="text-align:right;font-weight:650;color:var(--warn)">${vn(m.score)}</td>
      <td style="text-align:right">${vn(m.fund)}<span class="muted">/55</span></td>
      <td style="text-align:right">${vn(m.tech)}<span class="muted">/50</span></td>
      <td style="text-align:right">${vn(m.base)}</td><td style="text-align:right">${vn(m.rs)}</td>
      <td style="text-align:right">${vn(m.gtgd20)}</td>
      <td style="text-align:right">${vn(m.roe)}${m.roe!=null?'%':''}</td>
      <td style="text-align:right" class="${m.rev_yoy>=0?'pos':'neg'}">${vn(m.rev_yoy)}${m.rev_yoy!=null?'%':''}</td>
      <td style="text-align:right" class="${m.npat_yoy>=0?'pos':'neg'}">${vn(m.npat_yoy)}${m.npat_yoy!=null?'%':''}</td>
    </tr>`).join('')}</tbody></table>`
    : '<p style="margin:0">Không có mã nào trong khoảng điểm này.</p>'}</div>

  <h2>Ghim thủ công (${pin.length + (typeof ghimThuCong === 'function' ? ghimThuCong().length : 0)})</h2>
  
  ${(typeof ghimThuCong === 'function' && ghimThuCong().length) ? `
  <div class="card tblwrap" style="margin-bottom:14px"><table><thead><tr>
    <th>Mã</th><th>Doanh nghiệp</th><th style="text-align:right">Giá</th>
    <th>Trạng thái hệ thống</th><th>Ghi chú của anh Sơn</th><th>Ngày thêm</th></tr></thead><tbody>
    ${ghimThuCong().map(w => `<tr>
      <td class="sym">${esc(w.sym)}${w.chuaDang ? '<span class="tag A" style="margin-left:6px">Chưa đăng</span>' : ''}</td>
      <td class="muted" style="font-size:13px">${((w.look && w.look.name) || '').slice(0, 34)}</td>
      <td style="text-align:right">${vn(w.price)}</td>
      <td>${w.look ? `<span class="lkbadge ${w.look.state}" style="font-size:11px">${w.look.label}</span>` : '<span class="muted">ngoài vũ trụ giao dịch</span>'}</td>
      <td class="muted" style="font-size:13px">${esc(w.note) || '—'}</td>
      <td class="muted" style="font-size:13px">${w.added || '—'}</td></tr>`).join('')}
  </tbody></table></div>` : ''}
  <div class="card tblwrap"><table><thead><tr><th>Mã</th><th>Ngành</th><th style="text-align:right">Điểm</th>
    <th style="text-align:right">Nền %</th><th style="text-align:right">RS</th><th>Vì sao chưa đạt</th></tr></thead><tbody>
    ${pin.map(m=>`<tr><td class="sym">${esc(m.sym)}</td><td>${esc(m.sector) || '—'}</td>
      <td style="text-align:right">${vn(m.score)}</td><td style="text-align:right">${vn(m.base)}</td>
      <td style="text-align:right">${vn(m.rs)}</td>
      <td><span class="pill ${m.blocked?'DO':'VANG'}">${esc(m.note) || '—'}</span></td></tr>`).join('')}</tbody></table></div>

  <h2>Nhật ký thay đổi</h2>
  <div class="two">
    <div class="card"><h3 style="margin-top:0;color:var(--good)">Thêm vào</h3>
      ${W.added.length? '<table><thead><tr><th>Mã</th><th>Ngành</th><th style="text-align:right">Điểm</th><th style="text-align:right">Nền</th><th style="text-align:right">RS</th></tr></thead><tbody>'+
        W.added.map(a=>`<tr><td class="sym">${esc(a.sym)}</td><td>${esc(a.sector) || ''}</td><td style="text-align:right">${a.score}</td><td style="text-align:right">${vn(a.base)}%</td><td style="text-align:right">${vn(a.rs)}</td></tr>`).join('')+'</tbody></table>'
        : '<p style="margin:0">Không có mã nào mới vào.</p>'}</div>
    <div class="card"><h3 style="margin-top:0;color:var(--critical)">Loại ra</h3>
      ${W.removed.length? '<table><thead><tr><th>Mã</th><th>Lý do</th></tr></thead><tbody>'+
        W.removed.map(a=>`<tr><td class="sym">${esc(a.sym)}</td><td>${esc(a.why)}</td></tr>`).join('')+'</tbody></table>'
        : '<p style="margin:0">Không có mã nào bị loại.</p>'}</div>
  </div>

  ${nhatKyWatchlist(W)}
  ${nhatKyBCTC(W)}</div>`;
  let sk='score',sd=-1;
  function rend(){
    const rows=[...fit].sort((a,b)=>{const x=a[sk]??-1e9,y=b[sk]??-1e9;return (x>y?1:x<y?-1:0)*sd;});
    // chấm tím = lãi quý gần nhất đến từ hoạt động bất thường, xem kỹ trước khi mua
    const _tim = s2 => { const x=(D.lookup||{})[s2];
      return x && x.tim ? ` <span title="Đèn tím — ${esc(x.tim_vi) || ''}" style="color:var(--s7)">●</span>` : ''; };
    document.getElementById('wtb').innerHTML=rows.map(m=>`<tr>
      <td class="sym">${esc(m.sym)}${_tim(m.sym)}</td><td class="o-mo">${esc(m.sector) || ''}</td><td class="o-chinh" style="text-align:right">${vn(m.price)}</td>
      <td data-l="Điểm" class="odiem" style="text-align:right;font-weight:650;color:var(--text-primary);--d:${Math.min(100, m.score || 0)}%">${vn(m.score)}</td>
      <td class="o-an chiqt" style="text-align:right">${vn(m.fund)}<span class="muted">/55</span></td>
      <td class="o-an chiqt" style="text-align:right">${vn(m.tech)}<span class="muted">/50</span></td>
      <td class="o-an" style="text-align:right">${vn(m.base)}</td><td data-l="Sức mạnh giá" style="text-align:right">${vn(m.rs)}</td>
      <td class="o-an" style="text-align:right">${vn(m.gtgd20)}</td>
      <td style="text-align:right;font-weight:600" class="o-an ${(m.ordimb20||0)>=cpV('ordimb_min',1.4)?'pos':''}">${vn(m.ordimb20)}</td>
      <td data-l="ROE" style="text-align:right">${vn(m.roe)}%</td>
      <td style="text-align:right" class="o-an ${cls(m.rev_yoy||0)}">${m.rev_yoy==null?'—':(m.rev_yoy>=0?'+':'')+vn(m.rev_yoy)+'%'}</td>
      <td data-l="Lợi nhuận quý" style="text-align:right" class="${cls(m.npat_yoy||0)}">${m.npat_yoy==null?'—':(m.npat_yoy>=0?'+':'')+vn(m.npat_yoy)+'%'}</td>
      <td><span class="pill ${m.grade_score==='Cao'?'XANH':m.grade_score==='Khá'?'VANG':'CAM'}">${m.grade_score}</span>
          <span class="muted" style="font-size:11.5px">${m.grade_base}</span></td></tr>`).join('');
  }
  document.querySelectorAll('#wt thead th').forEach(th=>th.onclick=()=>{const k=th.dataset.k;if(!k)return;sd=(k===sk)?-sd:-1;sk=k;rend();});
  rend();
}

/* ---------- BỘ LỌC ---------- */
function pageScreener(root){
  const SC=D.screener||{rows:[]};
  const rows=SC.rows||[];
  root.innerHTML=`
  <h1>Bộ lọc cổ phiếu</h1>
  ${typeof obsSignalsSection==='function' ? obsSignalsSection() : ''}
  ${typeof obsWatch78Section==='function' ? obsWatch78Section() : ''}
  <h2>3. Các mã còn lại</h2>
  
  <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px">
    <input type="search" id="sq" placeholder="Tìm mã hoặc ngành…" style="min-width:220px">
    <select id="sf" aria-label="Ngành"><option value="">Mọi ngành</option></select>
    <select id="sg" aria-label="Hạng điểm"><option value="">Mọi hạng điểm</option><option>Cao</option><option>Khá</option><option>Vừa</option><option>Thấp</option></select>
    <select id="sb" aria-label="Loại nền"><option value="">Mọi loại nền</option><option>Chặt</option><option>Khá chặt</option><option>Okay</option><option>Rộng</option></select>
    <select id="sr" aria-label="Cổng rủi ro"><option value="">Cả bị chặn &amp; không</option><option value="ok">Chỉ mã qua cổng rủi ro</option><option value="no">Chỉ mã bị chặn</option></select>
    <select id="sw" aria-label="Danh sách theo dõi"><option value="">Tất cả</option><option value="wl">Chỉ mã trong watchlist</option></select>
  </div>
  <div class="grid kpis chiqt" id="skpi" style="margin-bottom:14px"></div>
  <div class="tblwrap"><table id="st"><thead><tr>
    <th data-k="sym">Mã</th><th data-k="sector">Ngành</th><th data-k="price" style="text-align:right">Giá</th>
    <th data-k="mktcap" style="text-align:right">Vốn hoá</th><th data-k="score" style="text-align:right">Điểm</th>
    <th data-k="fund" style="text-align:right">Cơ bản</th><th data-k="tech" style="text-align:right">Kỹ thuật</th>
    <th data-k="roe" style="text-align:right">ROE</th><th data-k="rev_yoy" style="text-align:right">DThu</th>
    <th data-k="npat_yoy" style="text-align:right">LNST</th><th data-k="icr" style="text-align:right">ICR</th>
    <th data-k="de" style="text-align:right">D/E</th><th data-k="base" style="text-align:right">Nền %</th>
    <th data-k="rs" style="text-align:right">RS</th><th data-k="gtgd20" style="text-align:right">GTGD</th>
    <th data-k="ordimb20" style="text-align:right">Dòng tiền</th><th>Cổng rủi ro</th></tr></thead><tbody id="stb"></tbody></table></div>
  `;
  const secs=[...new Set(rows.map(r=>r.sector))].sort();
  sf.innerHTML+=secs.map(s=>`<option>${s}</option>`).join('');
  const wl=new Set((D.watchlist?.members||[]).map(m=>m.sym));
  let sk='score',sd=-1;
  function rend(){
    const q=sq.value.toLowerCase();
    let R=rows.filter(r=>{
      if(q && !(r.sym+' '+r.sector).toLowerCase().includes(q)) return false;
      if(sf.value && r.sector!==sf.value) return false;
      if(sg.value && r.grade_score!==sg.value) return false;
      if(sb.value && r.grade_base!==sb.value) return false;
      if(sr.value==='ok' && r.blocked) return false;
      if(sr.value==='no' && !r.blocked) return false;
      if(sw.value==='wl' && !wl.has(r.sym)) return false;
      return true;});
    R.sort((a,b)=>{const x=a[sk]??-1e9,y=b[sk]??-1e9;return (x>y?1:x<y?-1:0)*sd;});
    stb.innerHTML=R.slice(0,400).map(r=>`<tr>
      <td class="sym">${esc(r.sym)}${wl.has(r.sym)?' <span class="pill XANH" style="font-size:10px">WL</span>':''}</td>
      <td>${esc(r.sector)}</td><td style="text-align:right">${vn(r.price)}</td>
      <td style="text-align:right">${r.mktcap? num(r.mktcap > 1e8 ? r.mktcap / 1e9 : r.mktcap)+' tỷ':'—'}</td>
      <td style="text-align:right;font-weight:650;color:var(--text-primary)">${vn(r.score)}</td>
      <td style="text-align:right">${vn(r.fund)}</td><td style="text-align:right">${vn(r.tech)}</td>
      <td style="text-align:right">${r.roe==null?'—':vn(r.roe)+'%'}</td>
      <td style="text-align:right" class="${cls(r.rev_yoy||0)}">${r.rev_yoy==null?'—':(r.rev_yoy>=0?'+':'')+vn(r.rev_yoy)+'%'}</td>
      <td style="text-align:right" class="${cls(r.npat_yoy||0)}">${r.npat_yoy==null?'—':(r.npat_yoy>=0?'+':'')+vn(r.npat_yoy)+'%'}</td>
      <td style="text-align:right" class="${(r.icr!=null&&r.icr<1.5)?'neg':''}">${vn(r.icr)}</td>
      <td style="text-align:right" class="${(r.de!=null&&r.de>4)?'neg':''}">${vn(r.de)}</td>
      <td style="text-align:right">${vn(r.base)}</td><td style="text-align:right">${vn(r.rs)}</td>
      <td style="text-align:right">${vn(r.gtgd20)}</td>
      <td style="text-align:right" class="${(r.ordimb20||0)>=1.2?'pos':''}">${vn(r.ordimb20)}</td>
      <td>${r.blocked?`<span class="pill DO">${r.block}</span>`:(r.warn?'<span class="pill VANG">Cờ vàng</span>':'<span class="pill XANH">Qua</span>')}</td></tr>`).join('');
    const pass=R.filter(r=>!r.blocked).length;
    skpi.innerHTML=kpi('Số mã',R.length,R.length>400?'hiện 400 dòng đầu':'')
      +kpi('Qua cổng rủi ro',pass, R.length? pct(pass/R.length):'')
      +kpi('Điểm ≥ 60', R.filter(r=>(r.score||0)>=60).length,'hạng Khá trở lên')
      +kpi('Nền chặt ≤12%', R.filter(r=>r.base!=null&&r.base<=12).length,'sẵn sàng cho điểm mua')
      +kpi('Dòng tiền ≥1,2', R.filter(r=>(r.ordimb20||0)>=1.2).length,'lệnh mua to hơn lệnh bán');
  }
  document.querySelectorAll('#st thead th').forEach(th=>th.onclick=()=>{const k=th.dataset.k;if(!k)return;sd=(k===sk)?-sd:-1;sk=k;rend();});
  ['sq','sf','sg','sb','sr','sw'].forEach(id=>document.getElementById(id).oninput=rend);
  rend();
}

/* ---------- CHUÔNG BÁO (ghi đè pageLive ở p3) ---------- */
function pageLive(root){
  // ⚠️ CO HAI HAM pageLive TRONG DU AN: mot o p3.js (BAN CU, da chet vi p8.js nap sau
  // nen ghi de) va ban nay. Sua nham file la khong thay gi thay doi ca — da vap mot lan.
  // Neu co live.json (trang chay tren web that) thi ve ban truc tiep.
  if (typeof LIVE !== 'undefined' && LIVE && LIVE.data) { pageLiveTrucTiep(root, LIVE.data); return; }
  const A=D.alerts||{alerts:[],counts:{},asof:'',light:'DO',scanned:0,universe:0};
  const last=D.regime[D.regime.length-1];
  const ICON={MUA:'🔴',SAP_DU:'🟠',THEO_DOI:'🟡',CHAN:'⚠️'};
  // bảng này chấm SAU phiên (A.asof), không phải "ngay bây giờ": tên mục nói đúng như vậy
  const NAME={MUA:'Đủ điều kiện mua',SAP_DU:'Sắp đủ',THEO_DOI:'Để mắt, còn thiếu nhiều',CHAN:'Tăng mạnh nhưng bị cổng rủi ro chặn'};
  const NGAN={MUA:'đủ điều kiện',SAP_DU:'sắp đủ',THEO_DOI:'để mắt',CHAN:'bị chặn'};
  const s1=(v,n=1)=>v==null||v===''||isNaN(v)?'—':(+v).toLocaleString('vi-VN',{maximumFractionDigits:n});
  const by=k=>A.alerts.filter(a=>a.level===k);
  root.innerHTML=`
  <h1>Chuông báo</h1>
  ${typeof bangLenhBan === 'function' ? bangLenhBan() : ''}

  <div class="card" style="display:flex;gap:26px;align-items:center;flex-wrap:wrap;margin-bottom:16px">
    <div><div class="muted" style="text-transform:uppercase;letter-spacing:.06em;font-weight:600;font-size:12px">Đèn thị trường</div>
      <div style="font-size:34px;font-weight:750;color:var(${LIGHTVAR[A.light||last.light]})">${LIGHTNAME[A.light||last.light].toUpperCase()}</div>
      <div class="muted">Cỡ vị thế × ${s1(A.size_mul,2)}</div></div>
    <div style="border-left:1px solid var(--line);padding-left:26px;display:grid;gap:9px">
      <div><span class="muted">G1 · chỉ số đều trọng số so MA200</span><br><b style="font-size:17px">${s1(last.g1,0)}</b>
        <span class="${last.g1>=(last.g1ma||0)?'pos':'neg'}">${last.g1ma?(last.g1>=last.g1ma?'trên':'dưới'):'—'} ${last.g1ma?s1(last.g1ma,0):''}</span></div>
      <div><span class="muted">G2 · VN-Index so MA50</span><br><b style="font-size:17px">${s1(last.vni)}</b>
        <span class="${last.vni>=(last.vma50||0)?'pos':'neg'}">${last.vma50?(last.vni>=last.vma50?'trên':'dưới'):'—'} ${last.vma50?s1(last.vma50):''}</span></div>
      <div><span class="muted">G3 · ngày phân phối / 25 phiên</span><br><b style="font-size:17px" class="${last.dd>=5?'neg':last.dd>=3?'':'pos'}">${last.dd}</b>
        <span class="muted"> · độ rộng ${pct(last.br50,0)} số mã trên MA50</span></div></div>
    <div style="border-left:1px solid var(--line);padding-left:26px">
      ${['MUA','SAP_DU','THEO_DOI','CHAN'].map(k=>`<div style="font-size:15px;margin:3px 0">${GON?`<i class="chm" style="background:var(${{MUA:'--accent',SAP_DU:'--serious',THEO_DOI:'--warn'}[k]||'--text-muted'})"></i>`:ICON[k]} <b>${(A.counts||{})[k]||0}</b> <span class="muted">${NGAN[k]}</span></div>`).join('')}
    </div>
  </div>

  ${['MUA','SAP_DU','THEO_DOI','CHAN'].map(k=>{
    const list=by(k);
    if(!list.length) return k==='MUA'&&!by('SAP_DU').length?`<h2>${ICON.MUA} Đủ điều kiện mua</h2><div class="card"><p style="margin:0">Phiên ${ddmm(D.asof)} chưa có mã nào đủ hoặc sắp đủ điều kiện.</p></div>`:k==='MUA'?`<h2>${ICON.MUA} Đủ điều kiện mua</h2><div class="card"><p style="margin:0">Phiên ${ddmm(D.asof)} chưa có mã nào đủ điều kiện.</p></div>`:'';
    return `<h2>${ICON[k]} ${NAME[k]} <span class="muted" style="font-size:15px;font-weight:400">(${list.length})</span></h2>
    ${list.length? `<div class="tblwrap" style="max-height:none"><table class="the"><thead><tr><th>Mã</th><th>Ngành</th>
      <th style="text-align:right">Giá</th><th style="text-align:right">%</th><th style="text-align:right">Vol/TB20</th>
      <th style="text-align:right">GTGD</th><th style="text-align:right">Nền</th><th style="text-align:right">Dòng tiền</th>
      <th style="text-align:right">Điểm</th><th>Điều kiện</th><th>Còn thiếu / ghi chú</th></tr></thead><tbody>
      ${list.map(a=>`<tr><td class="sym">${esc(a.sym)}${a.watchlist?' <span class="pill XANH" style="font-size:10px">WL</span>':''}</td>
        <td class="muted o-an">${esc(a.sector)}</td><td style="text-align:right" data-l="Giá">${s1(a.price,2)}</td>
        <td style="text-align:right;font-weight:650" class="o-chinh ${cls(a.pct)}">${a.pct>=0?'+':''}${s1(a.pct,2)}%</td>
        <td style="text-align:right" data-l="Khối lượng">${s1(a.volr,2)}×</td>
        <td style="text-align:right" data-l="Giao dịch">${s1(a.gtgd)} tỷ</td>
        <td style="text-align:right" data-l="Nền">${s1(a.base)}%</td>
        <td style="text-align:right" class="${(a.ordimb||0)>=1.2?'pos':''}" data-l="Mua ÷ bán">${a.ordimb!=null?s1(a.ordimb,2):(a.ordimb_prev!=null?'<span class="muted">'+s1(a.ordimb_prev,2)+' (hôm qua)</span>':'—')}</td>
        <td style="text-align:right;color:var(--text-primary);font-weight:640" data-l="Điểm">${s1(a.score)}</td>
        <td>${Object.entries(a.cond).map(([kk,v])=>`<span class="ck ${v?'y':'n'}" title="${kk}" style="display:inline-grid;margin-right:2px">${v?'✓':'✕'}</span>`).join('')}</td>
        <td class="muted" style="font-size:12.5px">${a.blocked? '<span class="pill DO">'+a.block+'</span>' : (a.level==='SAP_DU'&&a.need&&a.need.length? a.need.join(' · ').replace(/(\d)\.(\d+)(?= tỷ)/g,'$1,$2') : (a.missing&&a.missing.length? 'thiếu: '+a.missing.join(', ') : '—'))}${a.locked?' <span class="pill CAM">trần cứng, khó khớp</span>':''}</td></tr>`).join('')}
      </tbody></table></div>`
    : `<div class="card"><p style="margin:0">Không có mã nào ở mức này tại lần quét gần nhất.</p></div>`}`;
  }).join('')}

  <h2>Danh mục hệ thống đang mở</h2>
  <div class="card" id="openbox"></div>`;
  if (typeof chamMau === 'function') chamMau(root);
  const ob=document.getElementById('openbox');
  ob.innerHTML = D.open_positions.length
    ? '<table><thead><tr><th>Mã</th><th>Ngành</th><th>Ngày mua</th><th style="text-align:right">Giá vốn</th><th style="text-align:right">Hiện tại</th><th style="text-align:right">Lãi/lỗ</th></tr></thead><tbody>'+
      D.open_positions.map(p=>`<tr><td class="sym">${esc(p.sym)}</td><td>${esc(p.sector)}</td><td>${p.entry}</td><td style="text-align:right">${p.entry_raw && p.entry_raw > 0 ? (p.entry_raw).toLocaleString("vi-VN") : p.entry_px}</td><td style="text-align:right">${p.last}</td><td style="text-align:right" class="${cls(p.pnl)}">${p.pnl>=0?'+':''}${p.pnl}%</td></tr>`).join('')+'</tbody></table>'
    : `<p style="margin:0">Không có vị thế nào đang mở. Đèn thị trường đang <b style="color:var(${LIGHTVAR[last.light]})">${LIGHTNAME[last.light]}</b> — hệ thống giữ tiền mặt và chờ.</p>`;
}

/* Lich su watchlist theo ngay. Truoc day trang chi co hai o "hom nay" — ma
   `data/watchlist_state.json` lai khong duoc commit nguoc ve repo, nen moi lan
   chay lai so sanh voi anh chup dong bang tu 30/08 va "hom nay" khong bao gio
   doi. Nay state di ve tu repo public moi lan chay va watchlist.py dang ca
   `log`, nen cho no mot cai bang thuc su. */
/* Mã đổi trạng thái vì QUÝ BÁO CÁO MỚI vào bộ máy (09/10/2026). Mùa báo cáo cả
   trăm mã cùng sang quý mới — chỉ liệt kê mã ĐỔI gì đó (điểm, cổng rủi ro, đèn tím,
   vào/ra danh sách), còn lại chỉ đếm. 30 ngày gần nhất. */
function nhatKyBCTC(W){
  const G=(W&&W.bctc_log)||[];
  if(!G.length) return '';
  const moc=G[0].date, tu=new Date(new Date(moc).getTime()-30*864e5).toISOString().slice(0,10);
  const gan=G.filter(g=>g.date>=tu), doi=gan.filter(g=>g.doi&&g.doi.length);
  const lop=t=>/chặn \(|ra khỏi|tím bật/.test(t)?'neg':/qua$|vào /.test(t)?'pos':'';
  return `
  <h3 style="margin-top:26px">Đổi do báo cáo tài chính mới</h3>
  <p class="muted" style="margin:0 0 8px;font-size:13px">30 ngày qua ${gan.length} mã chuyển sang quý báo cáo mới;
    ${doi.length} mã đổi trạng thái vì số mới (bên dưới). Mã đang cầm KHÔNG bị bán vì báo cáo — luật bán chỉ theo giá.</p>
  ${doi.length?`<div class="card tblwrap"><table><thead><tr>
    <th>Phiên</th><th>Mã</th><th>Quý</th><th>Thay đổi</th></tr></thead><tbody>
    ${doi.slice(0,120).map(g=>`<tr><td>${esc(g.date)}</td><td class="sym">${esc(g.sym)}</td>
      <td class="muted" style="white-space:nowrap">${esc(g.tu)} → ${esc(g.den)}</td>
      <td>${g.doi.map(t=>`<span class="${lop(t)}">${esc(t)}</span>`).join(' · ')}</td></tr>`).join('')}
  </tbody></table></div>`:''}`;
}

function nhatKyWatchlist(W){
  const G=(W&&W.log)||[];
  if(!G.length) return '';
  const ten=s=>`<span class="sym">${esc(s)}</span>`;
  return `
  <h3 style="margin-top:26px">Lịch sử ${G.length} phiên gần nhất</h3>
  <div class="card tblwrap"><table><thead><tr>
    <th>Phiên</th><th>Thêm vào</th><th>Loại ra</th>
    <th style="text-align:right">Quy mô</th></tr></thead><tbody>
    ${G.map(g=>`<tr>
      <td>${esc(g.date)}</td>
      <td class="pos">${(g.added&&g.added.length)? g.added.map(ten).join(' · ') : '<span class="muted">—</span>'}</td>
      <td class="neg">${(g.removed&&g.removed.length)? g.removed.map(ten).join(' · ') : '<span class="muted">—</span>'}</td>
      <td style="text-align:right">${g.size??'—'}</td></tr>`).join('')}
  </tbody></table></div>`;
}
