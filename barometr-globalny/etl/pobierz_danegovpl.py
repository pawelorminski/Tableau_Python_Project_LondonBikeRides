"""ETL: zbiory danych z dane.gov.pl (api.dane.gov.pl), katalog CKAN-podobny.

Traktowane jako źródło uzupełniające dla zbiorów resortowych — nie jako
główne źródło szeregów makro (te lepiej ciągnąć z GUS BDL i IMF, patrz
pobierz_gus.py i pobierz_imf.py).

TODO: dokumentacja Swagger jest pod https://api.dane.gov.pl/doc — to katalog
agregujący ok. 25 tys. zbiorów, z czego ok. 400 ma bezpośrednie API. Zanim
ten skrypt pójdzie na produkcję:
  1. Zidentyfikować konkretne zbiory/zasoby (dataset + resource id) istotne
     dla projektu (np. dane resortowe uzupełniające rejestr wskaźników).
  2. Sprawdzić strukturę odpowiedzi konkretnego zasobu (format danych bywa
     różny: CSV, XLSX, JSON w zależności od zbioru) — endpoint
     /1.4/datasets/{id} zwraca metadane, /1.4/resources/{id}/data dane tabelaryczne.
  3. Ustalić mapowanie kolumn zasobu na pola fakty_makro (kraj_kod,
     wskaznik_id, data, wartosc, zrodlo) — wymaga to znajomości konkretnego
     zbioru, więc nie da się tego zgeneralizować bez wyboru zbioru docelowego.

Docelowa struktura funkcji poniżej jest gotowa do wypełnienia.
"""

import sys

from etl.wspolne import zapisz_wiersze

BASE_URL = "https://api.dane.gov.pl/1.4"  # TODO: zweryfikować aktualną wersję API

# TODO: uzupełnić listą konkretnych zasobów do pobrania, np.:
# ZASOBY_DO_POBRANIA = [{"resource_id": "12345", "wskaznik_id": "..."}]
ZASOBY_DO_POBRANIA: list[dict] = []


def pobierz_zasob(resource_id: str) -> list[dict]:
    """TODO: pobrać dane zasobu z dane.gov.pl i zmapować na wiersze fakty_makro.

    Powinno zwrócić listę wierszy: kraj_kod, wskaznik_id, data, wartosc, zrodlo.
    """
    raise NotImplementedError("Wymaga wyboru konkretnego zasobu i sprawdzenia jego struktury na żywo.")


def main() -> None:
    if not ZASOBY_DO_POBRANIA:
        print(
            "[dane.gov.pl] Brak skonfigurowanych zasobów — uzupełnić "
            "ZASOBY_DO_POBRANIA po wybraniu konkretnych zbiorów.",
            file=sys.stderr,
        )
        return

    wszystkie_wiersze = []
    for zasob in ZASOBY_DO_POBRANIA:
        try:
            wszystkie_wiersze.extend(pobierz_zasob(zasob["resource_id"]))
        except NotImplementedError as e:
            print(f"[dane.gov.pl] {zasob['resource_id']}: {e}", file=sys.stderr)
            return

    if wszystkie_wiersze:
        liczba = zapisz_wiersze(wszystkie_wiersze)
        print(f"[dane.gov.pl] Zapisano {liczba} wierszy.")


if __name__ == "__main__":
    main()
