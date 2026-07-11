"""Funkcje pomocnicze współdzielone przez skrypty ETL."""

import os
from datetime import date, datetime
from pathlib import Path

import yaml

KATALOG_DANYCH = Path(__file__).resolve().parent.parent / "data"
TABELA_FAKTY = "fakty_makro"

DATA_MIN = date(1950, 1, 1)


def wczytaj_rejestr_wskaznikow(tylko_aktywne: bool = True) -> list[dict]:
    """Wczytuje data/registry_wskaznikow.yaml. Domyślnie zwraca tylko wskaźniki z aktywny: true."""
    sciezka = KATALOG_DANYCH / "registry_wskaznikow.yaml"
    with open(sciezka, "r", encoding="utf-8") as f:
        wskazniki = yaml.safe_load(f) or []
    if tylko_aktywne:
        wskazniki = [w for w in wskazniki if w.get("aktywny")]
    return wskazniki


def wczytaj_rejestr_krajow() -> list[dict]:
    """Wczytuje data/registry_krajow.yaml."""
    sciezka = KATALOG_DANYCH / "registry_krajow.yaml"
    with open(sciezka, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or []


def waliduj_wiersz(wiersz: dict) -> None:
    """Podstawowa walidacja wiersza faktu przed zapisem. Rzuca ValueError przy problemie."""
    wymagane = ("kraj_kod", "wskaznik_id", "data", "wartosc", "zrodlo")
    for pole in wymagane:
        if wiersz.get(pole) is None:
            raise ValueError(f"Brak wartości dla pola '{pole}' w wierszu: {wiersz}")

    data_wiersza = wiersz["data"]
    if isinstance(data_wiersza, str):
        data_wiersza = datetime.strptime(data_wiersza, "%Y-%m-%d").date()
    if not (DATA_MIN <= data_wiersza <= date.today()):
        raise ValueError(f"Data poza sensownym zakresem ({DATA_MIN}..dziś): {data_wiersza}")


def _klient_supabase():
    from supabase import Client, create_client

    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    if not url or not key:
        raise RuntimeError(
            "Brak SUPABASE_URL / SUPABASE_KEY w środowisku. Ustaw je w .env lub sekretach GitHub Actions."
        )
    return create_client(url, key)


def zapisz_wiersze(wiersze: list[dict]) -> int:
    """Upsert listy wierszy do tabeli fakty_makro, klucz konfliktu: kraj_kod+wskaznik_id+data.

    Każdy wiersz to dict z polami: kraj_kod, wskaznik_id, data (YYYY-MM-DD), wartosc, zrodlo.
    Zwraca liczbę zapisanych wierszy.
    """
    if not wiersze:
        return 0

    for wiersz in wiersze:
        waliduj_wiersz(wiersz)

    klient = _klient_supabase()
    klient.table(TABELA_FAKTY).upsert(
        wiersze, on_conflict="kraj_kod,wskaznik_id,data"
    ).execute()
    return len(wiersze)
