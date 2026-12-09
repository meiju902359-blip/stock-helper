import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

# -----------------------------
# 固定設定：新北市板橋區
# -----------------------------
LATITUDE = 25.011
LONGITUDE = 121.461
LOCATION_NAME = "新北市板橋區"
RAIN_THRESHOLD = 60

WEATHER_API = "https://api.open-meteo.com/v1/forecast"
DGPA_URL = "https://www.dgpa.gov.tw/typh/daily/nds.html"
TAIPEI_TZ = ZoneInfo("Asia/Taipei")


def get_today_weather():
    """取得板橋今日最高降雨機率。"""
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "daily": "precipitation_probability_max",
        "timezone": "Asia/Taipei",
        "forecast_days": 1,
    }
    response = requests.get(WEATHER_API, params=params, timeout=20)
    response.raise_for_status()
    data = response.json()

    daily = data.get("daily", {})
    dates = daily.get("time", [])
    probabilities = daily.get("precipitation_probability_max", [])

    if not dates or not probabilities or probabilities[0] is None:
        raise ValueError("Open-Meteo 沒有回傳今日降雨機率資料")

    return dates[0], int(round(probabilities[0]))


def get_school_closure_status():
    """
    查詢人事行政總處官方停班停課頁面。
    若頁面格式改變或找不到新北市資料，回傳「無法確認」，
    不會把查詢失敗誤判為正常上班上課。
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; BanqiaoWeatherBot/1.0)"
    }
    response = requests.get(DGPA_URL, headers=headers, timeout=25)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    page_text = soup.get_text(" ", strip=True)

    # 官方頁面在沒有任何縣市停班停課時，會直接顯示這句全站公告，
    # 不一定會列出各縣市表格；先判斷這種情況，避免誤報「無法確認」。
    if "無停班停課訊息" in page_text:
        return "目前官方公告：無停班停課訊息。"

    for row in soup.find_all("tr"):
        cells = [
            cell.get_text(" ", strip=True)
            for cell in row.find_all(["th", "td"])
        ]
        row_text = " ".join(cells)

        if "新北市" not in row_text:
            continue

        if any(word in row_text for word in (
            "停止上班", "停止上課", "停止辦公"
        )):
            return f"新北市公告：{row_text}"

        if any(word in row_text for word in (
            "無停班停課訊息", "照常上班", "照常上課",
            "正常上班", "正常上課"
        )):
            return "目前新北市沒有停班停課公告。"

        return f"新北市公告內容：{row_text}"

    return (
        "目前無法從官方頁面辨識新北市資料，"
        "請點下方官方連結確認（不代表正常上班上課）。"
    )


def send_telegram(message):
    """使用 GitHub Secrets 中的 Telegram 機密資料發送訊息。"""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        raise RuntimeError(
            "缺少 TELEGRAM_BOT_TOKEN 或 TELEGRAM_CHAT_ID，"
            "請到 GitHub Settings → Secrets and variables → Actions 設定。"
        )

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    response = requests.post(
        url,
        data={"chat_id": chat_id, "text": message},
        timeout=20,
    )
    response.raise_for_status()

    result = response.json()
    if not result.get("ok"):
        raise RuntimeError(f"Telegram 回傳錯誤：{result}")


def main():
    now = datetime.now(TAIPEI_TZ)
    lines = [
        "🌤️ 板橋每日天氣與停班停課通知",
        f"📍 查詢地點：{LOCATION_NAME}",
        f"📅 日期：{now:%Y-%m-%d}",
        "",
    ]

    # 天氣資料
    try:
        forecast_date, rain_probability = get_today_weather()
        lines.append(f"☔ 今日最高降雨機率：{rain_probability}%")

        if rain_probability > RAIN_THRESHOLD:
            lines.append("⚠️ 超過 60% 提醒門檻，出門請記得帶雨傘！")
        else:
            lines.append("✅ 未超過 60% 提醒門檻。")
    except Exception as exc:
        print(f"天氣查詢失敗：{exc}", file=sys.stderr)
        lines.append("⚠️ 天氣資料暫時無法取得，請稍後再查。")

    lines.append("")

    # 停班停課資料
    try:
        school_status = get_school_closure_status()
        lines.append("🏫 台灣停班停課資訊（新北市）")
        lines.append(school_status)
    except Exception as exc:
        print(f"停班停課查詢失敗：{exc}", file=sys.stderr)
        lines.append("🏫 停班停課資訊：官方網站暫時無法連線，請直接查詢官方公告。")

    lines.extend([
        "",
        f"🔎 官方公告：{DGPA_URL}",
        "提醒：停班停課以新北市政府及人事行政總處最新公告為準。",
    ])

    message = "\n".join(lines)
    print(message)
    send_telegram(message)
    print("Telegram 通知傳送成功。")


if __name__ == "__main__":
    main()
