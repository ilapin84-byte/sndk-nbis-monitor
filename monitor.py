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
        },
        timeout=20
    )


def get_history(ticker):

    df = yf.Ticker(ticker).history(
        period="1y",
        auto_adjust=True
    )

    return df.dropna()


def get_stock(ticker):

    df = get_history(ticker)

    close = df["Close"]

    price = float(close.iloc[-1])
    previous = float(close.iloc[-2])

    change = (
        (price / previous) - 1
    ) * 100

    return {
        "price": price,
        "change": change
    }


def get_ratio_history():

    sndk = get_history("SNDK")["Close"]
    nbis = get_history("NBIS")["Close"]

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

    prices[ticker] = get_stock(ticker)

# =========================
# Ratio calculations
# =========================


ratio = get_ratio_history()


current_ratio = (
    prices["SNDK"]["price"]
    /
    prices["NBIS"]["price"]
)


previous_ratio = float(ratio.iloc[-2])


ratio_daily_change = (
    (current_ratio / previous_ratio) - 1
) * 100



# Relative performance

relative_strength = (
    prices["SNDK"]["change"]
    -
    prices["NBIS"]["change"]
)


if relative_strength > 0:

    ratio_trend = "📈 SNDK outperforming NBIS"

else:

    ratio_trend = "📉 NBIS outperforming SNDK"



# Historical statistics

avg30 = float(
    ratio.tail(30).mean()
)


avg90 = float(
    ratio.tail(90).mean()
)


std90 = float(
    ratio.tail(90).std()
)


zscore = (
    current_ratio - avg90
) / std90



deviation = (
    (current_ratio - avg90)
    /
    avg90
) * 100



# Percentile

percentile = (
    (ratio.tail(90) < current_ratio)
    .sum()
    /
    len(ratio.tail(90))
) * 100



# Signal

if zscore <= -2:

    signal = "🟢 BUY ZONE"

elif zscore >= 2:

    signal = "🔴 EXTREME"

else:

    signal = "🟡 NEUTRAL"



# =========================
# AI Basket
# =========================


ai_moves = []


for ticker in AI_BASKET:

    ai_moves.append(
        prices[ticker]["change"]
    )


ai_average = (
    sum(ai_moves)
    /
    len(ai_moves)
)



top_ai = max(
    AI_BASKET,
    key=lambda x: prices[x]["change"]
)


worst_ai = min(
    AI_BASKET,
    key=lambda x: prices[x]["change"]
)



if ai_average > 2:

    ai_mood = "🟢 RISK ON"

elif ai_average < -2:

    ai_mood = "🔴 RISK OFF"

else:

    ai_mood = "🟡 NEUTRAL"

id="8k9q2m"
# =========================
# Telegram Report
# =========================


message = f"""
🌙 AI Market Close Report


📅 Date:
{datetime.now().strftime("%Y-%m-%d")}


━━━━━━━━━━━━━━━━━━


📌 Pair Trade


🟦 SNDK

${prices['SNDK']['price']:.2f}
({prices['SNDK']['change']:+.2f}%)


🟩 NBIS

${prices['NBIS']['price']:.2f}
({prices['NBIS']['change']:+.2f}%)



━━━━━━━━━━━━━━━━━━


⚖️ SNDK / NBIS Ratio


Current:

{current_ratio:.4f}


Previous day:

{previous_ratio:.4f}


Daily change:

{ratio_daily_change:+.2f}%



Relative strength:

{relative_strength:+.2f}%


Trend:

{ratio_trend}



━━━━━━━━━━━━━━━━━━


📊 Historical


30D:

{avg30:.4f}


90D:

{avg90:.4f}


Deviation:

{deviation:+.2f}%


Z-score:

{zscore:+.2f}


Percentile:

{percentile:.0f}%



Signal:

{signal}



━━━━━━━━━━━━━━━━━━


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



━━━━━━━━━━━━━━━━━━


🚀 Top AI Performer:

{top_ai}

{prices[top_ai]['change']:+.2f}%



📉 Weakest AI Performer:

{worst_ai}

{prices[worst_ai]['change']:+.2f}%



AI Basket Average:

{ai_average:+.2f}%


AI Mood:

{ai_mood}



━━━━━━━━━━━━━━━━━━


🤖 AI Summary


SNDK/NBIS:

{ratio_trend}


AI sector:

{ai_mood}


Leader:

{top_ai}



Generated:

{datetime.now()}
"""


print(message)


send_message(message)
