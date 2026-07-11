# Barometr Globalny

Narzędzie do zbierania, przechowywania i analizy globalnych danych
makroekonomicznych (Polska jako priorytet, pełne G20, agregaty UE i Świat),
z rejestrem wskaźników umożliwiającym dodawanie nowych bez zmian w kodzie
oraz edukacyjnym modelem symulującym wpływ decyzji fiskalnych i monetarnych
na PKB, dług i bilanse sektorowe.

Dane mają docelowo zasilać automatyczne generowanie treści (Substack, X,
Instagram, LinkedIn) — szablony i prompty do tego celu są w `content/`.

## Struktura

```
barometr-globalny/
├── data/
│   ├── registry_wskaznikow.yaml   # rejestr wskaźników — edytowalny bez zmian w kodzie
│   └── registry_krajow.yaml       # rejestr krajów/agregatów
├── etl/
│   ├── wspolne.py                 # wczytywanie rejestru, zapis do Postgres, walidacja
│   ├── pobierz_nbp.py             # kursy walut NBP — w pełni działający
│   ├── pobierz_gus.py             # dane GUS BDL — w pełni działający
│   ├── pobierz_imf.py             # szkielet, wymaga dopracowania SDMX na żywym API
│   ├── pobierz_eurostat.py        # szkielet, wymaga dopracowania SDMX na żywym API
│   └── pobierz_danegovpl.py       # szkielet, wymaga wyboru konkretnych zbiorów
├── models/
│   └── symulator_sfc.py           # edukacyjny model bilansów sektorowych (Godley/SFC)
├── db/
│   └── schema.sql                 # schemat tabeli fakty_makro (Postgres/Supabase)
├── web/
│   └── README.md                  # placeholder pod dashboard Next.js (etap 2)
└── content/
    ├── prompts/
    └── templates/
```

Workflow GitHub Actions (`.github/workflows/etl_daily.yml`) leży w katalogu
głównym repozytorium (wymóg GitHub Actions), z `working-directory:
barometr-globalny` ustawionym dla wszystkich kroków.

## Uruchomienie lokalne

```bash
cd barometr-globalny
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Zmienne środowiskowe (Supabase) w pliku .env w tym katalogu:
echo "SUPABASE_URL=https://xxxx.supabase.co" >> .env
echo "SUPABASE_KEY=..." >> .env

# Uruchomienie pojedynczego ETL:
python -m etl.pobierz_nbp
python -m etl.pobierz_gus

# Schemat bazy (jednorazowo, w SQL editorze Supabase albo psql):
psql "$DATABASE_URL" -f db/schema.sql
```

Jeśli `SUPABASE_URL`/`SUPABASE_KEY` nie są ustawione, skrypty ETL pobiorą
dane i wypiszą je na ekranie zamiast zapisywać do bazy — przydatne do
szybkiego sprawdzenia, czy pobieranie działa, zanim skonfigurujesz bazę.

## Dodawanie nowego wskaźnika

Nowy wskaźnik dodaje się przez edycję `data/registry_wskaznikow.yaml` —
bez zmian w kodzie ETL, o ile korzysta z już obsługiwanego źródła.

Przykład — dodanie wskaźnika podaży pieniądza M2 dla wszystkich krajów,
źródło IMF IFS:

```yaml
- id: money_supply_m2_yoy
  nazwa_pl: "Podaż pieniądza M2 r/r"
  kategoria: plynnosc
  zrodlo: IMF_IFS
  seria_template: "FMB_XDC.{country}"
  czestotliwosc: miesieczna
  jednostka: procent
  aktywny: true
```

Wskaźniki pochodne (liczone z innych wskaźników, nie pobierane bezpośrednio)
używają pola `formula` zamiast `zrodlo`/`seria_template`, np.:

```yaml
- id: real_interest_rate
  nazwa_pl: "Realna stopa procentowa"
  formula: "policy_rate - cpi_yoy"
  ...
```

Skrypt ETL odpowiadający danemu `zrodlo` (np. `etl/pobierz_imf.py` dla
`IMF_WEO`/`IMF_BOP`/`IMF_IFS`) sam odczytuje aktywne wskaźniki z rejestru
przez `etl.wspolne.wczytaj_rejestr_wskaznikow()` — nowy wpis z `aktywny:
true` zostanie podjęty przy kolejnym uruchomieniu bez żadnych zmian w kodzie.

## Status źródeł danych (stan na dzień budowy repo)

- **NBP** (`etl/pobierz_nbp.py`) — w pełni zaimplementowany (kursy walut,
  tabela A). Nie przetestowany na żywo w tym środowisku — sandbox, w którym
  budowany był ten kod, blokuje wychodzące połączenia do `api.nbp.pl`
  (egress allowlist). Kod jest zgodny z udokumentowanym API; wymaga
  potwierdzenia jednym uruchomieniem `python -m etl.pobierz_nbp` z miejsca
  z pełnym dostępem do sieci.
- **GUS BDL** (`etl/pobierz_gus.py`) — w pełni zaimplementowany (wyszukiwanie
  zmiennej po nazwie + pobranie danych krajowych). Z tego samego powodu co
  wyżej nie przetestowany na żywo w tym środowisku (`bdl.stat.gov.pl`
  zablokowany przez sandbox).
- **IMF, Eurostat, dane.gov.pl** — świadome szkielety z `TODO`, wymagają
  interaktywnego sprawdzenia dokładnej składni SDMX/REST na żywym API.
