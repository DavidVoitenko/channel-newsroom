![Channel Newsroom](images/banner-pl.png)

# Channel Newsroom

Przestrzeń redakcyjna dla jednej osoby prowadzącej kanał na Telegramie. Zbieraj notatki o źródłach, pisz lub generuj wersję roboczą, sprawdzaj ją na podstawie źródła, zatwierdzaj ostateczny tekst i wysyłaj po jednym poście.

[Otwórz w przeglądarce](https://davidvoitenko.github.io/channel-newsroom/?lang=pl) · [Wszystkie pliki wydania](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [CLI](cli.md)

[English](../README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Português](README.pt.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [Filipino](README.fil.md) · [Bahasa Indonesia](README.id.md)

**Pobieranie**

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip) · [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Rozpakuj archiwum i otwórz `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Rozpakuj archiwum i otwórz `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Rozpakuj archiwum i uruchom `./channel-newsroom` w rozpakowanym katalogu.

## Wypróbuj demo

Aplikacja otworzy domyślną przeglądarkę. Wybierz język, a następnie **Kolejka demo**. Otwórz fikcyjną historię, edytuj jej tekst, zapisz go i zatwierdź. Tryb demo ma osobną kolejkę. Konto ani klucz API nie są potrzebne. Zapytania do modeli i wysyłanie do Telegrama są wyłączone. Zmiany w wersji demo online zostaną wyzerowane po ponownym załadowaniu strony.

## Opublikuj pierwszy post

1. Przełącz się na **Moja kolejka**. Wpisz tytuł, opcjonalny adres URL źródła i treść. Wybierz **Dodaj wersję roboczą**. Aby zaimportować lokalny plik UTF-8 JSON, RSS lub Atom o rozmiarze do 1 MB, wybierz **Importuj z pliku** → **Importuj wersje robocze**.
2. Sprawdź źródło, popraw treść i zatwierdź wersję roboczą. Tytuł jest etykietą redakcyjną. Telegram otrzymuje samą treść posta.
3. Utwórz bota Telegram za pomocą [@BotFather](https://t.me/BotFather). Dodaj go jako administratora z prawem publikowania w testowym kanale, którym zarządzasz.
4. Otwórz **Połączenia**. Wpisz token bota oraz nazwę kanału, na przykład `@ExampleChannel`, albo ujemny numeryczny chat ID. Zapisz ustawienia.
5. W zatwierdzonej wersji roboczej wybierz **Podgląd w Telegramie**. Sprawdź miejsce docelowe i dokładny tekst, a następnie raz wybierz **Wyślij do Telegrama**.

## Wygeneruj wersję roboczą do edycji

Otwórz **Połączenia** i wybierz asystenta pisania. W przypadku **OpenAI API** wpisz [klucz projektu](https://platform.openai.com/api-keys) i dostępną wersję modelu. Korzystanie z API jest rozliczane osobno. W przypadku **Codex CLI** [zainstaluj CLI](https://developers.openai.com/codex/cli/), uruchom `codex login` w terminalu i ponownie uruchom aplikację. Wybierz język wersji roboczej z menu **Język** w nagłówku, wpisz notatki o źródle i wybierz **Utwórz wersję roboczą**. Podczas generowania wybranemu dostawcy przekazywane są notatki o źródle i język wersji roboczej. Tytuł i URL można wpisać w formularzu, ale nie są przekazywane dostawcy. Sprawdź twierdzenia w źródle i popraw wynik. Tytuł jest wymagany, aby dodać wersję roboczą do kolejki.

## Prywatność i problemy z dostarczeniem

Aplikacja działa pod adresem `127.0.0.1`. Chroń prywatny link do przeglądarki i kopie zapasowe. Wersje robocze i potwierdzenia są przechowywane lokalnie w SQLite w postaci jawnej. Ustawienia połączeń Telegram i OpenAI są resetowane po zamknięciu aplikacji. Codex zarządza logowaniem osobno. Jeśli Telegram odrzuci wysyłkę, sprawdź bota, miejsce docelowe i uprawnienia, zanim zwrócisz wersję roboczą do sprawdzenia. Jeśli dostarczenie zostanie przerwane lub jego status będzie niepewny, sprawdź kanał bezpośrednio i zapisz Telegram message ID, jeśli post jest widoczny. Zablokowanej próby nie można ponowić w aplikacji.
