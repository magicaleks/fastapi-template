"""
Currency conversion utilities
"""

import xml.etree.ElementTree as ET
from decimal import Decimal
from traceback import print_exception

import httpx
from cachetools import TTLCache, cached

from src.models.base import Currency


@cached(cache=TTLCache(maxsize=1000, ttl=3600))
def get_usd_rate(currency: Currency) -> float:
    try:
        url = "https://www.cbr.ru/scripts/XML_daily.asp"
        response = httpx.get(url)
        response.encoding = "windows-1251"
        root = ET.fromstring(response.text)

        rates = {"RUB": 1}
        for valute in root.findall("Valute"):
            char_code = valute.find("CharCode").text
            nominal = int(valute.find("Nominal").text)
            value = valute.find("Value").text.replace(",", ".")
            rates[char_code] = Decimal(value) / Decimal(nominal)

        if "USD" not in rates:
            raise ValueError("Курс USD не найден в ответе ЦБ.")
        if currency.upper() not in rates:
            raise ValueError(f"Курс {currency.upper()} не найден в ответе ЦБ.")

        currency_to_rub = rates[currency.upper()]
        usd_to_rub = rates["USD"]

        rate = usd_to_rub / currency_to_rub
        return round(float(rate), 2)
    except Exception as exc:
        print_exception(type(exc), exc, exc.__traceback__)
        return 1
