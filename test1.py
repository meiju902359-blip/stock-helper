
import requests
import time
import os
from bs4 import BeautifulSoup

# ===================================
# 我的股票小助手
# Python + Yahoo Finance + Telegram
# ===================================

# 從 GitHub Secrets 讀取機密資料
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

# 要查詢的股票
stocks = [
    ("2330", "台積電"),
    ("2317", "鴻海"),
    ("2454", "聯發科")
]

# Yahoo 股市網址
BASE_URL = "https://tw.stock.yahoo.com/quote/"

# 瀏覽器標頭
headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
    )
}

# Telegram 傳送訊息
def send_telegram(message):

    if not BOT_TOKEN or not CHAT_ID:
        raise ValueError("沒有設定 Telegram Token 或 Chat ID")

    url = (
        f"https://api.telegram.org/"
        f"bot{BOT_TOKEN}/sendMessage"
    )

    data = {
        "chat_id": CHAT_ID,
        "text": message
    }

    response = requests.post(
        url,
        data=data,
        timeout=20
    )

    response.raise_for_status()

    result = response.json()

    if not result.get("ok"):
        raise Exception("Telegram 傳送失敗")

    print("Telegram 訊息傳送成功")


# 爬取 Yahoo 股價
def get_stock_price(stock_id, stock_name):

    url = BASE_URL + stock_id + ".TW"

    print("正在查詢：" + stock_name)

    response = requests.get(
        url,
        headers=headers,
        timeout=20
    )

    response.raise_for_status()

    # 解析 HTML
    soup = BeautifulSoup(
        response.text,
        "html.parser"
    )

    # 老師教材中的股價 class
    price_classes = [
        "Fz(32px) Fw(b) Lh(1) Mend(16px) D(f) Ai(c) C($c-trend-down)",
        "Fz(32px) Fw(b) Lh(1) Mend(16px) D(f) Ai(c)",
        "Fz(32px) Fw(b) Lh(1) Mend(16px) D(f) Ai(c) C($c-trend-up)"
    ]

    # 使用 BeautifulSoup 找出股價
    price_tag = soup.find(
        "span",
        class_=price_classes
    )

    # 備用方式：搜尋 Yahoo 的價格元素
    if price_tag is None:
        price_tag = soup.find(
            "fin-streamer",
            attrs={"data-field": "regularMarketPrice"}
        )

    if price_tag is None:
        raise ValueError(
            "找不到股價，可能是 Yahoo 網頁格式已變更"
        )

    price = price_tag.get_text(strip=True)

    return price


# 主程式
def main():

    message = "📈 我的股票小助手\n"
    message += "Yahoo 股市價格通知\n\n"

    for stock_id, stock_name in stocks:

        try:

            price = get_stock_price(
                stock_id,
                stock_name
            )

            message += (
                f"【{stock_name}】\n"
                f"股票代號：{stock_id}\n"
                f"目前股價：{price}\n\n"
            )

        except Exception as error:

            print(
                f"{stock_name} 查詢失敗：{error}"
            )

            message += (
                f"【{stock_name}】\n"
                f"查詢失敗：{error}\n\n"
            )

        # 每次請求停頓三秒
        time.sleep(3)

    message += "資料來源：Yahoo 股市"

    send_telegram(message)

    print("股票助手執行完成")


# 執行程式
if __name__ == "__main__":
    main()
