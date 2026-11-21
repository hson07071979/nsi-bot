# -*- coding: utf-8 -*-
"""Đọc/ghi JSON dùng chung cho port/v4 — ghi ra file tạm rồi đổi tên (không để file nửa chừng)."""
from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # port/
STATE = Path(os.environ.get('PORT_V4_STATE') or (ROOT / 'state' / 'v4'))
VN = timezone(timedelta(hours=7))


def bay_gio() -> str:
    return datetime.now(VN).strftime('%Y-%m-%dT%H:%M:%S+07:00')


def hom_nay() -> str:
    return datetime.now(VN).strftime('%Y-%m-%d')


def rj(p: Path, default=None):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return default


def wj(p: Path, obj, gon: bool = False) -> None:
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + '.tmp')
    txt = json.dumps(obj, ensure_ascii=False, separators=(',', ':')) if gon else json.dumps(obj, ensure_ascii=False, indent=1)
    tmp.write_text(txt, encoding='utf-8')
    os.replace(tmp, p)
