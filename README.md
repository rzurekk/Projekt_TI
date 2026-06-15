# System Zarządzania Biblioteką (Projekt TI)

Aplikacja webowa oparta na Flask i Flask-AppBuilder służąca do zarządzania biblioteką (książkami, czytelnikami oraz wypożyczeniami).

## Funkcjonalności systemu

1. **Zarządzanie zasobami (CRUD):**
   * Pełna obsługa tworzenia, edycji, przeglądania i usuwania dla zasobów: Książki (`Book`), Gatunki (`Genre`), Autorzy (`Author`), Czytelnicy (`Renter`) oraz Wypożyczenia (`BookRental`).

2. **Przypisywanie zasobów do użytkowników:**
   * Wypożyczenia wiążą zasób (`Book`) z czytelnikiem (`Renter`).
   * Profil czytelnika (`Renter`) jest połączony z kontem systemowym (`ab_user`).
   * Zalogowany użytkownik o roli `Renter` ma dostęp do dedykowanego widoku "My Rentals", gdzie widzi wyłącznie swoje przypisane wypożyczenia.

3. **Wyszukiwanie, filtrowanie i sortowanie:**
   * Wyszukiwanie zasobów po zdefiniowanych kolumnach (np. wyszukiwanie książek po tytule, autorze, numerze ISBN czy wewnętrznym ID).
   * Niestandardowy filtr `FilterOverdue` wykrywający przeterminowane wypożyczenia.
   * Domyślne sortowanie danych (np. wypożyczenia od najnowszych) oraz możliwość ręcznego sortowania według kolumn.
   * Zaawansowane sortowanie i filtrowanie w widokach analitycznych (wskaźnik wykorzystania zasobów, zaległości).

4. **Statystyki i analizy:**
   * Wykres kołowy przedstawiający podział książek według statusów (dostępna, wypożyczona, wycofana).
   * Panel administratora/pracownika (Dashboard) prezentujący ogólne wskaźniki liczbowe oraz rankingi: top 10 najczęściej wypożyczanych książek, top 10 najaktywniejszych czytelników, top 10 osób z zaległościami.

5. **Wstrzykiwanie zależności (Dependency Injection):**
   * Serwis logiki biznesowej (`RentalService`) przyjmuje sesję bazy danych (`session`) jako wstrzykiwany konstruktorem parametr, co uniezależnia go od globalnego kontekstu aplikacji.

---

## Uruchomienie aplikacji za pomocą Docker Compose

Aplikacja jest w pełni dockerowana i korzysta z narzędzia `uv` do zarządzania środowiskiem Pythona oraz serwera Gunicorn działającego w trybie jednowątkowym/jednoprocesowym.

### Wymagania
* Zainstalowany Docker oraz Docker Compose.

### Instrukcja uruchomienia

1. Zbuduj i uruchom kontener w tle (baza zostanie automatycznie zainicjalizowana przy pierwszym starcie):
   ```bash
   docker compose up -d --build
   ```

2. Aplikacja będzie dostępna w przeglądarce pod adresem:
   ```
   http://localhost:8080
   ```

3. Zatrzymanie aplikacji:
   ```bash
   docker compose down
   ```

4. Zatrzymanie aplikacji z całkowitym usunięciem wolumenu SQLite i resetem bazy danych:
   ```bash
   docker compose down -v
   ```

### Przechowywanie danych (Persystencja)
Baza danych SQLite (`app.db`) jest zapisywana w nazwanym wolumenie dockera o nazwie `sqlite_data` i montowana w `/db/`. Dzięki temu dane nie zostaną utracone przy restartowaniu lub usuwaniu kontenera.

### Domyślne konta użytkowników (Auto-seeding)
Podczas pierwszego uruchomienia skrypt startowy automatycznie utworzy bazę danych, zdefiniuje role (`Worker`, `Renter`) i wgra dane testowe. Poniżej znajdują się dane logowania dla poszczególnych ról testowych:

| Rola / Typ konta | Nazwa użytkownika | Hasło | Opis |
| :--- | :--- | :--- | :--- |
| **Administrator** | `admin` | `admin` | Pełny dostęp administracyjny do systemu i konfiguracji |
| **Pracownik biblioteki** | `worker` | `worker` | Dostęp do CRUD książek, autorów, czytelników i rejestracji zwrotów |
| **Czytelnik** | `renter` | `renter` | Dostęp do własnego panelu wypożyczeń (Jane Renter) |
