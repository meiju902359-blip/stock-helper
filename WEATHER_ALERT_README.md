# 板橋每日天氣與停班停課 Telegram 通知

## 作業功能

本專案使用 Python、Open-Meteo API、行政院人事行政總處官方停班停課公告，以及 Telegram Bot，透過 GitHub Actions 在雲端每天自動執行。個人電腦不需要保持開機。

### 功能一：每日降雨提醒
- 查詢地點：新北市板橋區（緯度 25.011、經度 121.461）。
- 使用 Open-Meteo Forecast API 的 `daily=precipitation_probability_max` 取得當日最高降雨機率。
- 當降雨機率 **大於 60%** 時，Telegram 訊息提醒攜帶雨傘。

### 功能二：台灣停班停課資訊
- 查詢行政院人事行政總處「天然災害停止上班及上課情形」官方頁面。
- 擷取新北市公告；若官方頁面顯示「無停班停課訊息」，則如實回報。
- 若官方網站無法連線或頁面格式無法辨識，訊息會標示無法確認並附上官方連結，不會將查詢失敗當成正常上班上課。

## GitHub Actions 排程
- 每天台灣時間早上 06:30。
- GitHub Actions 使用 UTC，因此排程為 `30 22 * * *`（UTC 22:30 = 台灣時間 06:30）。
- 也支援在 Actions 頁面手動執行（workflow_dispatch）。

## GitHub Secrets 設定
進入 Repository → Settings → Secrets and variables → Actions，新增：

| Name | Value |
|---|---|
| `TELEGRAM_BOT_TOKEN` | Telegram BotFather 提供的 Bot Token |
| `TELEGRAM_CHAT_ID` | 接收通知的 Telegram Chat ID |

**請勿將真實 Token 或 Chat ID 寫進公開的 Python 原始碼。** 程式會透過環境變數讀取 GitHub Secrets。

## 專案檔案
- `weather_notify.py`：天氣、停班停課查詢與 Telegram 傳送主程式。
- `.github/workflows/weather-alert.yml`：GitHub Actions 自動排程。
- `requirements.txt`：Python 套件（requests、beautifulsoup4）。

## 手動測試
1. 開啟 GitHub Repository 的 Actions。
2. 選擇「Banqiao Weather and School Closure Alert」。
3. 按「Run workflow」執行。
4. 查看執行紀錄，並確認 Telegram 是否收到訊息。

## 資料來源
- Open-Meteo Forecast API：https://open-meteo.com/en/docs
- 行政院人事行政總處停班停課公告：https://www.dgpa.gov.tw/typh/daily/nds.html

天氣資料僅供參考；停班停課請以各地方政府及人事行政總處最新公告為準。
