import yfinance as yf
import requests
import os
from datetime import datetime


BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]


def send_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    response = requests.post(
        url,
        json={
            "chat_id": CHAT_ID,
            "text": text
        }
    )

    print("Telegram response:")
    print(response.text)


# Загружаем данные
sndk = yf.download(
    "SNDK",
    period="1y",
    auto_adjust=True,
    progress=False
)

nbis = yf.download(
    "NBIS",
    period="1y",
    auto_adjust=True,
    progress=False
)


# Проверяем структуру данных
print("SNDK columns:")
print(sndk.columns)

print("NBIS columns:")
print(nbis.columns)


# Берем цены закрытия
sndk_close = sndk["Close"].copy()
nbis_close = nbis["Close"].copy()


# Если Yahoo вернул MultiIndex
if hasattr(sndk_close, "columns"):
    sndk_close = sndk_close["SNDK"]

if hasattr(nbis_close, "columns"):
    nbis_close = nbis_close["NBIS"]


# Убираем пустые значения
prices = (
    sndk_close.to_frame("SNDK")
    .join(
        nbis_close.to_frame("NBIS"),
        how="inner"
    )
    .dropna()
)


# Ratio
ratio_history = prices["SNDK"] / prices["NBIS"]


current_ratio = ratio_history.iloc[-1]

avg30 = ratio_history.tail(30).mean()

avg90 = ratio_history.tail(90).mean()


deviation = ((current_ratio - avg90) / avg90) * 100


# Сигнал
if deviation <= -10:
    signal = "🟢 BUY ZONE"
elif deviation >= 10:
    signal = "🔴 EXPENSIVE"
else:
    signal = "🟡 NEUTRAL"


current_sndk = prices["SNDK"].iloc[-1]
current_nbis = prices["NBIS"].iloc[-1]


message = f"""
📊 SNDK / NBIS Monitor

🟦 SanDisk (SNDK)
${current_sndk:.2f}

🟩 Nebius (NBIS)
${current_nbis:.2f}


⚖️ Ratio
{current_ratio:.4f}


📈 Historical average

30 days:
{avg30:.4f}

90 days:
{avg90:.4f}


Deviation from 90D:
{deviation:.2f}%


Signal:
{signal}


🕒 Time:
{datetime.now()}
"""


print(message)

send_message(message)
