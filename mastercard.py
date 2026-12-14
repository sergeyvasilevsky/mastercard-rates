
import json
import logging
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from pathlib import Path

from curl_cffi import requests

logging.basicConfig(level=logging.INFO)

URL = (
    "https://www.mastercard.com/marketingservices/public/"
    "mccom-services/currency-conversions/conversion-rates"
)

params = {
    "exchange_date": datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date().isoformat(),
    "transaction_currency": "VND",
    "cardholder_billing_currency": "USD",
    "bank_fee": "0",
    "transaction_amount": "1",
}

response = requests.get(
    URL,
    params=params,
    impersonate="chrome",
    headers={
        "Accept": "*/*",
        "Referer": (
            "https://www.mastercard.com/by/ru/personal/"
            "get-support/currency-exchange-rate-converter.html"
        ),
    },
    timeout=30,
)

if response.status_code != 200:
    print("HTTP status:", response.status_code)
    print("Response headers:", dict(response.headers))
    print("Response body:", response.text)
    print("Request URL:", response.url)

    raise RuntimeError("Mastercard API request failed")

data = response.json()["data"]

rate = data["conversionRate"]
rate_date = data["fxDate"]

if float(rate) <= 0:
    raise ValueError("Invalid conversion rate")

result = {
    "source": "Mastercard",
    "currency": "VND/USD",
    "rate": rate,
    "rate_date": rate_date,
    "fetched_at": datetime.now(timezone.utc).isoformat(),
}

output = Path(__file__).parent / "mastercard.json"

output.write_text(
    json.dumps(result, ensure_ascii=False, indent=4) + "\n",
    encoding="utf-8",
)

logging.info("Mastercard rate updated: %s (%s)", rate, rate_date)
