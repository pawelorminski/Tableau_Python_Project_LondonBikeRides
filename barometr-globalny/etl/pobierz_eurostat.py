"""ETL: dane Eurostat (agregaty UE) przez SDMX REST API.

TODO: dokładna składnia zapytań SDMX (ec.europa.eu/eurostat/api) wymaga
przetestowania na żywym API. Zanim ten skrypt pójdzie na produkcję:
  1. Potwierdzić base URL: https://ec.europa.eu/eurostat/api/dissemination/
     (statistics/1.0/data/{dataset_code}?format=JSON&...).
  2. Ustalić dokładne kody datasetów Eurostat odpowiadające wskaźnikom
     z registry_wskaznikow.yaml (np. prc_hicp_manr dla inflacji HICP,
     gov_10q_ggdebt dla długu publicznego) — kody Eurostat różnią się
     od seria_template zdefiniowanego dla OECD/IMF w rejestrze, więc
     potrzebne jest osobne mapowanie wskaznik_id -> kod_datasetu_eurostat.
  3. Zweryfikować parametry filtrujące (geo=EU27_2020, freq, itd.) i format
     odpowiedzi JSON-stat.
  4. Sprawdzić limity zapytań (Eurostat nie wymaga klucza, ale ma limity).

Docelowa struktura funkcji poniżej jest gotowa do wypełnienia.
"""

import sys

from etl.wspolne import zapisz_wiersze

BASE_URL = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data"  # TODO: zweryfikować

# TODO: uzupełnić mapowanie wskaznik_id (z registry_wskaznikow.yaml) -> kod datasetu Eurostat
MAPOWANIE_WSKAZNIK_NA_DATASET: dict[str, str] = {
    # "cpi_yoy": "prc_hicp_manr",
    # "gov_debt_gdp": "gov_10q_ggdebt",
}


def pobierz_serie_eurostat(kod_datasetu: str, kod_geo: str = "EU27_2020") -> list[dict]:
    """TODO: zbudować zapytanie do Eurostat SDMX/JSON-stat i sparsować odpowiedź.

    Powinno zwrócić listę wierszy: kraj_kod, wskaznik_id, data, wartosc, zrodlo.
    """
    raise NotImplementedError("Wymaga ustalenia dokładnego formatu zapytania na żywym API Eurostat.")


def main() -> None:
    if not MAPOWANIE_WSKAZNIK_NA_DATASET:
        print(
            "[Eurostat] Brak mapowania wskaznik_id -> kod datasetu — uzupełnić "
            "MAPOWANIE_WSKAZNIK_NA_DATASET po sprawdzeniu API na żywo.",
            file=sys.stderr,
        )
        return

    wszystkie_wiersze = []
    for wskaznik_id, kod_datasetu in MAPOWANIE_WSKAZNIK_NA_DATASET.items():
        try:
            wszystkie_wiersze.extend(pobierz_serie_eurostat(kod_datasetu))
        except NotImplementedError as e:
            print(f"[Eurostat] {wskaznik_id}: {e}", file=sys.stderr)
            return

    if wszystkie_wiersze:
        liczba = zapisz_wiersze(wszystkie_wiersze)
        print(f"[Eurostat] Zapisano {liczba} wierszy.")


if __name__ == "__main__":
    main()
