import yfinance as yf
import requests
import os
from datetime import datetime


BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]


WATCHLIST = [
    "SNDK",
    "NBIS",
    "NVDA",
    "MU",
    "TSM",
    "GOOGL",
    "AMZN"
]


def send_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    r = requests.post(
        url,
        json={
            "chat_id": CHAT_ID,
            "text": text
        }
    )

    print(r.text)


def get_history(ticker):

    df = yf.download(
        ticker,
        period="1y",
        auto_adjust=False,
        progress=False
    )

    if len(df) == 0:
        raise Exception(f"No data for {ticker}")

    close = df["Close"]

    if hasattr(close, "columns"):
        close = close[ticker]

    adj = df["Adj Close"]

    if hasattr(adj, "columns"):
        adj = adj[ticker]

    result = {
        "close": close.dropna(),
        "adj": adj.dropna()
    }

    return result



def get_prices():

    data = {}

    for ticker in WATCHLIST:

        h = get_history(ticker)

        close = h["close"]

        data[ticker] = {
            "price": float(close.iloc[-1]),
            "previous": float(close.iloc[-2]),
            "date": close.index[-1].strftime("%Y-%m-%d"),
            "change": (
                (close.iloc[-1] / close.iloc[-2] - 1) * 100
            )
        }

    return data



def get_ratio():

    sndk = get_history("SNDK")["adj"]
    nbis = get_history("NBIS")["adj"]

    prices = (
        sndk.to_frame("SNDK")
        .join(
            nbis.to_frame("NBIS"),
            how="inner"
        )
        .dropna()
    )

    ratio = prices["SNDK"] / prices["NBIS"]

    return ratio



prices = get_prices()

ratio = get_ratio()

current_ratio = ratio.iloc[-1]

avg30 = ratio.tail(30).mean()

avg90 = ratio.tail(90).mean()

deviation = ((current_ratio - avg90) / avg90) * 100


if deviation < -10:
    signal = "🟢 BUY ZONE"
elif deviation > 10:
    signal = "🔴 EXPENSIVE"
else:
    signal = "🟡 NEUTRAL"


message = f"""
🌙 AI Market Close Report

Market data:
{prices['SNDK']['date']}


📌 Pair Trade

SNDK:
${prices['SNDK']['price']:.2f}
({prices['SNDK']['change']:+.2f}%)

NBIS:
${prices['NBIS']['price']:.2f}
({prices['NBIS']['change']:+.2f}%)


⚖️ SNDK/NBIS Ratio

Current:
{current_ratio:.4f}

30D:
{avg30:.4f}

90D:
{avg90:.4f}

Deviation:
{deviation:+.2f}%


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


print(message)

send_message(message)
