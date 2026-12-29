# Publikacja Cycle Tracker – Mehitabe

Publiczne repozytorium: **Mehitabe/ha-cycle-tracker**.

## 1. Przetestuj przed publikacją

- Instalacja ręczna według [README_PL.md](README_PL.md), na HA 2025.7 lub nowszym. Minimalna wersja 2025.7.0 została sprawdzona w osobnym teście na oficjalnym obrazie HA; przy zmianach powtarzaj test.
- Dwa osobne konta HA, w tym jedno nieadministracyjne: wpis użytkowniczki A nie może być dostępny dla użytkowniczki B przez kartę/API.
- Zapis i odczyt danych po restarcie i ponownym wczytaniu integracji.
- Kalendarz PL i EN, telefon / desktop, ciemny motyw.
- Dodanie, edycja i usunięcie zakresu miesiączki, zakończenie trwającej; blokada przyszłych i nakładających się dat.
- Dziennik, eksport/import, wyczyszczenie profilu. Sprawdź równoczesną edycję z dwóch kart (konflikt).
- Z opcją automatyzacji wyłączoną brak zdarzeń; włącz ją i sprawdź event o 00:01 w Narzędziach deweloperskich → Zdarzenia.
- Opcjonalny czujnik: domyślnie brak sensora; po świadomej aktywacji pojawia się encja liczbowa. Wyłączenie usuwa bieżącą wartość, ponowne włączenie przywraca tę samą encję; po restarcie sensor nadal działa. Udostępnianie partnerowi i zdarzenia są niezależne.
- Sprawdź automatyczne dodawanie zasobu karty, migrację starego adresu bez duplikatów, zachowanie zasobów innych kart i trybu YAML. Niekompatybilna karta powinna odrzucić zapis bez zmiany danych, czujnika i udostępniania. Po odświeżeniu pulpitu normalny zapis powinien działać.
- Sprawdź, czy po restarcie lub awarii zapisu dane nadal są poprawne.
- Używaj wyłącznie sztucznych danych.

## 2. Repozytorium GitHub

Zaloguj się do GitHub jako Mehitabe i wejdź na https://github.com/new.

- Owner: Mehitabe
- Repository name: ha-cycle-tracker
- Description: Private, local menstrual cycle calendar and journal for Home Assistant.
- Public (dla HACS/Marketplace)
- Nie inicjuj dodatkowym README, licencją ani .gitignore – są już w paczce.
- Włącz Issues. Dodaj tematy: home-assistant, hacs, menstrual-cycle, cycle-tracker, lovelace, privacy.
- W Settings → Security włącz prywatne zgłaszanie podatności, jeżeli dostępne.

Rozpakuj ZIP. Wszystkie pliki projektu, w tym ukryty katalog .github, muszą znaleźć się w katalogu głównym repozytorium, a nie dodatkowym folderze cycle-tracker.

Metadane `manifest.json` są już uzupełnione dla Mehitabe/ha-cycle-tracker. Jeśli wybierzesz inną nazwę, uruchom w katalogu projektu `python prepare_repository.py Mehitabe --repo nowa-nazwa` oraz popraw adresy w dokumentacji.

Przykład poleceń Git (po utworzeniu pustego repo i zalogowaniu przez GitHub Desktop lub CLI):

```bash
git init -b main
git add .
git commit -m "Initial Cycle Tracker preview"
git remote add origin https://github.com/Mehitabe/ha-cycle-tracker.git
git push -u origin main
```

Alternatywnie GitHub Desktop: File → Add local repository, wybierz folder projektu, utwórz repo lokalne, commit i Publish repository. Nie umieszczaj w repo katalogu .storage, eksportów danych ani logów HA.

## 3. Kontrole i wydanie

W zakładce Actions uruchomią się testy, walidacja HACS i hassfest. Pierwsze uruchomienie HACS może wykazać dodatkowe wymagania (np. metadane repo lub brand). Nie ignoruj błędów; popraw je przed wnioskiem do katalogu.

Po udanej weryfikacji utwórz pełne GitHub Release z tagiem zgodnym z wersją manifestu, np. `v1.0.0`, tytuł "Cycle Tracker 1.0.0". Jeżeli to wersja testowa, oznacz jako prerelease. Przed zgłoszeniem do katalogu opublikuj stabilne wydanie.

## 4. Dystrybucja

Użytkowniczki mogą już dodać URL publicznego repo jako niestandardowe repozytorium (Integration) w HACS / Marketplace. Link do instalacji znajduje się w README; obsługuje starszy HACS i nowszy Marketplace.

Jeżeli wersja działa poprawnie i kontrole przechodzą:
1. Zrób fork https://github.com/hacs/default.
2. Załóż nową gałąź od master.
3. Dodaj `Mehitabe/ha-cycle-tracker` alfabetycznie do pliku `integration`.
4. Wyślij pull request jako właścicielka repozytorium; użyj aktualnego szablonu PR i odpowiedz na pytania.
5. Poczekaj na akceptację. Użytkowniczki mogą nadal używać linku do repozytorium, zanim będzie dostępne w wyszukiwarce.

Materiały oficjalne:
- https://www.hacs.dev/docs/publish/start/
- https://www.hacs.dev/docs/publish/integration/
- https://contributors.home-assistant.io/marketplace/guides/integrations/
- https://contributors.home-assistant.io/marketplace/guides/catalog/

## 5. Kolejne wydania

Zmień wersję manifestu, zaktualizuj CHANGELOG.md, sprawdź migrację istniejących danych, przetestuj aktualizację i utwórz nowe wydanie. Nigdy nie używaj prawdziwych danych zdrowotnych w zgłoszeniach, screenach i przykładach.
