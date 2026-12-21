import glob,json,os,re,sys,time
sys.path.insert(0,'vimo')
import toan_canh_ld as L, toan_canh_nhap as N, vn_ai as V
key=os.environ['GEMINI_API_KEY']; MAU=json.load(open('tests/du_lieu/toan_canh_luan_diem_mau.json'))
HT=('Bạn viết phần nhận định cho trang Toàn cảnh thị trường chứng khoán của Nguyễn Sơn Invest, độc giả là khách hàng phổ thông. '
 'Chỉ dùng số trong tin nhắn, chép NGUYÊN VĂN, không tự tính số mới. Không khuyên mua bán, không viết "nhà đầu tư nên/cần". Không nhắc AI. Chỉ trả một object JSON.')
KHONG_CO=[r'quá bán',r'quá mua',r'\bRSI\b',r'\bMACD\b',r'thanh khoản',r'hỗ trợ mạnh',r'kháng cự',r'nhóm dẫn dắt',r'quỹ ETF']
def soat(x,ngay,ok):
    loi=L.kiem(x,ngay)
    def di(o,p=''):
        if isinstance(o,dict):
            for k,v in o.items(): yield from di(v,p+'.'+k)
        elif isinstance(o,list):
            for i,v in enumerate(o): yield from di(v,f'{p}[{i}]')
        elif isinstance(o,str): yield p,o
    for p,t in di({k:x.get(k) for k in('tieu_de','tom_tat','muc','ket_luan','sai_khi')}):
        if 'doi_khi' not in p and 'sai_khi' not in p:
            la=N._cac_so(t)-ok
            if la: loi.append(f'{p}: số không có trong số liệu {sorted(la)}')
        for r in KHONG_CO:
            if re.search(r,t,re.I): loi.append(f'{p}: "{r}" không có số liệu chứng minh')
        if re.search(r'nhà đầu tư (nên|cần|hãy)',t,re.I): loi.append(f'{p}: lời khuyên')
    return loi
def viet(goi,truoc,models):
    S,ly=N.so_lieu(goi); ngay=goi['ngay']
    ok=N._cac_so(' '.join(x for k in L.MUC for x in S[k])+' '+N.ngay_vn(ngay)+' 1 2 3 12 150')
    kh=lambda S:'\n'.join(f'[{k}] {L.TEN_MUC[k]}\n- '+'\n- '.join(S[k]) for k in L.MUC)
    p=(f'SỐ LIỆU PHIÊN {N.ngay_vn(ngay)}\n{kh(S)}\n\nSỐ PHIÊN TRƯỚC (để nói hôm nay đổi gì)\n{kh(truoc) if truoc else "(không có)"}\n\n'
       'QUY TẮC\n- Mỗi mục: số → cơ chế (vì sao) → hệ quả có điều kiện, kèm một vế ngược lại. Không liệt kê lại cả bảng số, mỗi mục tối đa 4 con số.\n'
       '- So với lịch sử chỉ dùng P/E trung vị. "Đang ở mức X" là mức hiện tại, không phải mức thay đổi.\n- Chỉ nói điều số liệu chứng minh được.\n'
       f'- Giới hạn ký tự: {json.dumps(L.GIOI_HAN)} (tom_tat 2–4 câu, sai_khi 1–3 điều).\n\n'
       f'BÀI MẪU về giọng và khung (số liệu ngày khác, KHÔNG dùng lại số):\n{json.dumps({k:v for k,v in MAU.items() if k not in("viet_luc","nguon")},ensure_ascii=False)}\n\n'
       f'Trả JSON đúng khung bài mẫu, ngay_so_lieu = "{ngay}".')
    q=p; ls=[]
    for lan in range(3):
        out,m=V.hoi(key,q,tim=False,he_thong=HT,models=models)
        if not out: return None,m,ls+[m['loi']]
        out['ngay_so_lieu']=ngay; loi=soat(out,ngay,ok); ls.append(loi)
        if not loi: return out,m,ls
        q=p+'\n\nBẢN TRƯỚC CỦA BẠN:\n'+json.dumps(out,ensure_ascii=False)+'\n\nSỬA CÁC LỖI SAU, trả lại toàn bộ JSON:\n- '+'\n- '.join(loi)
        time.sleep(13)
    return None,m,ls
ds=V._models(key); lite=[m for m in ds if 'lite' in m][:1]; fl=[m for m in ds if 'lite' not in m]
print('MODEL',ds)
for ten,ms,files in(('LITE',lite,sorted(glob.glob('thu/*.json'))),('FLASH',fl,sorted(glob.glob('thu/*.json'))[-2:])):
    tr=None
    for f in files:
        g=json.load(open(f)); x,m,ls=viet(g,tr,ms); tr=N.so_lieu(g)[0]
        print('##KQ',json.dumps(dict(loai=ten,ngay=g['ngay'],model=m['model'],dat=bool(x),so_lan=len(ls),loi=ls,bai=x,meta=m['loi']),ensure_ascii=False)); time.sleep(13)
