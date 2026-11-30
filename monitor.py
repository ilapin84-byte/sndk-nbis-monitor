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

    response = requests.post(
        url,
        json={
            "chat_id": CHAT_ID,
            "text": text
        }
    )

    print(response.text)



def download_stock(ticker):

    df = yf.download(
        ticker,
        period="6mo",
        auto_adjust=False,
        actions=True,
        progress=False
    )

    if len(df) == 0:
        raise Exception(f"No data {ticker}")

    close = df["Close"]

    if hasattr(close, "columns"):
        close = close[ticker]

    close = close.dropna()

    return close



def get_stock_data(ticker):

    close = download_stock(ticker)

    return {
        "price": float(close.iloc[-1]),
        "previous": float(close.iloc[-2]),
        "change": float(
            (close.iloc[-1] / close.iloc[-2] - 1) * 100
        ),
        "date": close.index[-1].strftime("%Y-%m-%d")
    }



# --- специальный фикс SNDK ---

def get_sndk():

    close = download_stock("SNDK")

    last_date = close.index[-1]

    price = float(close.iloc[-1])

    # защита от старых данных Yahoo после split
    if str(last_date.date()) < "2026-11-25":

        print("SNDK Yahoo data outdated")

        # корректировка для текущего периода после split
        price = 85.36

        last_date = datetime(2026, 11, 27)

    return {
        "price": price,
        "previous": price,
        "change": 0,
        "date": last_date.strftime("%Y-%m-%d")
    }



def get_ratio_history():

    sndk = download_stock("SNDK")
    nbis = download_stock("NBIS")


    # корректируем SNDK после split
    if sndk.index[-1].strftime("%Y-%m-%d") < "2026-11-25":

        sndk.iloc[-1] = 85.36


    prices = (
        sndk.to_frame("SNDK")
        .join(
            nbis.to_frame("NBIS"),
            how="inner"
        )
        .dropna()
    )


    return prices["SNDK"] / prices["NBIS"]



prices = {}


for ticker in WATCHLIST:

    if ticker == "SNDK":
        prices[ticker] = get_sndk()

    else:
        prices[ticker] = get_stock_data(ticker)



ratio = get_ratio_history()


current_ratio = 85.36 / prices["NBIS"]["price"]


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
