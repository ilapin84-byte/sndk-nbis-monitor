import yfinance as yf
import requests
import os
from datetime import datetime


BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]


def send_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = requests.post(url, json={
        "chat_id": CHAT_ID,
        "text": text
    })

    print(response.text)


# Получаем историю
sndk = yf.download("SNDK", period="1y", auto_adjust=True)
nbis = yf.download("NBIS", period="1y", auto_adjust=True)


# Считаем ratio
ratio_history = sndk["Close"]["SNDK"] / nbis["Close"]["NBIS"]


current_ratio = ratio_history.iloc[-1]

avg30 = ratio_history.tail(30).mean()
avg90 = ratio_history.tail(90).mean()


deviation = ((current_ratio - avg90) / avg90) * 100


if deviation < -10:
    signal = "🟢 BUY ZONE"
elif deviation > 10:
    signal = "🔴 EXPENSIVE"
else:
    signal = "🟡 NEUTRAL"


message = f"""
📊 SNDK / NBIS Monitor

SNDK:
${sndk['Close']['SNDK'].iloc[-1]:.2f}

NBIS:
${nbis['Close']['NBIS'].iloc[-1]:.2f}


⚖️ Ratio:
{current_ratio:.4f}


📈 Historical average:

30 days:
{avg30:.4f}

90 days:
{avg90:.4f}


Deviation from 90D:
{deviation:.1f}%


Signal:
{signal}


Time:
{datetime.now()}
"""


print(message)

send_message(message)
