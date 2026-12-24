# -*- coding: utf-8 -*-
"""SÀN THEO NGÀY (25/12/2026). HNX chuyển toàn bộ cổ phiếu sang HOSE: phiên cuối trên HNX 23/12, phiên đầu trên HOSE 28/12.

Anh Sơn chốt: từ mốc đó về sau lấy theo HOSE. Quá khứ giữ mốc HNX (biên độ 10%, ngưỡng 8,8%), nếu không backtest cũ sẽ đổi số.
Danh sách: các mã trang ghi sàn HNX ở bản dựng phiên 23/12/2026."""
import numpy as np

CUOI_HNX = '2026-12-23'
HNX_CU = frozenset("""
    ADC ALT AMC AME AMV API APS ARM ATS BAB BAX BBS BCC BCF BED BKC BNA BPC BTS BTW
    BVS BXH C69 CAG CAN CAP CAR CCR CDN CEO CET CIA CJC CKV CLH CLM CMC CMS CPC CSC
    CST CTB CTP CTT CX8 D11 DAD DAE DC2 DHP DHT DIH DL1 DNC DNP DP3 DS3 DST DTD DTG
    DTK DVM DXP EBS ECI EID EVS FID GDW GIC GKM GLT GMA GMX HAD HAT HBS HCC HCT HDA
    HEV HGM HHC HJS HKT HLC HLD HMH HMR HOM HTC HUT HVT ICG IDC IDJ IDV INC INN IPA
    ITQ IVS KDM KHS KKC KMT KSD KSF KST KSV KTS L14 L18 L40 LAS LBE LCD LDP LHC LIG
    MAC MAS MBG MBS MCC MCF MCO MDC MED MEL MIC MKV MST MVB NAG NAP NBC NBP NBW NDN
    NDX NET NFC NHC NRC NSH NST NTH NTP NVB OCH ONE PBP PCE PCH PCT PDB PEN PGN PGS
    PGT PHN PIA PIC PJC PLC PMB PMC PMP PMS POT PPE PPP PPS PPT PPY PRC PRE PSC PSD
    PSE PSI PSW PTD PTI PTS PTX PV2 PVB PVC PVG PVI PVS QST QTC RCL S55 S99 SAF SCG
    SCI SD5 SD9 SDC SDG SDN SDU SEB SED SFN SGC SGD SGH SHE SHN SHS SJ1 SJE SLS SMN
    SMT SPC SRA SSM STC STP SVN SZB TA9 TD6 TDT TET TFC THB THD THS THT TIG TJC TKU
    TMB TMC TMX TNG TOT TPP TSB TTC TTH TTL TTT TV3 TV4 TVC TVD TXM UNI V12 V21 VBC
    VC1 VC2 VC3 VC6 VC7 VC9 VCC VCM VCS VDL VE1 VE3 VE4 VFS VGP VGS VHE VHL VIF VIG
    VIT VLA VMC VMS VNC VNF VNR VNT VSA VSM VTC VTH VTJ VTV VTZ WCS WSS X20
""".split())


def la_hnx(sym, san, ngay):
    """Mã này ở phiên `ngay` có theo luật HNX không? `san` = nhãn sàn hiện tại."""
    if str(sym) in HNX_CU:
        return str(ngay)[:10] <= CUOI_HNX
    return str(san).upper() == 'HNX'


def san_phien(sym, san, ngay):
    return 'HNX' if la_hnx(sym, san, ngay) else ('HOSE' if str(sym) in HNX_CU else str(san))


def ma_tran(d):
    """(phiên × mã) True = theo luật HNX."""
    cu = np.array([str(s) in HNX_CU for s in d['sym']])
    nhan = np.asarray(d['exch']) == 'HNX'
    truoc = np.array([str(c)[:10] <= CUOI_HNX for c in d['cal']])
    return (cu[None] & truoc[:, None]) | (nhan & ~cu)[None]
