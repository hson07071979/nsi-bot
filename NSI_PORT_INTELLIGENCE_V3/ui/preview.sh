#!/usr/bin/env bash
# Xem trước 2 trang V3 với gói dữ liệu đã chụp (offline, asof 2026-11-11). Mở:
#   http://localhost:8765/port/trang_mission.html?data=/NSI_PORT_INTELLIGENCE_V3/data/mission_data_offline_2026-11-11.json
#   http://localhost:8765/port/trang_hanh_trinh.html?data=/NSI_PORT_INTELLIGENCE_V3/data/mission_data_offline_2026-11-11.json#MWG
cd "$(dirname "$0")/../.." && python3 -m http.server 8765
