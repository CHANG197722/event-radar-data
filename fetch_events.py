import json
import urllib.request
from datetime import datetime, timezone, timedelta

# 台灣時區 (UTC+8)
TW_TZ = timezone(timedelta(hours=8))

# 北北基桃常駐大場館精準經緯度座標表 (lat, lng)
# 涵蓋主要演唱會、體育館、展演空間、藝文中心，方便司機精準導航與計算車程
VENUE_COORDS = {
    # --- 台北市 ---
    "台北小巨蛋": (25.0510, 121.5501),
    "臺北小巨蛋": (25.0510, 121.5501),
    "台北大巨蛋": (25.0422, 121.5600),
    "臺北大巨蛋": (25.0422, 121.5600),
    "台北流行音樂中心": (25.0525, 121.5985),
    "臺北流行音樂中心": (25.0525, 121.5985),
    "北流": (25.0525, 121.5985),
    "國家音樂廳": (25.0363, 121.5189),
    "國家戲劇院": (25.0365, 121.5177),
    "兩廳院": (25.0364, 121.5183),
    "國家兩廳院": (25.0364, 121.5183),
    "南港展覽館": (25.0566, 121.6181),
    "南港展覽館1館": (25.0566, 121.6181),
    "南港展覽館2館": (25.0558, 121.6189),
    "台北世貿": (25.0332, 121.5612),
    "世貿一館": (25.0332, 121.5612),
    "TICC": (25.0333, 121.5609),
    "台北國際會議中心": (25.0333, 121.5609),
    "臺北國際會議中心": (25.0333, 121.5609),
    "Legacy Taipei": (25.0442, 121.5293),
    "華山1914": (25.0442, 121.5293),
    "華山": (25.0442, 121.5293),
    "松山文創園區": (25.0440, 121.5606),
    "松菸": (25.0440, 121.5606),
    "台北表演藝術中心": (25.0846, 121.5249),
    "臺北表演藝術中心": (25.0846, 121.5249),
    "北藝中心": (25.0846, 121.5249),
    "和平籃球館": (25.0218, 121.5453),
    "天母棒球場": (25.1135, 121.5335),
    "台北市立田徑場": (25.0496, 121.5515),
    "臺北田徑場": (25.0496, 121.5515),
    "城市舞台": (25.0489, 121.5518),
    "國父紀念館": (25.0402, 121.5602),
    "台北花博": (25.0706, 121.5226),
    "圓山花博": (25.0706, 121.5226),
    "西門紅樓": (25.0422, 121.5067),
    "河岸留言": (25.0422, 121.5067),

    # --- 新北市 ---
    "新莊體育館": (25.0419, 121.4484),
    "新莊棒球場": (25.0412, 121.4475),
    "Zepp New Taipei": (25.0598, 121.4496),
    "宏匯廣場": (25.0598, 121.4496),
    "新北市民廣場": (25.0124, 121.4648),
    "板橋第一運動場": (25.0085, 121.4660),
    "新北市政府多功能集會堂": (25.0125, 121.4655),
    "新北市藝文中心": (25.0249, 121.4673),
    "板橋體育館": (25.0089, 121.4651),
    "淡水漁人碼頭": (25.1835, 121.4106),
    "雲門劇場": (25.1806, 121.4259),
    "新店裕隆城": (24.9781, 121.5453),
    "工商展覽中心": (25.0645, 121.4586),
    "五股工商展覽中心": (25.0645, 121.4586),

    # --- 基隆市 ---
    "基隆文化中心": (25.1306, 121.7458),
    "基隆表演藝術中心": (25.1306, 121.7458),
    "基隆港東岸廣場": (25.1302, 121.7429),
    "基隆市立體育館": (25.1257, 121.7519),
    "基隆國門廣場": (25.1319, 121.7405),
    "海洋廣場": (25.1305, 121.7412),

    # --- 桃園市 ---
    "林口體育館": (25.0394, 121.3879),
    "國立體育大學綜合體育館": (25.0394, 121.3879),
    "桃園巨蛋": (24.9927, 121.3204),
    "桃園市立綜合體育館": (24.9927, 121.3204),
    "樂天桃園棒球場": (25.0010, 121.2016),
    "桃園棒球場": (25.0010, 121.2016),
    "桃園展演中心": (25.0169, 121.3005),
    "桃園會展中心": (25.0046, 121.2089),
    "中壢藝術館": (24.9598, 121.2248),
    "桃園陽光劇場": (25.0149, 121.2191),
}

# 各縣市預設中心座標（若活動場館不在上述名單中）
CITY_DEFAULT_COORDS = {
    "台北": (25.0478, 121.5170),
    "新北": (25.0124, 121.4648),
    "基隆": (25.1276, 121.7392),
    "桃園": (24.9936, 121.3010),
}

def get_venue_coords(venue_name, city):
    """比對場館名稱回傳精準座標，找不到則回傳該縣市預設座標"""
    for key, coords in VENUE_COORDS.items():
        if key in venue_name:
            return coords
    return CITY_DEFAULT_COORDS.get(city, (25.0478, 121.5170))

def estimate_crowd_level(venue_name, title):
    """根據場館規模粗估散場人潮等級"""
    huge_keywords = ["大巨蛋", "小巨蛋", "北流", "流行音樂中心", "林口體育館", "桃園棒球場", "樂天", "新北市民廣場", "南港展覽館"]
    high_keywords = ["國家音樂廳", "國家戲劇院", "兩廳院", "TICC", "國際會議中心", "新莊體育館", "新莊棒球場", "桃園巨蛋", "Zepp", "和平籃球館", "桃園會展中心", "世貿"]
    if any(k in venue_name for k in huge_keywords):
        return "爆量"
    if any(k in venue_name for k in high_keywords):
        return "高"
    return "中"

def fetch_moc_events():
    """從文化部開放資料 API 抓取北北基桃近期演藝/音樂會活動"""
    url = "https://cloud.culture.tw/frontsite/trans/SearchShowAction.do?method=doFindTypeJ&category=1"
    events = []
    seen_ids = set()
    today_str = datetime.now(TW_TZ).strftime("%Y/%m/%d")

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"抓取文化部 API 失敗: {e}")
        return events

    for item in data:
        title = item.get("title", "").strip()
        uid = item.get("UID", "")
        if not title or uid in seen_ids:
            continue

        show_info = item.get("showInfo", [])
        for info in show_info:
            location = info.get("location", "")
            location_name = info.get("locationName", "").strip()
            time_str = info.get("time", "")  # 例如 "2026/12/22 19:30:00"
            end_time_raw = info.get("endTime", "")

            if not location_name or not time_str.startswith(today_str):
                continue

            city = None
            if "台北" in location or "臺北" in location or "台北" in location_name or "臺北" in location_name:
                city = "台北"
            elif "新北" in location or "新北" in location_name:
                city = "新北"
            elif "基隆" in location or "基隆" in location_name:
                city = "基隆"
            elif "桃園" in location or "桃園" in location_name:
                city = "桃園"

            if not city:
                continue

            # 估算散場時間（若有明確 endTime 則取用，否則開演 + 2 小時）
            end_hm = "21:30"
            try:
                if end_time_raw and len(end_time_raw) >= 16:
                    end_hm = end_time_raw[11:16]
                elif len(time_str) >= 16:
                    start_dt = datetime.strptime(time_str[:16], "%Y/%m/%d %H:%M")
                    end_dt = start_dt + timedelta(hours=2)
                    end_hm = end_dt.strftime("%H:%M")
            except Exception:
                pass

            lat, lng = get_venue_coords(location_name, city)
            crowd = estimate_crowd_level(location_name, title)

            events.append({
                "id": f"{uid}_{end_hm}",
                "title": title,
                "venue": location_name,
                "city": city,
                "endTime": end_hm,
                "crowdLevel": crowd,
                "queryAddress": location_name,
                "lat": lat,
                "lng": lng
            })
            seen_ids.add(uid)
            break  # 同一場活動每天只取一筆

    # 依散場時間排序
    events.sort(key=lambda x: x["endTime"])
    return events

def main():
    now_tw = datetime.now(TW_TZ).strftime("%Y-%m-%d %H:%M")
    events = fetch_moc_events()

    output = {
        "updatedAt": now_tw,
        "events": events
    }

    with open("events.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"[{now_tw}] 已更新 events.json，共 {len(events)} 筆北北基桃今日活動。")

if __name__ == "__main__":
    main()
