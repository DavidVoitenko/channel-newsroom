# Channel Newsroom

Ein redaktioneller Arbeitsbereich für die Redaktion eines Telegram-Kanals. Sammeln Sie Quellnotizen, schreiben oder generieren Sie einen Entwurf, prüfen Sie ihn anhand der Quelle, geben Sie den endgültigen Text frei und senden Sie dann jeweils einen Beitrag.

**Download**

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip) · [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Entpacken Sie die Datei und öffnen Sie `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Entpacken Sie die Datei und öffnen Sie `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Entpacken Sie die Datei und führen Sie `./channel-newsroom` im entpackten Verzeichnis aus.

[Alle Release-Dateien](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [Im Browser ausprobieren](https://davidvoitenko.github.io/channel-newsroom/) · [English](../README.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [CLI](cli.md)

## Demo ausprobieren

Die App öffnet Ihren Standardbrowser. Wählen Sie Ihre Sprache und anschließend **Demo queue**. Öffnen Sie eine erfundene Geschichte, bearbeiten Sie den Text, speichern Sie ihn und geben Sie ihn frei. Der Demomodus hat eine eigene Warteschlange. Er benötigt weder ein Konto noch einen API-Schlüssel. Modellanfragen und das Senden an Telegram sind deaktiviert. Die Online-Demo setzt Änderungen beim Neuladen zurück.

## Den ersten Beitrag veröffentlichen

1. Wechseln Sie zu **My queue**. Geben Sie einen Titel, optional eine Quell-URL und den Text ein. Wählen Sie **Add draft**. Importieren Sie lokale UTF-8-JSON-, RSS- oder Atom-Dateien mit **Import from file** → **Import drafts**. Die Dateien dürfen höchstens 1 MB groß sein.
2. Prüfen Sie die Quelle, bearbeiten Sie den Text und geben Sie den Entwurf frei. Der Titel dient als redaktionelle Bezeichnung. Telegram erhält den Text als Klartext.
3. Erstellen Sie mit [@BotFather](https://t.me/BotFather) einen Telegram-Bot. Fügen Sie ihn als Administrator mit Veröffentlichungsberechtigung zu einem Testkanal hinzu, den Sie kontrollieren.
4. Öffnen Sie **Connections**. Geben Sie das Bot-Token und den Kanal-Benutzernamen ein, etwa `@ExampleChannel`, oder eine negative numerische Chat-ID. Speichern Sie die Einstellungen.
5. Wählen Sie im freigegebenen Entwurf **Preview for Telegram**. Prüfen Sie Ziel und genauen Text und wählen Sie dann einmal **Send to Telegram**.

## Einen bearbeitbaren Entwurf generieren

Öffnen Sie **Connections** und wählen Sie einen Schreibassistenten. Geben Sie für **OpenAI API** einen [Projektschlüssel](https://platform.openai.com/api-keys) und ein verfügbares Modell ein. Die API-Nutzung wird separat abgerechnet. Für **Codex CLI** [installieren Sie die CLI](https://developers.openai.com/codex/cli/), führen `codex login` in einem Terminal aus und starten die App neu. Geben Sie Quellnotizen ein, wählen Sie im Kopfbereich im Menü **Language** die Entwurfssprache und wählen Sie **Generate draft**. Titel und optionale URL können Sie im Formular eingeben. Zur Generierung werden nur Quellnotizen und Entwurfssprache an den ausgewählten Anbieter gesendet. Prüfen Sie die Aussagen und bearbeiten Sie das Ergebnis. Beim Hinzufügen des Entwurfs zur Warteschlange ist ein Titel erforderlich. Die URL wird nicht an den Anbieter gesendet.

## Datenschutz und Probleme bei der Zustellung

Die App läuft unter `127.0.0.1`. Bewahren Sie Ihren privaten Browserlink und Ihre Sicherungskopien sicher auf. Entwürfe und Belege werden lokal in einer SQLite-Datenbank im Klartext gespeichert. Die Verbindungseinstellungen für Telegram und OpenAI verfallen, wenn Sie die App beenden. Codex verwaltet seine Anmeldung selbst. Wenn Telegram einen Sendeversuch ablehnt, prüfen Sie Bot, Ziel und Berechtigungen, bevor Sie den Entwurf zur Überarbeitung zurückgeben. Bei unklarer oder unterbrochener Zustellung prüfen Sie den Kanal direkt und notieren Sie die Telegram-Nachrichten-ID, falls der Beitrag dort erscheint. Ein gesperrter Versuch kann nicht über die App erneut gesendet werden.
