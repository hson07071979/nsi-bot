# -*- coding: utf-8 -*-
"""Kiểm định chất lượng (QA) hồ sơ doanh nghiệp — quét cơ học, có thể chạy lại.

Chạy:  python3 -I audit_ho_so.py <port-data root> <out.json> [--asof YYYY-MM-DD] [--quy-moi Q3/26]

Đầu vào (chỉ đọc): <root>/port/ho_so/*.json, <root>/port/ho_so/nganh/*.json, <root>/port/luan_diem/*.json,
<root>/port/state/so_ho_so.json, <root>/port/state/vi_mo/moi_nhat.json.
Chỉ dùng thư viện chuẩn. Không ghi gì vào <root>.

Mỗi hồ sơ qua 4 cổng theo thứ tự; trạng thái = cổng đầu tiên trượt:
  C (nội dung)  trượt -> NEEDS_REWRITE
  E (bằng chứng) trượt -> NEEDS_EVIDENCE
  T (độ mới)    trượt -> STALE
  qua cả 3      -> QA_PASS
Tất cả các cờ đều được ghi lại (không chỉ cờ của cổng đầu tiên trượt).
Scanner KHÔNG kiểm chứng số liệu với nguồn gốc; nó chỉ đo cấu trúc, độ dài, từ khoá, kỳ, nguồn khai báo, trùng lặp.
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

# ------------------------------------------------------------------ tham số rubric (hiện tường minh)
ASOF = '2026-11-12'
QUY_MOI = 'Q3/26'           # quý BCTC gần nhất cần phản ánh
MAX_TUOI_NGAY = 45          # cap_nhat cũ hơn số ngày này -> STALE
MIN_LEN = {                 # độ dài tối thiểu (ký tự) mỗi mục bắt buộc
    'lam_gi': 200, 'tien_tu_dau': 120, 'vi_mo_xuong': 150, 'vi_mo_nguoc': 80,
    'chuoi_gia_tri.dau_vao': 40, 'chuoi_gia_tri.dau_ra': 40, 'chuoi_gia_tri.vi_tri': 40,
    'chuoi_gia_tri.khac_doi_thu': 80,
}
MIN_BIEN = 2                # số biến vĩ mô nhạy tối thiểu
MIN_KENH = 20               # độ dài tối thiểu mỗi kênh truyền dẫn
BOILER_MAX = 0.30           # tỉ lệ ký tự nằm trong cụm câu trùng (>=3 mã) tối đa
BOILER_MIN_MA = 3           # một cụm là boilerplate khi xuất hiện ở >= 3 mã
JACCARD = 0.70              # ngưỡng giống nhau (shingle 3 từ)
SHINGLE = 3
SO_KHONG_KY_MAX = 1         # số câu có số liệu nhưng không có kỳ tối đa
SIEU_MAX = 1                # số câu "hàng đầu/lớn nhất/độc quyền..." không có số tối đa
FIN_MIN = 3                 # số nhóm chất lượng tài chính tối thiểu (trên 4)

TEXT_FIELDS = ['lam_gi', 'tien_tu_dau', 'chuoi_gia_tri.dau_vao', 'chuoi_gia_tri.dau_ra', 'chuoi_gia_tri.vi_tri',
               'chuoi_gia_tri.khac_doi_thu', 'vi_mo_xuong', 'vi_mo_nguoc']

# ------------------------------------------------------------------ từ khoá đặc thù ngành
# mỗi ngành: (các nhóm bắt buộc phải có >=1 từ, số nhóm tối thiểu phải đạt, các nhóm BẮT BUỘC theo chỉ số)
_SX = ([r'công suất|sản lượng|\btấn\b|nhà máy|\bmw\b', r'capex|mở rộng|nhà máy mới|dự án|đầu tư (?:mới|thêm|nâng)',
        r'biên gộp|biên lợi nhuận gộp|giá vốn|chi phí nguyên liệu|biên lãi gộp', r'giá bán|giá đầu ra|giá xuất khẩu|giá thành'],
       3, [2])
SECTOR_RULES = {
    'ngan-hang': ([r'\bnim\b|biên lãi ròng', r'nợ xấu|\bnpl\b', r'\bcasa\b|không kỳ hạn|huy động|chi phí vốn',
                   r'trích lập|bao phủ|\bcar\b|an toàn vốn'], 4, [0, 1, 2]),
    'chung-khoan': ([r'margin|cho vay ký quỹ|ký quỹ|cho vay', r'fvtpl|tự doanh', r'môi giới|thị phần',
                     r'thanh khoản|giá trị giao dịch|thanh khoản thị trường'], 3, [0, 1]),
    'bds-nha-o': ([r'presales|bán hàng|mở bán|hợp đồng bán|doanh số bán', r'bàn giao', r'quỹ đất|\bha\b|hecta',
                   r'người mua trả tiền trước|tiền khách (?:hàng )?trả trước|nhận trước|tồn kho', r'pháp lý'], 4, [0, 1, 2]),
    'bds-khu-cong-nghiep': ([r'cho thuê|ha cho thuê|diện tích', r'quỹ đất|\bha\b', r'\bfdi\b',
                             r'giá thuê|doanh thu chưa thực hiện|một lần|phân bổ'], 3, [0, 1]),
    'bds-cho-thue': ([r'lấp đầy|tỷ lệ thuê', r'giá thuê', r'diện tích|m2|m²|\bsàn\b', r'nợ vay|\bvay\b'], 3, [0]),
    'bao-hiem': ([r'phí bảo hiểm|doanh thu phí', r'bồi thường|combined', r'đầu tư|trái phiếu|tiền gửi', r'dự phòng'], 3, [0]),
    'dien-khi': ([r'công suất|\bmw\b', r'sản lượng|kwh', r'giá điện|\bqc\b|thị trường điện|giá bán',
                  r'thủy văn|\bkhí\b|\bthan\b|nhiên liệu'], 3, []),
    'xay-dung': ([r'backlog|giá trị hợp đồng|hợp đồng|tồn đọng|trúng thầu|giá trị còn lại', r'biên gộp|biên',
                  r'đầu tư công|dự án', r'phải thu|dòng tiền'], 3, [0]),
    'ban-le': ([r'cửa hàng', r'cửa hàng hiện hữu|same.store|doanh thu bình quân|doanh thu (?:mỗi|trên) cửa hàng',
                r'biên gộp', r'tồn kho'], 3, [0]),
    'cang-logistics': ([r'sản lượng|\bteu\b|hàng qua cảng|container', r'công suất', r'giá cước|cước|phí',
                        r'capex|cảng mới|\btàu\b|đầu tư'], 3, [0]),
    'ha-tang-giao-thong': ([r'\bbot\b|thu phí|lưu lượng|hành khách|lượt khách', r'công suất|nâng cấp|dự án',
                            r'nợ vay|\bvay\b|lãi vay|\boda\b', r'hợp đồng|nhượng quyền|giá dịch vụ|phí'], 3, [0]),
    'hang-khong-du-lich': ([r'hành khách|lượt khách', r'nhiên liệu|\bjet\b|giá dầu|brent',
                            r'tàu bay|máy bay|đội bay|ghế|công suất', r'giá vé|doanh thu/khách|yield'], 3, [0]),
    'cong-nghe': ([r'ký mới|hợp đồng|backlog', r'nước ngoài|thị trường', r'nhân sự|kỹ sư|lao động', r'biên'], 3, [0]),
    'trang-suc': ([r'giá vàng|\bvàng\b', r'cửa hàng', r'biên gộp', r'tồn kho'], 3, [0]),
}
for _s in ['thep', 'phan-bon-hoa-chat', 'cao-su', 'vat-lieu-khac', 'thiet-bi-dien', 'det-may', 'thuc-pham',
           'thuc-pham-sua', 'chan-nuoi', 'thuy-san', 'duoc', 'o-to', 'dau-khi']:
    SECTOR_RULES[_s] = _SX
TAI_CHINH = {'ngan-hang', 'chung-khoan', 'bao-hiem'}

FIN_GROUPS = {
    'dong_tien': r'dòng tiền|tiền mặt|\bocf\b|thu tiền|tiền thu',
    'no_vay': r'nợ vay|\bvay\b|đòn bẩy|nợ/vốn|trái phiếu|lãi vay',
    'no_vay_tc': r'\bcar\b|an toàn vốn|vốn chủ|\bldr\b|đòn bẩy|tăng vốn|vốn điều lệ|cho vay/vốn',
    'chat_luong_ln': r'một lần|bất thường|không đều|thu nhập khác|chất lượng lợi nhuận|hoàn nhập|lãi tỷ giá|lỗ tỷ giá|'
                     r'thanh lý|chuyển nhượng|lãi/lỗ tồn kho|đột biến',
    'so_huu': r'cổ đông|sở hữu|nhà nước|nước ngoài nắm|\broom\b|công ty mẹ|tập đoàn mẹ|\bnắm\b',
}

PERIOD_RE = re.compile(
    r'q[1-4]\s*/\s*\d{2,4}|quý\s*\d|quý (?:gần nhất|này|trước|tới)|\d+ tháng(?: đầu)? (?:năm )?20\d\d|\b\d+ tháng\b|'
    r'nửa đầu|năm 20\d\d|\b20\d\d\b|tháng \d{1,2}|cuối (?:quý|năm|tháng)|4 quý|đầu năm|\b\d{1,2}/\d{1,2}\b|ttm|'
    r'so cùng kỳ|cùng kỳ|kế hoạch|hiện (?:nay|tại)', re.I)
NUM_RE = re.compile(r'(?<![\w/])[-+−]?\d+(?:[.,]\d+)*\s*(?:%|tỷ|triệu|nghìn|ngàn|lần|usd|đô|tấn|teu|mw|kwh|ha\b|'
                    r'cửa hàng|căn|điểm|ngày|đồng|m2|km|chiếc|lượt|khách)?', re.I)
SIEU_RE = re.compile(r'(?<!ngân )hàng đầu(?! tư)|lớn nhất|đầu ngành|số 1|số một|độc quyền|dẫn đầu|mạnh nhất|tốt nhất|vượt trội', re.I)
PENDING_RE = re.compile(r'kiến thức nền|cần đối chiếu', re.I)
SRC_PERIOD_RE = re.compile(r'q[1-4]\s*/\s*\d{2,4}|quý\s*\d|\b\d{1,2}/20\d\d\b|\b\d{1,2}/\d{1,2}\b|20\d\d', re.I)
MEDIA_RE = re.compile(r'cafef|vietstock|dân trí|elibook|vnexpress|thời báo|tạp chí|báo |znews|mekong|diễn đàn|'
                      r'chuyển động|người quan sát|kinh tế chứng khoán|dnse|bovagau|vneconomy|tuổi trẻ|thanh niên', re.I)
BROKER_RE = re.compile(r'research|vietcap|\bssi\b|vdsc|\bmbs\b|\bhsc\b|\bacbs\b|\bvnd\b|kbsv|\bbsc\b|yuanta|mirae', re.I)
PRIMARY_RE = re.compile(r'công bố|báo cáo thường niên|nghị quyết|đhđcđ|bctc|báo cáo kqkd|báo cáo 9 tháng|cbtt', re.I)
INTERNAL_RE = re.compile(r'^nsi\b|luận điểm|claude', re.I)
SELF_MISSING_RE = re.compile(r'NSI chưa có số BCTC|chưa có số liệu|chưa có số', re.I)
CROSSREF_RE = re.compile(r'^\s*Như\s+(?:[A-Z]{3}\b|cả ngành)', re.U)
TICKER_RE = re.compile(r'\b[A-Z][A-Z0-9]{2}\b')


def rj(p, d=None):
    try:
        with open(p, encoding='utf-8') as f:
            return json.load(f)
    except Exception:  # noqa: BLE001
        return d


def get(d, path):
    for k in path.split('.'):
        d = d.get(k) if isinstance(d, dict) else None
    return d


def qkey(q):
    m = re.match(r'Q([1-4])/(\d{2,4})$', str(q or '').strip())
    if not m:
        return None
    y = int(m.group(2))
    return (y + 2000 if y < 100 else y) * 10 + int(m.group(1))


def sentences(t):
    t = (t or '').replace('\n', ' ')
    out = [s.strip(' .;') for s in re.split(r'(?<=[.;!?])\s+(?=[^\d])', t)]
    return [s for s in out if len(s) >= 3]


def norm(s, mask=False):
    s = s.lower()
    if mask:
        s = re.sub(r'\d+(?:[.,]\d+)*', '#', s)
    s = re.sub(r'[^\w#%]+', ' ', s)
    return s.split()


def shingles(words):
    if len(words) < SHINGLE:
        return {' '.join(words)}
    return {' '.join(words[i:i + SHINGLE]) for i in range(len(words) - SHINGLE + 1)}


def full_text(h):
    parts = [get(h, f) or '' for f in TEXT_FIELDS]
    parts += [str(b.get('kenh') or '') for b in h.get('bien') or [] if isinstance(b, dict)]
    parts += [h.get('mo_hinh') or '']
    return ' \n '.join(parts)


def classify_src(s):
    if PENDING_RE.search(s):
        return 'PENDING'
    if INTERNAL_RE.search(s.strip()):
        return 'INTERNAL'
    if BROKER_RE.search(s):
        return 'SECONDARY_BROKER'
    if MEDIA_RE.search(s):
        return 'SECONDARY_MEDIA'
    if PRIMARY_RE.search(s):
        return 'PRIMARY_DECLARED'
    return 'UNCLASSIFIED'


# ------------------------------------------------------------------ cụm trùng lặp
def clusters(items, mask):
    """items: list of (ma, field, sentence). Union-find các câu giống nhau (Jaccard shingle >= JACCARD)."""
    sh = [shingles(norm(s, mask)) for _, _, s in items]
    idx = defaultdict(list)
    for i, S in enumerate(sh):
        for g in S:
            idx[g].append(i)
    par = list(range(len(items)))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for i, S in enumerate(sh):
        cand = Counter()
        for g in S:
            if len(idx[g]) > 400:       # shingle quá phổ biến, bỏ để tránh nổ
                continue
            for j in idx[g]:
                if j > i:
                    cand[j] += 1
        for j, inter in cand.items():
            if inter / (len(S) + len(sh[j]) - inter) >= JACCARD:
                a, b = find(i), find(j)
                if a != b:
                    par[b] = a
    groups = defaultdict(list)
    for i in range(len(items)):
        groups[find(i)].append(i)
    out = []
    for mem in groups.values():
        mas = sorted({items[i][0] for i in mem})
        if len(mas) >= BOILER_MIN_MA:
            out.append(dict(so_ma=len(mas), ma=mas, truong=sorted({items[i][1] for i in mem}),
                            mau=items[mem[0]][2][:220], _idx=mem))
    out.sort(key=lambda c: -c['so_ma'])
    return out


# ------------------------------------------------------------------ chấm một hồ sơ
def score(h, sectors, thesis, macro_keys, known, boiler_share, boiler_share_mask, asof, quy_moi):
    ma = h['ma']
    slug = h.get('nganh_slug')
    txt = full_text(h)
    low = txt.lower()
    C, E, T, INFO = [], [], [], []
    chk = {}

    # --- C1 mục bắt buộc + độ dài
    lens = {}
    for f, n in MIN_LEN.items():
        v = get(h, f)
        lens[f] = len(v) if isinstance(v, str) else 0
        if not isinstance(v, str) or not v.strip():
            C.append(f'thiếu mục {f}')
        elif len(v) < n:
            C.append(f'{f} quá ngắn ({len(v)}<{n} ký tự)')
    chk['do_dai'] = lens
    bien = [b for b in h.get('bien') or [] if isinstance(b, dict)]
    if len(bien) < MIN_BIEN:
        C.append(f'bien chỉ có {len(bien)} biến (<{MIN_BIEN})')
    ngan = [b.get('bien') for b in bien if len(str(b.get('kenh') or '')) < MIN_KENH or not b.get('tre')]
    if ngan:
        C.append('bien thiếu kenh/tre: ' + ', '.join(map(str, ngan)))
    la = [b.get('bien') for b in bien if b.get('bien') not in macro_keys]
    if la:
        INFO.append('biến không có trong sổ vĩ mô (UI hiện "chưa có số"): ' + ', '.join(map(str, la)))
    chk['so_bien'] = len(bien)
    if slug not in sectors:
        C.append(f'nganh_slug "{slug}" không có file ngành')

    # --- C2 dẫn chiếu thay cho nội dung
    for f in TEXT_FIELDS:
        v = get(h, f) or ''
        if CROSSREF_RE.search(v):
            (C if len(v) < 60 else INFO).append(f'{f} chép/dẫn chiếu thay vì viết riêng: "{v[:60]}"')

    # --- C3 đặc thù ngành
    rule = SECTOR_RULES.get(slug)
    if rule:
        groups, need, must = rule
        hit = [bool(re.search(g, low)) for g in groups]
        chk['nganh_nhom_dat'] = f'{sum(hit)}/{len(groups)}'
        miss_must = [groups[i].split('|')[0].replace('\\b', '') for i in must if not hit[i]]
        if sum(hit) < need or miss_must:
            C.append(f'thiếu nội dung đặc thù ngành {slug}: đạt {sum(hit)}/{len(groups)} nhóm (cần {need})'
                     + (f'; thiếu nhóm bắt buộc: {", ".join(miss_must)}' if miss_must else ''))
    else:
        chk['nganh_nhom_dat'] = 'không có luật'
        INFO.append(f'chưa có luật từ khoá cho ngành {slug}')

    # --- C4 chất lượng tài chính
    keys = ['dong_tien', 'no_vay_tc' if slug in TAI_CHINH else 'no_vay', 'chat_luong_ln', 'so_huu']
    fin = {k: bool(re.search(FIN_GROUPS[k], low)) for k in keys}
    chk['tai_chinh'] = fin
    if sum(fin.values()) < FIN_MIN:
        C.append(f'thiếu nội dung chất lượng tài chính: đạt {sum(fin.values())}/4 '
                 f'(thiếu {", ".join(k for k, v in fin.items() if not v)})')

    # --- C5 trùng lặp
    chk['ty_le_trung'] = round(boiler_share, 3)
    chk['ty_le_trung_mau_so'] = round(boiler_share_mask, 3)
    if boiler_share > BOILER_MAX:
        C.append(f'{boiler_share:.0%} văn bản trùng câu với >= {BOILER_MIN_MA} hồ sơ khác')
    if boiler_share_mask > BOILER_MAX:
        INFO.append(f'{boiler_share_mask:.0%} văn bản là khuôn mẫu (trùng khi che số)')

    # --- E1 nguồn
    src = [str(s) for s in h.get('nguon') or []]
    cls = [classify_src(s) for s in src]
    chk['nguon_loai'] = dict(Counter(cls))
    dated = [s for s in src if SRC_PERIOD_RE.search(s) and not PENDING_RE.search(s)]
    ext = [s for s, c in zip(src, cls) if c in ('PRIMARY_DECLARED', 'SECONDARY_MEDIA', 'SECONDARY_BROKER')]
    ext_dated = [s for s in ext if SRC_PERIOD_RE.search(s)]
    if not src:
        E.append('không có nguon')
    if not dated:
        E.append('không nguồn nào có kỳ/ngày')
    if not ext_dated:
        E.append('không có nguồn bên ngoài (BCTC/công bố/báo/CTCK) kèm ngày — chỉ NSI nội bộ hoặc "kiến thức nền"')
    if any(c == 'PENDING' for c in cls):
        E.append('nguồn tự nhận "kiến thức nền — cần đối chiếu" (SOURCE_PENDING)')
    lech = []
    for s in src:
        tk = (set(TICKER_RE.findall(s)) & known) - {ma}
        if len(tk) >= 2 and ma not in s:
            lech.append(s)
    if lech:
        E.append('nguồn ghi cho mã khác (chép từ hồ sơ khác): "' + lech[0][:90] + '"')
    art = re.search(r'không có số\s*%|\bNone\b|\bnull\b|\bNaN\b|\bundefined\b|\{[a-z_]+\}', txt)
    if art:
        E.append(f'lỗi điền khuôn mẫu: "...{txt[max(0, art.start() - 40):art.end()]}"')
    if SELF_MISSING_RE.search(txt.replace('không có số%', '')):
        E.append('hồ sơ tự ghi "NSI chưa có số BCTC" — thiếu số liệu nền')

    # --- E2 số không kỳ, siêu ngữ không số
    no_period, sieu, n_num = [], [], 0
    for f in TEXT_FIELDS:
        for s in sentences(get(h, f) or ''):
            nums = [m.group(0) for m in NUM_RE.finditer(s) if not re.fullmatch(r'(19|20)\d\d', m.group(0).strip())]
            nums = [x for x in nums if re.search(r'\d', x)]
            if nums:
                n_num += 1
                if not PERIOD_RE.search(s):
                    no_period.append(f'{f}: "{s[:140]}"')
            elif SIEU_RE.search(s):
                sieu.append(f'{f}: "{s[:140]}"')
    chk['cau_co_so'] = n_num
    chk['cau_so_khong_ky'] = no_period
    chk['sieu_ngu_khong_so'] = sieu
    if len(no_period) > SO_KHONG_KY_MAX:
        E.append(f'{len(no_period)} câu có số liệu nhưng không có kỳ')
    if len(sieu) > SIEU_MAX:
        E.append(f'{len(sieu)} câu khẳng định vị thế ("hàng đầu/lớn nhất/độc quyền") không có số')
    if n_num == 0:
        E.append('không có câu nào có số liệu')

    # --- E3 trộn kỳ: hồ sơ ghi quy cũ nhưng văn bản có số của kỳ mới hơn (quy không còn mô tả đúng nội dung)
    q = h.get('quy')
    if qkey(q) is not None and qkey(q) < qkey(quy_moi):
        m = re.search(r'9 tháng(?: đầu)?(?: năm)? 2026|quý 3(?:/2026)?|Q3/2?0?26|tháng (?:9|10)(?:/2026)?', txt)
        if m:
            INFO.append(f'trộn kỳ: quy={q} nhưng văn bản có "{m.group(0)}"')

    # --- T độ mới
    qk, qm = qkey(q), qkey(quy_moi)
    if qk is None:
        T.append(f'quy trống/không đọc được ({q!r}) — không biết hồ sơ phản ánh BCTC kỳ nào')
    elif qk < qm:
        T.append(f'quy {q} cũ hơn quý mới nhất {quy_moi}')
    try:
        tuoi = (dt.date.fromisoformat(asof) - dt.date.fromisoformat(str(h.get('cap_nhat')))).days
    except ValueError:
        tuoi = None
        T.append(f'cap_nhat không hợp lệ ({h.get("cap_nhat")!r})')
    chk['tuoi_ngay'] = tuoi
    if tuoi is not None and tuoi > MAX_TUOI_NGAY:
        T.append(f'cap_nhat {h.get("cap_nhat")} cũ {tuoi} ngày (>{MAX_TUOI_NGAY})')

    # --- luận điểm (thông tin, không chặn cổng v1)
    ld = None
    if thesis:
        tc = thesis.get('the_catalyst') or {}
        ld = dict(trang_thai=thesis.get('trang_thai'), quy_bctc=thesis.get('quy_bctc'), cap_nhat=thesis.get('cap_nhat'),
                  so_kiem_chung=len(thesis.get('kiem_chung') or []),
                  co_vo_hieu=len(str(thesis.get('vo_hieu') or '')) >= 30,
                  co_vo_hieu_gia=bool(thesis.get('vo_hieu_gia')),
                  co_catalyst=bool(tc.get('catalyst')), so_moc_quy=len(tc.get('moc_quy') or []),
                  so_muc_tieu=len(thesis.get('muc_tieu') or []),
                  so_luan_diem=len(thesis.get('luan_diem') or []))
        if thesis.get('quy_bctc') and q and thesis.get('quy_bctc') != q:
            INFO.append(f'luận điểm dùng {thesis.get("quy_bctc")} nhưng hồ sơ ghi {q}')
        miss = [k for k, v in (('kiem_chung', ld['so_kiem_chung']), ('vo_hieu', ld['co_vo_hieu']),
                               ('catalyst', ld['co_catalyst'])) if not v]
        if miss:
            INFO.append('luận điểm thiếu: ' + ', '.join(miss))
    else:
        INFO.append('không có file luận điểm')

    # --- khoảng trống schema v2 (không chặn cổng v1; hồ sơ v1 không có chỗ chứa)
    v2 = [k for k in ('loi_the', 'hanh_trinh', 'du_an', 'so_lieu', 'tai_chinh', 'so_huu', 'catalyst', 'phan_bien',
                      'vo_hieu', 'review', 'qa') if k not in h]

    status = 'NEEDS_REWRITE' if C else 'NEEDS_EVIDENCE' if E else 'STALE' if T else 'QA_PASS'
    return dict(ma=ma, ten=h.get('ten'), nganh_slug=slug, quy=q, cap_nhat=h.get('cap_nhat'), trang_thai_qa=status,
                ly_do=dict(noi_dung=C, bang_chung=E, do_moi=T, thong_tin=INFO), kiem=chk, luan_diem=ld,
                thieu_v2=v2)


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    root, out = argv[1], argv[2]
    asof, quy_moi = ASOF, QUY_MOI
    if '--asof' in argv:
        asof = argv[argv.index('--asof') + 1]
    if '--quy-moi' in argv:
        quy_moi = argv[argv.index('--quy-moi') + 1]
    port = os.path.join(root, 'port')
    hs, khac = {}, []
    for p in sorted(glob.glob(os.path.join(port, 'ho_so', '*.json'))):
        d = rj(p)
        if isinstance(d, dict) and d.get('ma'):
            hs[str(d['ma']).upper()] = d
        else:
            khac.append(os.path.basename(p))
    sectors = {}
    for p in sorted(glob.glob(os.path.join(port, 'ho_so', 'nganh', '*.json'))):
        d = rj(p) or {}
        sectors[d.get('slug') or os.path.splitext(os.path.basename(p))[0]] = d
    theses = {}
    for p in sorted(glob.glob(os.path.join(port, 'luan_diem', '*.json'))):
        d = rj(p)
        if isinstance(d, dict) and d.get('ma'):
            theses[str(d['ma']).upper()] = d
    vmvn = (rj(os.path.join(port, 'ho_so', 'vi_mo_vn.json'), {}) or {}).get('bien') or {}
    vm = (rj(os.path.join(port, 'state', 'vi_mo', 'moi_nhat.json'), {}) or {}).get('bien') or {}
    macro_keys = set(vmvn) | set(vm) | {'thanh_khoan_ck_vn'}   # thanh_khoan_ck_vn do ho_so.py tự tính
    ledger = rj(os.path.join(port, 'state', 'so_ho_so.json'), []) or []

    # câu theo mã (chỉ các trường văn bản; kenh tách riêng)
    items = [(ma, f, s) for ma, h in hs.items() for f in TEXT_FIELDS for s in sentences(get(h, f) or '')
             if len(norm(s)) >= 5]
    cl_raw = clusters(items, mask=False)
    cl_mask = clusters(items, mask=True)

    def share(cl):
        flag = set()
        for c in cl:
            flag.update(c['_idx'])
        tot, dup = Counter(), Counter()
        for i, (ma, _, s) in enumerate(items):
            tot[ma] += len(s)
            if i in flag:
                dup[ma] += len(s)
        return {ma: dup[ma] / tot[ma] if tot[ma] else 0.0 for ma in hs}
    sh_raw, sh_mask = share(cl_raw), share(cl_mask)

    # kenh trùng nguyên văn
    kenh = defaultdict(set)
    for ma, h in hs.items():
        for b in h.get('bien') or []:
            if isinstance(b, dict) and b.get('kenh'):
                kenh[(b.get('bien'), str(b['kenh']).strip())].add(ma)
    kenh_dup = sorted(([k[0], k[1], sorted(v)] for k, v in kenh.items() if len(v) >= BOILER_MIN_MA), key=lambda x: -len(x[2]))
    # trường trùng nguyên văn
    fdup = defaultdict(set)
    for ma, h in hs.items():
        for f in TEXT_FIELDS:
            v = (get(h, f) or '').strip()
            if v:
                fdup[(f, v)].add(ma)
    field_dup = [dict(truong=k[0], noi_dung=k[1][:160], ma=sorted(v)) for k, v in fdup.items() if len(v) >= 2]

    res = [score(h, sectors, theses.get(ma), macro_keys, set(hs) | set(theses), sh_raw[ma], sh_mask[ma], asof, quy_moi)
           for ma, h in sorted(hs.items())]
    st = Counter(r['trang_thai_qa'] for r in res)
    gate = Counter()
    for r in res:
        for g in ('noi_dung', 'bang_chung', 'do_moi'):
            if r['ly_do'][g]:
                gate[g] += 1
    reason = Counter()
    for r in res:
        for g in ('noi_dung', 'bang_chung', 'do_moi'):
            for x in r['ly_do'][g]:
                reason[re.sub(r'\(.*?\)|"[^"]*"|\d+', '…', x)[:110]] += 1
    src_all = Counter(classify_src(str(s)) for h in hs.values() for s in h.get('nguon') or [])
    uu_tien = [dict(ma=r['ma'], trang_thai_luan_diem=r['luan_diem']['trang_thai'], trang_thai_qa=r['trang_thai_qa'],
                    so_ly_do=sum(len(r['ly_do'][g]) for g in ('noi_dung', 'bang_chung', 'do_moi')))
               for r in res if r['luan_diem'] and r['luan_diem']['trang_thai'] in ('nghien_cuu', 'trong_port')]
    ld_tt = Counter(t.get('trang_thai') for t in theses.values())
    so_ngay = Counter(r.get('ngay') for r in ledger if isinstance(r, dict))
    out_d = dict(
        meta=dict(asof=asof, quy_moi=quy_moi, root=os.path.abspath(root), so_ho_so=len(hs), file_khac=khac,
                  so_file_nganh=len(sectors), so_luan_diem=len(theses), luan_diem_theo_trang_thai=dict(ld_tt),
                  so_dong_so_ho_so=len(ledger), so_ngay_so_ho_so=len(so_ngay),
                  tham_so=dict(MIN_LEN=MIN_LEN, MIN_BIEN=MIN_BIEN, MIN_KENH=MIN_KENH, BOILER_MAX=BOILER_MAX,
                               BOILER_MIN_MA=BOILER_MIN_MA, JACCARD=JACCARD, SHINGLE=SHINGLE,
                               SO_KHONG_KY_MAX=SO_KHONG_KY_MAX, SIEU_MAX=SIEU_MAX, FIN_MIN=FIN_MIN,
                               MAX_TUOI_NGAY=MAX_TUOI_NGAY),
                  ghi_chu='Scanner không kiểm chứng số liệu với tài liệu gốc; mọi nhãn nguồn là nhãn KHAI BÁO.'),
        tong_hop=dict(EXISTING=len(hs), trang_thai=dict(st), so_ho_so_truot_cong=dict(gate),
                      ly_do_pho_bien=reason.most_common(40), nguon_theo_loai=dict(src_all),
                      ho_so_khong_co_luan_diem=sorted(set(hs) - set(theses)),
                      luan_diem_khong_co_ho_so=sorted(set(theses) - set(hs))),
        uu_tien_viet_lai=uu_tien,
        cum_trung=[{k: v for k, v in c.items() if k != '_idx'} for c in cl_raw],
        cum_khuon_mau_che_so=[{k: v for k, v in c.items() if k != '_idx'} for c in cl_mask[:40]],
        kenh_trung=kenh_dup[:40], truong_trung_nguyen_van=field_dup,
        ho_so=res)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(out_d, f, ensure_ascii=False, indent=1)
    print(json.dumps(dict(EXISTING=len(hs), **st, cong_truot=dict(gate)), ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
