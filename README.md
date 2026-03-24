# ORNO OR-WE-517 PRO

![ORNO OR-WE-517 PRO](brand/banner.png)

Integracja custom do **Home Assistant 2026.x** dla licznika **ORNO OR-WE-517 PRO** pracującego przez **Modbus TCP ↔ RS485**.

Projekt pozwala dodać licznik przez UI, wybrać odczytywane sensory jeszcze przed instalacją, ustawić interwał odczytu, timeout połączenia oraz później zmienić parametry przez **Opcje** i **Skonfiguruj ponownie**.

## Najważniejsze funkcje

- konfiguracja przez UI (`config_flow`), bez YAML,
- wybór odczytywanych sensorów podczas dodawania integracji,
- późniejsza zmiana listy sensorów w **Opcjach**,
- zmiana hosta, portu, `unit_id` i nazwy przez **Skonfiguruj ponownie**,
- grupowanie odczytów do bloków rejestrów dla mniejszego obciążenia magistrali,
- obsługa Home Assistant 2026.x,
- lokalna komunikacja `local_polling`.

## Domyślne parametry

- **Port TCP:** `4196`
- **Unit ID / adres Modbus:** `2`
- **Interwał odczytu:** `15 s`
- **Timeout:** `3.0 s`

## Obsługiwane odczyty

Integracja udostępnia między innymi:

- napięcia L1 / L2 / L3,
- częstotliwość,
- prądy L1 / L2 / L3,
- moc czynną, bierną i pozorną,
- współczynnik mocy,
- energię czynną i bierną.

Dokładna lista sensorów znajduje się w pliku:

`custom_components/orno_517/const.py`

## Struktura repozytorium

```text
brand/
├── banner.png
├── icon.png
└── logo.svg

custom_components/
└── orno_517/
    ├── __init__.py
    ├── config_flow.py
    ├── const.py
    ├── coordinator.py
    ├── manifest.json
    ├── modbus_client.py
    ├── sensor.py
    ├── strings.json
    └── translations/
        ├── en.json
        └── pl.json
```

## Instalacja ręczna

1. Pobierz repozytorium jako ZIP lub sklonuj je z GitHub.
2. Skopiuj folder `custom_components/orno_517` do swojego Home Assistant:
   - `config/custom_components/orno_517`
3. Zrestartuj Home Assistant.
4. Przejdź do:
   - **Ustawienia → Urządzenia i usługi → Dodaj integrację**
5. Wyszukaj:
   - **ORNO OR-WE-517 PRO**
6. Uzupełnij:
   - adres IP bramki,
   - port TCP,
   - `Unit ID` licznika,
   - nazwę urządzenia.
7. W kolejnym kroku wybierz sensory, interwał i timeout.

## Aktualizacja

1. Podmień folder `custom_components/orno_517` na nowszą wersję.
2. Zrestartuj Home Assistant.
3. W razie potrzeby użyj:
   - **Opcje** – zmiana interwału, timeoutu i listy sensorów,
   - **Skonfiguruj ponownie** – zmiana parametrów połączenia.

## Wymagania

- Home Assistant `2026.x`
- licznik ORNO OR-WE-517 PRO,
- bramka Modbus TCP ↔ RS485,
- poprawnie ustawiony adres Modbus licznika.

## Rozwiązywanie problemów

### Integracja nie łączy się z bramką
Sprawdź:
- adres IP,
- port TCP,
- zasilanie bramki,
- czy Home Assistant ma dostęp do sieci urządzenia.

### Bramka odpowiada, ale brak danych z licznika
Sprawdź:
- `Unit ID / adres Modbus`,
- okablowanie RS485 A/B,
- terminację i parametry transmisji po stronie bramki,
- czy licznik faktycznie odpowiada na odczyt Modbus.

### Odczyt jest niestabilny
Zmniejsz liczbę zaznaczonych sensorów albo zwiększ interwał odczytu.

## Licencja

To repozytorium jest objęte **licencją autorską z zastrzeżeniem wszystkich praw**.

Plik `LICENSE` określa, że bez uprzedniej pisemnej zgody autora nie wolno między innymi:

- sprzedawać integracji,
- rozpowszechniać zmodyfikowanych wersji,
- publikować przeróbek jako własnego projektu,
- używać projektu komercyjnie.

## Autor

Autor projektu: **sza86**
