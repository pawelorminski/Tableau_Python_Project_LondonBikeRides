"""ETL: kursy walut z NBP (api.nbp.pl). Bez klucza API.

Pobiera średnie kursy wybranych walut względem PLN z tabeli A NBP i zapisuje
je do fakty_makro jako fx_<waluta>_pln. api.nbp.pl nie udostępnia stóp
procentowych banku centralnego (tylko kursy walut i ceny złota), więc te
wskaźniki (policy_rate) trzeba ciągnąć z innego źródła (BIS/FRED wg rejestru).
"""

import sys

import requests

from etl.wspolne import zapisz_wiersze

BASE_URL = "https://api.nbp.pl/api/exchangerates/rates/A"
WALUTY = ["USD", "EUR", "GBP", "CHF"]
KRAJ_KOD = "POL"
ZRODLO = "NBP"


def pobierz_kurs(waluta: str, liczba_notowan: int = 1) -> list[dict]:
    """Pobiera ostatnie `liczba_notowan` średnich kursów danej waluty z tabeli A NBP."""
    url = f"{BASE_URL}/{waluta}/last/{liczba_notowan}/?format=json"
    odpowiedz = requests.get(url, timeout=15)
    odpowiedz.raise_for_status()
    dane = odpowiedz.json()
    return [
        {
            "kraj_kod": KRAJ_KOD,
            "wskaznik_id": f"fx_{waluta.lower()}_pln",
            "data": notowanie["effectiveDate"],
            "wartosc": notowanie["mid"],
            "zrodlo": ZRODLO,
        }
        for notowanie in dane["rates"]
    ]


def main() -> None:
    wszystkie_wiersze = []
    for waluta in WALUTY:
        try:
            wszystkie_wiersze.extend(pobierz_kurs(waluta))
        except requests.RequestException as e:
            print(f"[NBP] Błąd pobierania {waluta}: {e}", file=sys.stderr)

    if not wszystkie_wiersze:
        print("[NBP] Brak danych do zapisania.")
        return

    try:
        liczba = zapisz_wiersze(wszystkie_wiersze)
        print(f"[NBP] Zapisano {liczba} wierszy.")
    except RuntimeError as e:
        print(f"[NBP] Pominięto zapis do bazy ({e}). Pobrane dane:")
        for w in wszystkie_wiersze:
            print(" ", w)


if __name__ == "__main__":
    main()
