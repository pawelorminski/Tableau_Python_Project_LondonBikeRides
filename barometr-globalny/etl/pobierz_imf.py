"""ETL: dane IMF (World Economic Outlook, Balance of Payments) przez SDMX REST.

TODO: dokładna składnia zapytań SDMX (dataservices.imf.org) wymaga
przetestowania na żywym API — struktura endpointów i nazwy wymiarów
zmieniały się między wersjami IMF Data API (obecnie "IMF Data" v3,
https://data.imf.org, następca starego dataservices.imf.org SDMX 2.1).
Zanim ten skrypt pójdzie na produkcję:
  1. Sprawdzić aktualny base URL i wersję API (v3 REST vs SDMX 2.1 CompactData).
  2. Ustalić dokładny dataset ID dla WEO i BOP oraz listę wymiarów
     (indicator, ref_area/country, freq) w kolejności wymaganej przez API.
  3. Zweryfikować format kodów krajów (ISO3 vs kody IMF) i wskaźników
     (seria_template z registry_wskaznikow.yaml, np. "NGDP_RPCH.{country}").
  4. Sprawdzić limity zapytań i czy wymagany jest klucz/subskrypcja.

Docelowa struktura funkcji poniżej jest gotowa do wypełnienia — sygnatury
i przepływ (rejestr -> zapytanie -> wiersze -> zapis) nie powinny się zmienić.
"""

import sys

from etl.wspolne import wczytaj_rejestr_krajow, wczytaj_rejestr_wskaznikow, zapisz_wiersze

BASE_URL = "https://dataservices.imf.org/REST/SDMX_JSON.svc"  # TODO: zweryfikować / zaktualizować
ZRODLA_OBSLUGIWANE = {"IMF_WEO", "IMF_BOP", "IMF_IFS"}


def pobierz_serie_imf(seria_template: str, kod_kraju: str) -> list[dict]:
    """TODO: zbudować właściwe zapytanie SDMX i sparsować odpowiedź.

    seria_template pochodzi z registry_wskaznikow.yaml, np. "NGDP_RPCH.{country}".
    Powinno zwrócić listę wierszy: kraj_kod, wskaznik_id, data, wartosc, zrodlo.
    """
    raise NotImplementedError("Wymaga ustalenia dokładnego formatu zapytania SDMX na żywym API IMF.")


def main() -> None:
    wskazniki = [w for w in wczytaj_rejestr_wskaznikow() if w.get("zrodlo") in ZRODLA_OBSLUGIWANE]
    kraje = wczytaj_rejestr_krajow()

    if not wskazniki:
        print("[IMF] Brak aktywnych wskaźników z IMF w rejestrze.")
        return

    wszystkie_wiersze = []
    for wskaznik in wskazniki:
        for kraj in kraje:
            try:
                wszystkie_wiersze.extend(
                    pobierz_serie_imf(wskaznik["seria_template"], kraj["kod"])
                )
            except NotImplementedError as e:
                print(f"[IMF] {wskaznik['id']}/{kraj['kod']}: {e}", file=sys.stderr)
                return  # skrypt-szkielet: przerywamy przy pierwszym TODO

    if wszystkie_wiersze:
        liczba = zapisz_wiersze(wszystkie_wiersze)
        print(f"[IMF] Zapisano {liczba} wierszy.")


if __name__ == "__main__":
    main()
