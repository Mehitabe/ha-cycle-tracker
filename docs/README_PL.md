# Cycle Tracker – instrukcja po polsku

Cycle Tracker jest lokalnym kalendarzem cyklu w Home Assistant. Projekt opiekuje się nim [Mehitabe](https://github.com/Mehitabe). **Nowość w 1.2.1: automatyczne dodawanie i aktualizacja zasobu karty pulpitu.** Opcjonalny czujnik odliczania do miesiączki nadal jest domyślnie wyłączony. Nadal możesz prywatnie udostępnić prognozę wybranemu partnerowi lub innej zaufanej osobie. Dziennik i historia pozostają prywatne. Minimalna obsługiwana wersja to Home Assistant 2025.7.0 (test środowiska uruchomieniowego na oficjalnym obrazie HA).

## Zrzuty ekranu

Podgląd rzeczywistej karty pulpitu na fikcyjnych danych, w ciemnym motywie Home Assistant. Kliknij zdjęcie, aby je powiększyć.

**Kompaktowa karta dla partnera** — odliczanie i przewidywana data, własny tytuł oraz ikona ustawień.

[![Udostępniona prognoza (fikcyjne dane)](screenshots/shared-pl.webp)](screenshots/shared-pl.webp)

| Kalendarz | Historia cykli | Dziennik dnia (kg) | Ustawienia |
| :---: | :---: | :---: | :---: |
| [![Kalendarz cyklu](screenshots/calendar-pl.webp)](screenshots/calendar-pl.webp) | [![Historia i wykres długości cykli](screenshots/history-pl.webp)](screenshots/history-pl.webp) | [![Dziennik objawów](screenshots/journal-pl.webp)](screenshots/journal-pl.webp) | [![Ustawienia jednostki wagi](screenshots/settings-pl.webp)](screenshots/settings-pl.webp) |

## Instalacja ręczna

1. Pobierz kod z najnowszego wydania i rozpakuj archiwum. Skopiuj cały folder `custom_components/cycle_tracker` do folderu konfiguracji HA, zwykle `/config/custom_components/cycle_tracker`.
2. Uruchom ponownie Home Assistant.
3. Wejdź w Ustawienia → Urządzenia i usługi → Dodaj integrację → wybierz **Cycle Tracker**.
4. Odśwież stronę pulpitu. Cycle Tracker automatycznie dodaje zasób karty w trybie zarządzanym przez interfejs HA i aktualizuje jego adres po aktualizacji i restarcie HA.
5. Edytuj pulpit → Dodaj kartę → wyszukaj **Cycle Tracker**. Możesz również wybrać kartę ręczną i wkleić:

```yaml
type: custom:cycle-tracker-card
```

Możesz opcjonalnie nadać karcie tytuł przez `title: Mój cykl`. Po aktualizacji odśwież otwartą stronę pulpitu lub widok aplikacji. Zapis ze starej, niekompatybilnej karty zostanie zablokowany bez zmiany danych.

Jeśli samodzielnie zarządzasz zasobami przez YAML, dodaj poniższy wpis do swojej listy zasobów i zmieniaj numer wersji po aktualizacji:

```yaml
lovelace:
  resources:
    - url: /cycle_tracker/card.js?v=1.2.1
      type: module
```

Integracja nie modyfikuje plików YAML. Gdy automatyczna rejestracja zasobu w trybie UI nie powiedzie się, możesz dodać lub poprawić powyższy adres ręcznie: Ustawienia → Pulpity → menu ⋮ → Zasoby → typ moduł JavaScript (w razie potrzeby włącz tryb zaawansowany).

## Instalacja z HACS / Marketplace

[Otwórz w swoim Home Assistant](https://my.home-assistant.io/redirect/hacs_repository/?owner=Mehitabe&repository=ha-cycle-tracker&category=integration) lub wyszukaj **Cycle Tracker** w domyślnym katalogu HACS. Zainstaluj najnowsze wydanie, uruchom HA ponownie i wykonaj kroki 3–5. Jeśli katalog nie został jeszcze odświeżony, możesz dodać repozytorium ręcznie w kategorii **Integration**.

## Obsługa

- **Zapisz miesiączkę** — data pierwszego i ostatniego dnia krwawienia lub oznaczenie, że jeszcze trwa. Później zakończ albo ręcznie zmień datę końcową.
- **Kalendarz** pokazuje zarejestrowane dni pełnym kolorem, prognozowane linią przerywaną, dziennik kropką. Kliknij dzień i otwórz dziennik. Po upływie przewidywanego terminu bez nowej zapisanej miesiączki nagłówek pokazuje szacowane opóźnienie w dniach zamiast odliczania.
- **Dziennik** — krwawienie, nastrój, ból w skali 0–10, objawy, temperatura (°C lub °F), opcjonalna waga (kg lub lb) i notatka.
- **Historia** — edycja i usuwanie okresów, wykres ostatnich długości cyklu, ostatnie wpisy dziennika.
- **Ustawienia** — początkowa długość cyklu i miesiączki; opcjonalne dni płodne, pole wagi oraz automatyzacje, eksport/import JSON i wyczyszczenie profilu.
- Aby zapisywać wagę, włącz **Pokaż pole wagi w dzienniku** i zapisz ustawienia. Pole jest domyślnie wyłączone. W **Jednostce wagi** wybierz kilogramy (kg) lub amerykańskie funty (lb). Zapisane pomiary przeliczają się automatycznie na ekranie, a eksport JSON zawsze zawiera wartość weight_kg w kilogramach. Wyłączenie ukrywa pomiary, ale ich nie usuwa; pozostają w prywatnym eksporcie JSON. Waga nie wpływa na prognozy ani zdarzenia automatyzacji.
- W **Jednostce temperatury** wybierz stopnie Celsjusza (°C) lub Fahrenheita (°F), niezależnie od jednostki wagi. Wcześniejsze pomiary zostaną przeliczone w dzienniku; eksport JSON zapisuje temperaturę w °C. Temperatura pozostaje opcjonalna.
- Prognozy obliczane są z mediany do sześciu ostatnich odstępów pomiędzy zapisanymi początkami i długości zamkniętych miesiączek. Bez historii używają ustawień początkowych.
- Szacowane dni płodne i owulacja są domyślnie wyłączone. Wyświetlanie jest ograniczone, gdy zapisano mniej niż dwa odstępy, cykle różnią się o co najmniej 7 dni, prognozowany termin już minął lub mediana jest poza przedziałem 21–35 dni. To wyłącznie szacunki kalendarzowe, nie potwierdzenie owulacji ani metoda antykoncepcji. Temperatura jest zapisywana, ale nie jest używana do prognozowania. Brak miesiączki i inne niepokojące objawy wymagają niezależnej oceny, a nie interpretacji karty.

## Prywatność

Osobny profil dla każdego konta HA. Inne konta nie mogą pobrać pełnego profilu przez API integracji. Wybranemu kontu można udostępnić wyłącznie prognozę. Nie jest to szyfrowany sejf: administrator maszyny, kopie zapasowe i wspólne konto HA mogą ujawnić informacje. Nie włączaj udostępniania automatyzacjom, jeśli nie potrzebujesz tej funkcji.

### Udostępnianie prognozy partnerowi

1. Na koncie partnera otwórz **Mój cykl → Ustawienia** i skopiuj identyfikator jego konta HA (to nie jest hasło).
2. Na swoim koncie wejdź w **Ustawienia → Udostępnij prognozę innemu użytkownikowi HA**. Wklej identyfikator partnera i potwierdź udostępnianie. Najpierw zapisz przynajmniej jedną miesiączkę.
3. Partner zobaczy sekcję **Udostępnione prognozy** w kalendarzu. Można także dodać uproszczoną kartę wyłącznie do odczytu:

```yaml
type: custom:cycle-tracker-card
view: shared
title: Cykl partnerki
```

Pole `title` jest opcjonalne i zmienia nagłówek karty. Identyfikator konta znajdziesz pod ikoną ustawień na uproszczonej karcie. Nazwy nadawców widać, gdy udostępniono więcej niż jedną prognozę.

Wybrane konto zobaczy przewidywaną datę i odliczanie (lub szacowane opóźnienie), a w razie potrzeby nazwę użytkownika HA, która identyfikuje prognozę. Nie zobaczy dziennika, kalendarza, historii, wagi, objawów ani ustawień. W każdej chwili kliknij **Cofnij dostęp** w ustawieniach; dostęp na serwerze zostanie cofnięty od razu, a karta odbiorcy po kolejnym odświeżeniu (około minuty przy aktywnym połączeniu i poza edycją). Odbiorca może zachować wcześniej zobaczone informacje. Import, wyczyszczenie profilu i usunięcie wszystkich miesiączek cofają udostępnianie; uprawnienia nie są eksportowane. Zapis z niekompatybilnej, zapisanej w pamięci wersji karty jest blokowany, bez zmiany dotychczasowych uprawnień. Odśwież stronę pulpitu po aktualizacji.

### Opcjonalna encja odliczania (1.2.0)

W karcie **Mój cykl → Ustawienia** zaznacz **Utwórz encję odliczania do miesiączki w HA**, potwierdź ostrzeżenie i zapisz. Przejdź do **Ustawienia → Urządzenia i usługi → Encje** i wyszukaj nazwę widoczną w karcie, np. `Cycle Tracker days until period abc12345`. Po odświeżeniu karty zobaczysz również identyfikator encji. Możesz zmienić jej nazwę w HA.

Sensor przekazuje liczbę dni do przewidywanej miesiączki (0 w przewidywanym dniu, wartość ujemna przy szacowanym opóźnieniu). Przy braku prognozy lub trwającej zapisanej miesiączce po terminie prognozy wartość jest nieznana. Aktualizuje się po zapisie profilu i co minutę, także przy zmianie daty. W automatyzacji można użyć wyzwalacza stanu encji z wartością docelową `2`, aby przypomnieć o prognozowanej miesiączce dwa dni wcześniej.

**Prywatność:** encja jest domyślnie wyłączona również dla dotychczasowych profili. Inni użytkownicy HA, automatyzacje, historia, logi i kopie zapasowe mogą mieć dostęp do tych danych. Publikowana jest tylko liczba dni, bez dziennika i nazwy konta. Każdy profil otrzymuje własny identyfikator. Wyłączenie usuwa bieżącą wartość (encja może pozostać niedostępna), ale nie usuwa zapisanej wcześniej historii ani kopii. Import i wyczyszczenie profilu wyłączają sensor. Zapis z niekompatybilnej karty nie zmienia ustawień. Udostępnianie partnerowi i zdarzenia są niezależne.

### Automatyzacje

Opcjonalne zdarzenie `cycle_tracker_update` raz dziennie o 00:01, z anonimowym identyfikatorem profilu i liczbą dni do prognozowanej miesiączki. Jeśli HA jest wyłączony, zdarzenie tego dnia nie zostanie odtworzone. Przykład automatyzacji jest w głównym README.

Eksport JSON zawiera prywatne informacje. Nigdy nie wrzucaj go do GitHub. Import zastępuje dane tylko bieżącego konta i wyłącza encję odliczania oraz udostępnianie automatyzacjom i innym kontom. Usunięcie integracji nie usuwa automatycznie profili; użyj wyczyszczenia profilu przed deinstalacją. Kopie zapasowe mogą zachować wcześniejsze dane.

## Wsparcie i rozwój

[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=000000)](https://buymeacoffee.com/mehitabe)

Jeśli podoba Ci się Cycle Tracker, możesz wesprzeć jego dalszy rozwój, stawiając mi wirtualną kawę. Dziękuję! ♡

Pomysły na rozwój możesz zgłaszać w [Dyskusjach GitHub](https://github.com/Mehitabe/ha-cycle-tracker/discussions). Zgłaszaj problemy używając fikcyjnych dat i zanonimizowanych logów. Najpierw przetestuj na oddzielnym koncie HA i z przykładowymi danymi. Nie używaj jako jedynego miejsca przechowywania ważnych danych zdrowotnych.
