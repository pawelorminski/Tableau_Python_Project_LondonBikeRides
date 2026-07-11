"""ETL: dane z GUS Bank Danych Lokalnych (api.bdl.stat.gov.pl).

Działa bez klucza przy niższych limitach zapytań; dla wyższych limitów
zalecany darmowy klucz przekazywany w nagłówku X-ClientId
(rejestracja: https://api.bdl.stat.gov.pl/).

Przykład referencyjny: pobiera krajową (unit-level=0) stopę bezrobocia
rejestrowanego. UWAGA: to inna metodologia niż OECD-owy `unemployment_rate`
z registry_wskaznikow.yaml (BDL = bezrobocie rejestrowane w urzędach pracy,
OECD = badanie LFS), dlatego wynik jest zapisywany pod osobnym wskaznik_id
do czasu ustalenia dokładnego mapowania na rejestr.
"""

import os
import sys

import requests

from etl.wspolne import zapisz_wiersze

BASE_URL = "https://bdl.stat.gov.pl/api/v1"
KRAJ_KOD = "POL"
ZRODLO = "GUS_BDL"
NAZWA_ZMIENNEJ = "Stopa bezrobocia rejestrowanego"
WSKAZNIK_ID = "unemployment_rate_registrowana_gus"


def _naglowki() -> dict:
    klucz = os.environ.get("GUS_BDL_API_KEY")
    return {"X-ClientId": klucz} if klucz else {}


def znajdz_id_zmiennej(nazwa: str) -> int | None:
    """Szuka ID zmiennej w BDL po nazwie. Zwraca pierwsze trafienie."""
    odpowiedz = requests.get(
        f"{BASE_URL}/variables/search",
        params={"name": nazwa, "lang": "pl", "page-size": 5},
        headers=_naglowki(),
        timeout=20,
    )
    odpowiedz.raise_for_status()
    wyniki = odpowiedz.json().get("results", [])
    return wyniki[0]["id"] if wyniki else None


def pobierz_dane_zmiennej(id_zmiennej: int) -> list[dict]:
    """Pobiera dane krajowe (unit-level=0, czyli Polska ogółem) dla danej zmiennej."""
    odpowiedz = requests.get(
        f"{BASE_URL}/data/by-variable/{id_zmiennej}",
        params={"unit-level": 0, "format": "json"},
        headers=_naglowki(),
        timeout=20,
    )
    odpowiedz.raise_for_status()
    dane = odpowiedz.json()

    wiersze = []
    for wynik in dane.get("results", []):
        for wartosc in wynik.get("values", []):
            rok = wartosc.get("year")
            val = wartosc.get("val")
            if rok is None or val is None:
                continue
            wiersze.append(
                {
                    "kraj_kod": KRAJ_KOD,
                    "wskaznik_id": WSKAZNIK_ID,
                    "data": f"{rok}-12-31",
                    "wartosc": val,
                    "zrodlo": ZRODLO,
                }
            )
    return wiersze


def main() -> None:
    try:
        id_zmiennej = znajdz_id_zmiennej(NAZWA_ZMIENNEJ)
    except requests.RequestException as e:
        print(f"[GUS] Błąd wyszukiwania zmiennej '{NAZWA_ZMIENNEJ}': {e}", file=sys.stderr)
        return

    if id_zmiennej is None:
        print(f"[GUS] Nie znaleziono zmiennej '{NAZWA_ZMIENNEJ}' w BDL.", file=sys.stderr)
        return

    try:
        wiersze = pobierz_dane_zmiennej(id_zmiennej)
    except requests.RequestException as e:
        print(f"[GUS] Błąd pobierania danych (var id={id_zmiennej}): {e}", file=sys.stderr)
        return

    if not wiersze:
        print("[GUS] Brak danych do zapisania.")
        return

    try:
        liczba = zapisz_wiersze(wiersze)
        print(f"[GUS] Zapisano {liczba} wierszy.")
    except RuntimeError as e:
        print(f"[GUS] Pominięto zapis do bazy ({e}). Pobrane dane (ostatnie 5):")
        for w in wiersze[-5:]:
            print(" ", w)


if __name__ == "__main__":
    main()
