# -*- coding: utf-8 -*-
"""EE-V3 — BỐN CƠ CHẾ THOÁT (đánh giá ở ĐÓNG CỬA phiên t, khớp ở MỞ CỬA phiên t+1 nếu hàng đã về).

Thứ tự ưu tiên (luật sớm hơn thắng):
  1. SETUP_INVALIDATION : đóng cửa < mức vô hiệu của setup (pivot −3%, đáy chữ V, đáy nhịp chỉnh/MA50) hoặc lỗ <= −10%
  2. MOMENTUM_FAILURE   : sau mf_n phiên mà đỉnh lãi < mf_need và đang lỗ; hoặc (PR/TC) RSI < 40
  3. DISTRIBUTION       : >= dist_n ngày phân phối trong 10 phiên; hoặc phiên đảo chiều KL lớn khi đã lãi >= 10%
  4. V_REBOUND_EXIT     : (CV) đã lãi >= vr_peak rồi trả lại >= 50% đỉnh lãi; hoặc hết vr_hold phiên (giữ 8 tuần)
Ngoài 4 cơ chế mới, PR/TC có cửa ra xu hướng TƯƠNG ĐƯƠNG PROD (2 phiên đóng cửa < MA20) và trần thời gian —
ghi nhãn riêng ('TRAIL_MA20', 'TIME_CAP') để không lẫn với 4 cơ chế được yêu cầu.
Mọi ngưỡng là GIẢ THUYẾT BAN ĐẦU, không phải giá trị tối ưu.
"""
XH = dict(
    hard=-0.10,
    mf_n=5, mf_need=0.03, mf_rsi=40,
    dist_n=4, dist_min_held=3, climax_peak=0.10, climax_rv=2.5, climax_clv=0.25, climax_ret=-0.03,
    vr_peak=0.15, vr_keep=0.50, vr_hold=40,          # "giữ 8 tuần" = 40 phiên (ràng buộc người dùng)
    trail_conf=2, trail_from=3, time_cap=60,
    # công tắc cô lập từng cơ chế (ablation, đo đóng góp riêng). Mặc định bật hết.
    use_mf=True, use_mf_rsi=True, use_dist=True, use_vr=True,
)

NAMES = dict(SETUP_INVALIDATION='Vô hiệu setup', MOMENTUM_FAILURE='Mất động lượng', DISTRIBUTION='Phân phối',
             V_REBOUND_EXIT='Thoát nhịp hồi chữ V', TRAIL_MA20='Gãy MA20 (2 phiên, như PROD)',
             TIME_CAP='Hết thời gian giữ', DELISTED='Mất dữ liệu / huỷ niêm yết', END='Còn mở cuối kỳ')


def decide(pos, t, ctx, X=None):
    """pos: dict(setup, e, epx_adj, inval, peak, b20). Cập nhật peak/b20 tại t. -> (mã luật, chi tiết) hoặc None."""
    X = X or XH
    F = ctx['F']; c = ctx['px']['c'][t, pos['j']]
    if c != c:
        return None
    held = t - pos['e']
    gain = c / pos['epx_adj'] - 1
    pos['peak'] = max(pos['peak'], gain)
    ma20 = F['ma20'][t, pos['j']]
    pos['b20'] = pos['b20'] + 1 if (ma20 == ma20 and c < ma20) else 0
    rsi = F['rsi'][t, pos['j']]; rv = F['relvol'][t, pos['j']]; clv = F['clv'][t, pos['j']]; r1 = F['ret1'][t, pos['j']]
    s = pos['setup']
    if c < pos['inval'] or gain <= X['hard']:
        return 'SETUP_INVALIDATION', dict(dong_cua=float(c), muc_vo_hieu=pos['inval'], lai=round(float(gain), 4))
    if X.get('use_mf', True) and held >= X['mf_n'] and pos['peak'] < X['mf_need'] and gain < 0:
        return 'MOMENTUM_FAILURE', dict(phien=int(held), dinh_lai=round(float(pos['peak']), 4), lai=round(float(gain), 4))
    if X.get('use_mf_rsi', True) and s in ('PR', 'TC') and held >= 3 and rsi == rsi and rsi < X['mf_rsi']:
        return 'MOMENTUM_FAILURE', dict(rsi=round(float(rsi), 1))
    d10 = F['dist10'][t, pos['j']]
    if X.get('use_dist', True) and held >= X['dist_min_held'] and d10 == d10 and d10 >= X['dist_n']:
        return 'DISTRIBUTION', dict(ngay_phan_phoi_10=int(d10))
    if (X.get('use_dist', True) and pos['peak'] >= X['climax_peak'] and rv == rv and rv >= X['climax_rv'] and clv <= X['climax_clv']
            and r1 == r1 and r1 <= X['climax_ret']):
        return 'DISTRIBUTION', dict(phien_dao_chieu_kl=round(float(rv), 2), lai=round(float(gain), 4))
    if s == 'CV' and X.get('use_vr', True):
        if pos['peak'] >= X['vr_peak'] and gain <= pos['peak'] * X['vr_keep']:
            return 'V_REBOUND_EXIT', dict(dinh_lai=round(float(pos['peak']), 4), lai=round(float(gain), 4))
        if held >= X['vr_hold']:
            return 'V_REBOUND_EXIT', dict(het_phien=int(held))
        return None
    if held >= X['trail_from'] and pos['b20'] >= X['trail_conf']:
        return 'TRAIL_MA20', dict(phien_duoi_ma20=int(pos['b20']))
    if held >= X['time_cap']:
        return 'TIME_CAP', dict(phien=int(held))
    return None
