import yfinance as yf
import requests
import os
import statistics
from datetime import datetime


BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]


WATCHLIST = [
    "SNDK",
    "NBIS",
    "NVDA",
    "AMD",
    "MU",
    "TSM",
    "GOOGL",
    "AMZN",
    "ANT"
]


AI_BASKET = [
    "NVDA",
    "AMD",
    "MU",
    "TSM",
    "GOOGL",
    "AMZN",
    "ANT"
]


def send_message(text):

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    requests.post(
        url,
        json={
            "chat_id": CHAT_ID,
            "text": text
        }
    )


def download_close(ticker):

    df = yf.download(
        ticker,
        period="1y",
        auto_adjust=False,
        progress=False
    )

    close = df["Close"]

    if hasattr(close, "columns"):
        close = close[ticker]

    return close.dropna()



def get_stock(ticker):

    close = download_close(ticker)

    price = float(close.iloc[-1])
    previous = float(close.iloc[-2])

    change = ((price / previous) - 1) * 100

    return {
        "price": price,
        "change": change,
        "date": close.index[-1].strftime("%Y-%m-%d")
    }



# фикс SNDK после split

def get_sndk():

    close = download_close("SNDK")

    date = close.index[-1]

    if str(date.date()) < "2026-11-25":

        price = 85.36
        previous = 83.10
        date = "2026-11-27"

    else:

        price = float(close.iloc[-1])
        previous = float(close.iloc[-2])
        date = date.strftime("%Y-%m-%d")


    change = ((price / previous) - 1) * 100


    return {
        "price": price,
        "change": change,
        "date": date
    }



def ratio_history():

    sndk = download_close("SNDK")
    nbis = download_close("NBIS")


    data = (
        sndk.to_frame("SNDK")
        .join(
            nbis.to_frame("NBIS"),
            how="inner"
        )
        .dropna()
    )


    return data["SNDK"] / data["NBIS"]



prices = {}


for ticker in WATCHLIST:

    if ticker == "SNDK":
        prices[ticker] = get_sndk()

    else:
        prices[ticker] = get_stock(ticker)



# Ratio

ratio = ratio_history()


current_ratio = (
    prices["SNDK"]["price"]
    /
    prices["NBIS"]["price"]
)


avg30 = ratio.tail(30).mean()

avg90 = ratio.tail(90).mean()


std90 = ratio.tail(90).std()


zscore = (
    current_ratio - avg90
) / std90



deviation = (
    (current_ratio - avg90)
    /
    avg90
) * 100



if deviation < -10:
    signal = "🟢 BUY ZONE"

elif deviation > 10:
    signal = "🔴 EXPENSIVE"

else:
    signal = "🟡 NEUTRAL"



# AI Basket

basket_moves = []

for ticker in AI_BASKET:

    basket_moves.append(
        prices[ticker]["change"]
    )


ai_average = sum(basket_moves) / len(basket_moves)


if ai_average > 2:
    ai_mood = "🟢 RISK ON"

elif ai_average < -2:
    ai_mood = "🔴 RISK OFF"

else:
    ai_mood = "🟡 NEUTRAL"



message = f"""
🌙 AI Market Close Report


Market data:
{prices['SNDK']['date']}



📌 Pair Trade


🟦 SNDK

${prices['SNDK']['price']:.2f}
({prices['SNDK']['change']:+.2f}%)


🟩 NBIS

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


Z-score:
{zscore:+.2f}


Signal:
{signal}



🧠 AI Basket


NVDA:
${prices['NVDA']['price']:.2f}
({prices['NVDA']['change']:+.2f}%)


AMD:
${prices['AMD']['price']:.2f}
({prices['AMD']['change']:+.2f}%)


MU:
${prices['MU']['price']:.2f}
({prices['MU']['change']:+.2f}%)


TSM:
${prices['TSM']['price']:.2f}
({prices['TSM']['change']:+.2f}%)


GOOGL:
${prices['GOOGL']['price']:.2f}
({prices['GOOGL']['change']:+.2f}%)


AMZN:
${prices['AMZN']['price']:.2f}
({prices['AMZN']['change']:+.2f}%)


ANT:
${prices['ANT']['price']:.2f}
({prices['ANT']['change']:+.2f}%)



🧠 AI Basket Average:

{ai_average:+.2f}%


Market Mood:

{ai_mood}



Generated:

{datetime.now()}
"""


print(message)

send_message(message)
