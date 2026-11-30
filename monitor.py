import yfinance as yf
import requests
import os
from datetime import datetime


BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]


WATCHLIST = {
    "SNDK": "SanDisk",
    "NBIS": "Nebius",
    "NVDA": "Nvidia",
    "MU": "Micron",
    "TSM": "TSMC",
    "GOOGL": "Google",
    "AMZN": "Amazon"
}


def send_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = requests.post(
        url,
        json={
            "chat_id": CHAT_ID,
            "text": text
        }
    )

    print(response.text)



def get_close_prices():

    data = {}

    for ticker in WATCHLIST:

        stock = yf.download(
            ticker,
            period="1y",
            auto_adjust=False,
            progress=False
        )

        close = stock["Close"]

        if hasattr(close, "columns"):
            close = close[ticker]

        close = close.dropna()

        data[ticker] = {
            "price": float(close.iloc[-1]),
            "previous": float(close.iloc[-2]),
            "date": close.index[-1].strftime("%Y-%m-%d")
        }

    return data



def get_ratio_history():

    sndk = yf.download(
        "SNDK",
        period="1y",
        auto_adjust=False,
        progress=False
    )

    nbis = yf.download(
        "NBIS",
        period="1y",
        auto_adjust=False,
        progress=False
    )

    s = sndk["Close"]
    n = nbis["Close"]

    if hasattr(s, "columns"):
        s = s["SNDK"]

    if hasattr(n, "columns"):
        n = n["NBIS"]

    ratio = (
        s.to_frame("SNDK")
        .join(n.to_frame("NBIS"), how="inner")
        .dropna()
    )

    ratio["ratio"] = ratio["SNDK"] / ratio["NBIS"]

    return ratio["ratio"]



def close_report():

    prices = get_close_prices()
    ratio = get_ratio_history()

    current = ratio.iloc[-1]

    avg30 = ratio.tail(30).mean()
    avg90 = ratio.tail(90).mean()

    deviation = ((current - avg90) / avg90) * 100


    if deviation < -10:
        signal = "🟢 BUY ZONE"
    elif deviation > 10:
        signal = "🔴 EXPENSIVE"
    else:
        signal = "🟡 NEUTRAL"


    msg = f"""
🌙 AI Market Close Report

Date:
{prices['SNDK']['date']}


📌 Pair Trade

SNDK:
${prices['SNDK']['price']:.2f}

NBIS:
${prices['NBIS']['price']:.2f}


⚖️ SNDK/NBIS Ratio

Current:
{current:.4f}

30D:
{avg30:.4f}

90D:
{avg90:.4f}

Deviation:
{deviation:.2f}%


Signal:
{signal}


🧠 AI Basket


NVDA:
${prices['NVDA']['price']:.2f}

MU:
${prices['MU']['price']:.2f}

TSM:
${prices['TSM']['price']:.2f}

GOOGL:
${prices['GOOGL']['price']:.2f}

AMZN:
${prices['AMZN']['price']:.2f}


Generated:
{datetime.now()}
"""

    send_message(msg)



def premarket_report():

    msg = """
🌅 AI Market Pre-market Monitor

Pre-market data version

SNDK / NBIS
NVDA
MU
TSM
GOOGL
AMZN

Detailed pre-market integration coming next.
"""

    send_message(msg)



# режим запуска

mode = os.environ.get("REPORT_TYPE", "close")


if mode == "premarket":
    premarket_report()
else:
    close_report()
