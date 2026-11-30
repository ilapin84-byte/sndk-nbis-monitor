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

    print("Telegram response:")
    print(response.text)


sndk = yf.Ticker("SNDK")
nbis = yf.Ticker("NBIS")

sndk_price = sndk.fast_info["lastPrice"]
nbis_price = nbis.fast_info["lastPrice"]

ratio = sndk_price / nbis_price
presplit_ratio = (sndk_price * 8) / nbis_price


message = f"""
📊 SNDK / NBIS Monitor

SanDisk:
${sndk_price:.2f}

Nebius:
${nbis_price:.2f}

Ratio:
{ratio:.4f}

Pre-split Ratio:
{presplit_ratio:.3f}

Time:
{datetime.now()}
"""


print(message)

send_message(message)
