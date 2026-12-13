# -*- coding: utf-8 -*-
"""VIẾT NHẬN ĐỊNH TOÀN CẢNH BẰNG CLAUDE API — chạy ngay trong lượt cập nhật hằng ngày, như watchlist (13/12/2026).

Gọi 1 lần mỗi phiên (toan_canh_ld.tu_viet chỉ gọi khi chưa có nhận định đúng ngày số liệu):
  · system = toan_canh_khung.md (cố định → khung và cách viết giữ y nguyên mỗi ngày);
  · user   = gói số liệu của phiên (toan_canh_ld.goi) + nhận định phiên trước để so "hôm nay đổi gì".
Kết quả phải qua toan_canh_ld.kiem (đúng ngày, đủ mục, độ dài, không hô hào); sai thì cho sửa 1 lần, vẫn sai thì bỏ.
Mọi lỗi (thiếu khóa, mạng, API) → trả None, trang vẫn dựng với số liệu + "Đọc nhanh" như cũ.

Cần biến môi trường ANTHROPIC_API_KEY (GitHub secret). Đổi model: NSI_LD_MODEL (mặc định claude-opus-5-5).
"""
import datetime as dt
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get('NSI_LD_MODEL') or 'claude-opus-5-5'
EFFORT = os.environ.get('NSI_LD_EFFORT') or 'medium'

LUAT = """Bạn là bộ phận phân tích của Nguyễn Sơn Invest. Viết phần NHẬN ĐỊNH cho trang "Toàn cảnh thị trường"
ĐÚNG THEO KHUNG dưới đây. Chỉ dùng số liệu trong tin nhắn của người dùng (không tìm web, không bịa số).
Trả về DUY NHẤT một object JSON đúng khung (không markdown, không lời dẫn). Bỏ qua trường viet_luc và nguon
nếu không dùng nguồn ngoài — hệ thống tự điền viet_luc.

=== KHUNG ===
"""


def _json(text):
    """Lấy object JSON đầu tiên trong câu trả lời (chịu được ```json ... ```)."""
    t = re.sub(r'^```(?:json)?\s*|\s*```$', '', (text or '').strip())
    i, j = t.find('{'), t.rfind('}')
    if i < 0 or j <= i:
        raise ValueError('không thấy JSON')
    return json.loads(t[i:j + 1])


def _van_ban(resp):
    return ''.join(b.text for b in resp.content if getattr(b, 'type', '') == 'text')


def viet(R, f_html=None, cu=None, client=None):
    """→ dict nhận định đạt khung cho ngày R['ngay'], hoặc None."""
    import toan_canh_ld as L
    if client is None:
        import anthropic
        client = anthropic.Anthropic()
    khung = open(os.path.join(HERE, 'toan_canh_khung.md'), encoding='utf-8').read()
    system = [{'type': 'text', 'text': LUAT + khung, 'cache_control': {'type': 'ephemeral'}}]
    goi = L.goi(R, f_html)
    hoi = ('SỐ LIỆU PHIÊN ' + str(R.get('ngay')) + ':\n' + json.dumps(goi, ensure_ascii=False) +
           '\n\nNHẬN ĐỊNH PHIÊN TRƯỚC (để so hôm nay đổi gì; null = chưa có):\n' +
           json.dumps(cu if isinstance(cu, dict) else None, ensure_ascii=False))
    msgs = [{'role': 'user', 'content': hoi}]
    for lan in range(2):
        resp = client.beta.messages.create(
            model=MODEL, max_tokens=16000, system=system, messages=msgs,
            output_config={'effort': EFFORT},
            betas=['server-side-fallback-2026-07-01'], fallbacks='default')
        if resp.stop_reason == 'refusal':
            print('TOÀN CẢNH: model từ chối viết —', getattr(resp.stop_details, 'category', None))
            return None
        try:
            x = _json(_van_ban(resp))
        except Exception as e:
            loi = [f'JSON hỏng: {e}']
            x = None
        else:
            x['ngay_so_lieu'] = R.get('ngay')
            x['viet_luc'] = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).strftime('%Y-%m-%dT%H:%M+07:00')
            x['tac_gia'] = f'claude-api:{resp.model}'
            loi = L.kiem(x, R.get('ngay'))
            if not loi:
                u = resp.usage
                print(f'TOÀN CẢNH: đã viết nhận định {R.get("ngay")} ({resp.model}, vào {u.input_tokens} / ra {u.output_tokens} token)')
                return x
        print(f'TOÀN CẢNH: lần {lan + 1} chưa đạt khung —', '; '.join(loi[:4]))
        msgs = msgs + [{'role': 'assistant', 'content': resp.content},
                       {'role': 'user', 'content': 'Chưa đạt khung, sửa các lỗi sau rồi trả lại TOÀN BỘ JSON:\n- ' +
                        '\n- '.join(loi)}]
    return None
