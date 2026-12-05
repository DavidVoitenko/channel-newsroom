# Channel Newsroom

Przestrzeń redakcyjna dla jednej osoby prowadzącej kanał na Telegramie. Zbieraj notatki o źródłach, pisz lub generuj wersję roboczą, sprawdzaj ją na podstawie źródła, zatwierdzaj ostateczny tekst i wysyłaj po jednym poście.

**Pobieranie**

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip) · [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Rozpakuj archiwum i otwórz `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Rozpakuj archiwum i otwórz `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Rozpakuj archiwum i uruchom `./channel-newsroom` w rozpakowanym katalogu.

[Wszystkie pliki wydania](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [Otwórz w przeglądarce](https://davidvoitenko.github.io/channel-newsroom/) · [English](../README.md) · [CLI](cli.md)

## Wypróbuj demo

Aplikacja otworzy domyślną przeglądarkę. Wybierz język, a następnie **Demo queue**. Otwórz fikcyjną historię, edytuj jej tekst, zapisz go i zatwierdź. Tryb demo ma osobną kolejkę. Konto ani klucz API nie są potrzebne. Zapytania do modeli i wysyłanie do Telegrama są wyłączone. Zmiany w wersji demo online zostaną wyzerowane po ponownym załadowaniu strony.

## Opublikuj pierwszy post

1. Przełącz się na **My queue**. Wpisz tytuł, opcjonalny adres URL źródła i treść. Wybierz **Add draft**. Import lokalnych plików JSON, RSS lub Atom jest dostępny z wiersza poleceń.
2. Sprawdź źródło, popraw treść i zatwierdź wersję roboczą. Tytuł jest etykietą redakcyjną. Telegram otrzymuje samą treść posta.
3. Utwórz bota Telegram za pomocą [@BotFather](https://t.me/BotFather). Dodaj go jako administratora z prawem publikowania w testowym kanale, którym zarządzasz.
4. Otwórz **Connections**. Wpisz token bota oraz nazwę kanału, na przykład `@ExampleChannel`, albo ujemny numeryczny chat ID. Zapisz ustawienia.
5. W zatwierdzonej wersji roboczej wybierz **Preview for Telegram**. Sprawdź miejsce docelowe i dokładny tekst, a następnie raz wybierz **Send to Telegram**.

## Wygeneruj wersję roboczą do edycji

Otwórz **Connections** i wybierz asystenta pisania. W przypadku **OpenAI API** wpisz [klucz projektu](https://platform.openai.com/api-keys) i dostępną wersję modelu. Korzystanie z API jest rozliczane osobno. W przypadku **Codex CLI** [zainstaluj CLI](https://developers.openai.com/codex/cli/), uruchom `codex login` w terminalu i ponownie uruchom aplikację. Wpisz notatki o źródle oraz język wersji roboczej i wybierz **Generate draft**. Podczas generowania wybranemu dostawcy przekazywane są notatki o źródle i język wersji roboczej. Tytuł i URL można wpisać w formularzu, ale nie są przekazywane dostawcy. Sprawdź twierdzenia w źródle i popraw wynik. Tytuł jest wymagany, aby dodać wersję roboczą do kolejki.

## Prywatność i problemy z dostarczeniem

Aplikacja działa pod adresem `127.0.0.1`. Chroń prywatny link do przeglądarki i kopie zapasowe. Wersje robocze i potwierdzenia są przechowywane lokalnie w SQLite w postaci jawnej. Ustawienia połączeń Telegram i OpenAI są resetowane po zamknięciu aplikacji. Codex zarządza logowaniem osobno. Jeśli Telegram odrzuci wysyłkę, sprawdź bota, miejsce docelowe i uprawnienia, zanim zwrócisz wersję roboczą do sprawdzenia. Jeśli dostarczenie zostanie przerwane lub jego status będzie niepewny, sprawdź kanał bezpośrednio i zapisz Telegram message ID, jeśli post jest widoczny. Zablokowanej próby nie można ponowić w aplikacji.
