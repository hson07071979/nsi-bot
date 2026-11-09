# -*- coding: utf-8 -*-
"""Tien ich ghi Excel cho tam soat."""
import re
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

XANH = PatternFill('solid', fgColor='1F4E78')
XANH_NHAT = PatternFill('solid', fgColor='DDEBF7')
VANG = PatternFill('solid', fgColor='FFF2CC')
XAM = PatternFill('solid', fgColor='F2F2F2')
TRANG = Font(color='FFFFFF', bold=True)
DAM = Font(bold=True)
NGHIENG = Font(italic=True, color='595959', size=9)
VIEN = Border(*(Side(style='thin', color='BFBFBF'),) * 4)
WRAP = Alignment(wrap_text=True, vertical='top')
SO = '#,##0;[Red]-#,##0'
SO1 = '#,##0.0;[Red]-#,##0.0'
PT = '0.0%;[Red]-0.0%'


def tieu_de(ws, r, text, cot=8):
    ws.cell(r, 1, text).font = Font(bold=True, size=13, color='1F4E78')
    return r + 1


def dau_bang(ws, r, cols, c0=1):
    for i, t in enumerate(cols):
        c = ws.cell(r, c0 + i, t)
        c.fill, c.font, c.border = XANH, TRANG, VIEN
        c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
    return r + 1


def o(ws, r, c, v, fmt=None, bold=False, fill=None, wrap=False, italic=False):
    cell = ws.cell(r, c, v)
    cell.border = VIEN
    if fmt: cell.number_format = fmt
    if bold: cell.font = DAM
    if italic: cell.font = NGHIENG
    if fill: cell.fill = fill
    if wrap: cell.alignment = WRAP
    return cell


def ghi_chu(ws, r, text, c=1, merge_to=None):
    cell = ws.cell(r, c, text)
    cell.font = NGHIENG
    cell.alignment = WRAP
    if merge_to:
        ws.merge_cells(start_row=r, start_column=c, end_row=r, end_column=merge_to)
    return r + 1


def doan_van(ws, r, nhan, text, merge_to=8, cao=None):
    a = ws.cell(r, 1, nhan)
    a.font = DAM
    a.alignment = WRAP
    a.fill = XANH_NHAT
    b = ws.cell(r, 2, text)
    b.alignment = WRAP
    ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=merge_to)
    n = len(text) // 110 + text.count('\n') + 1
    ws.row_dimensions[r].height = cao or max(18, 15 * n)
    return r + 1


def bang_gia_dinh(ws, r, bang, cot_nguon=6):
    """Ghi bang gia dinh: Muc | Don vi | Thap | Co so | Cao | Nguon. Tra ve (r_tiep, {ma: hang})."""
    r = dau_bang(ws, r, ['Giả định', 'Đơn vị', 'Thấp', 'Cơ sở', 'Cao', 'Nguồn / lý do'])
    vi = {}
    for ma, ten, dv, a, b, c, nguon in bang:
        o(ws, r, 1, ten, wrap=True)
        o(ws, r, 2, dv)
        for j, v in enumerate((a, b, c)):
            o(ws, r, 3 + j, v, fmt='#,##0.0##', fill=VANG)
        o(ws, r, cot_nguon, nguon, wrap=True, italic=True)
        ws.row_dimensions[r].height = max(18, 13 * (len(nguon) // 70 + 1))
        vi[ma] = r
        r += 1
    return r, vi


def cong_thuc(mau, vi, cot):
    """Thay {ma} bang dia chi o cua cot (C/D/E)."""
    return '=' + re.sub(r'\{(\w+)\}', lambda m: f'{cot}{vi[m.group(1)]}', mau)


def rong_cot(ws, rong):
    for i, w in enumerate(rong, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
