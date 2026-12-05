![Channel Newsroom](images/banner-de.png)

# Channel Newsroom

Ein redaktioneller Arbeitsbereich für die Redaktion eines Telegram-Kanals. Sammeln Sie Quellnotizen, schreiben oder generieren Sie einen Entwurf, prüfen Sie ihn anhand der Quelle, geben Sie den endgültigen Text frei und senden Sie dann jeweils einen Beitrag.

[Im Browser ausprobieren](https://davidvoitenko.github.io/channel-newsroom/?lang=de) · [Alle Release-Dateien](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [CLI](cli.md)

[English](../README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Português](README.pt.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [Filipino](README.fil.md) · [Bahasa Indonesia](README.id.md)

**Download**

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip) · [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Entpacken Sie die Datei und öffnen Sie `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Entpacken Sie die Datei und öffnen Sie `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Entpacken Sie die Datei und führen Sie `./channel-newsroom` im entpackten Verzeichnis aus.

## Demo ausprobieren

Die App öffnet Ihren Standardbrowser. Wählen Sie Ihre Sprache und **Demo-Warteschlange**. Öffnen Sie eine erfundene Geschichte, bearbeiten Sie den Text, speichern Sie ihn und geben Sie ihn frei. Die Demo hat eine separate Warteschlange und benötigt weder Konto noch API-Schlüssel. Modellanfragen und Telegram-Versand sind deaktiviert. Beim Neuladen setzt die Online-Demo Änderungen zurück.

## Den ersten Beitrag veröffentlichen

1. Wechseln Sie zu **Meine Warteschlange**. Geben Sie einen Titel, optional eine Quell-URL und den Text ein. Wählen Sie **Entwurf hinzufügen**. Importieren Sie lokale UTF-8-JSON-, RSS- oder Atom-Dateien mit **Aus Datei importieren** → **Entwürfe importieren**. Die Dateien dürfen höchstens 1 MB groß sein.
2. Prüfen Sie die Quelle, bearbeiten Sie den Text und geben Sie den Entwurf frei. Der Titel ist ein Redaktionslabel. Telegram erhält Klartext.
3. Erstellen Sie mit [@BotFather](https://t.me/BotFather) einen Telegram-Bot. Fügen Sie ihn als Administrator mit Veröffentlichungsberechtigung zu einem Testkanal hinzu, den Sie kontrollieren.
4. Öffnen Sie **Verbindungen**. Geben Sie das Bot-Token und den Kanal-Benutzernamen ein, etwa `@ExampleChannel`, oder eine negative numerische Chat-ID. Speichern Sie die Einstellungen.
5. Wählen Sie im freigegebenen Entwurf **Vorschau für Telegram**. Prüfen Sie Ziel und genauen Text und wählen Sie dann einmal **An Telegram senden**.

## Einen bearbeitbaren Entwurf generieren

Öffnen Sie **Verbindungen** und wählen Sie einen Schreibassistenten. Geben Sie für **OpenAI API** einen [Projektschlüssel](https://platform.openai.com/api-keys) und ein verfügbares Modell ein. Die API-Nutzung wird separat abgerechnet. Für **Codex CLI** [installieren Sie die CLI](https://developers.openai.com/codex/cli/), führen `codex login` in einem Terminal aus und starten die App neu. Geben Sie Quellnotizen ein, wählen Sie im Kopfbereich im Menü **Sprache** die Entwurfssprache und wählen Sie **Entwurf erstellen**. Titel und optionale URL können Sie im Formular eingeben. Zur Generierung werden nur Quellnotizen und Entwurfssprache an den ausgewählten Anbieter gesendet. Prüfen Sie die Aussagen und bearbeiten Sie das Ergebnis. Beim Hinzufügen des Entwurfs zur Warteschlange ist ein Titel erforderlich. Die URL wird nicht an den Anbieter gesendet.

## Datenschutz und Probleme bei der Zustellung

Die App läuft unter `127.0.0.1`. Schützen Sie Ihren privaten Browserlink und Ihre Backups. Entwürfe und Belege liegen lokal als Klartext in SQLite. Telegram- und OpenAI-Verbindungseinstellungen verfallen nach dem Beenden der App. Codex verwaltet seine Anmeldung selbst. Wenn Telegram einen Sendeversuch ablehnt, prüfen Sie Bot, Ziel und Berechtigungen, bevor Sie den Entwurf zur Überarbeitung zurückgeben. Bei unklarer oder unterbrochener Zustellung prüfen Sie den Kanal direkt und notieren Sie die Telegram-Nachrichten-ID, falls der Beitrag erscheint. Ein gesperrter Versuch kann nicht über die App erneut gesendet werden.
