# Channel Newsroom

Een redactionele werkplek voor de beheerder van één Telegram-kanaal. Verzamel bronnotities, schrijf of genereer een concept, controleer het aan de hand van de bron, keur de definitieve tekst goed en verstuur daarna één bericht tegelijk.

**Download**

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip) · [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Pak het bestand uit en open `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Pak het bestand uit en open `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Pak het bestand uit en voer `./channel-newsroom` uit vanuit de uitgepakte map.

[Alle releasebestanden](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [Probeer in de browser](https://davidvoitenko.github.io/channel-newsroom/) · [English](../README.md) · [Deutsch](README.de.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [CLI](cli.md)

## Probeer de demo

De app opent je standaardbrowser. Kies je taal en daarna **Demo queue**. Open een fictief verhaal, bewerk de tekst, sla die op en keur hem goed. De demomodus heeft een aparte wachtrij. Een account of API-sleutel is niet nodig. Modelverzoeken en verzending via Telegram zijn uitgeschakeld. De online demo maakt wijzigingen ongedaan wanneer je de pagina opnieuw laadt.

## Verstuur je eerste bericht

1. Ga naar **My queue**. Voer een titel, eventueel een bron-URL en de tekst in. Kies **Add draft**. Importeer lokale UTF-8 JSON-, RSS- of Atom-bestanden via **Import from file** → **Import drafts**. De bestanden mogen maximaal 1 MB groot zijn.
2. Controleer de bron, bewerk de tekst en keur het concept goed. De titel is een redactioneel label. Telegram ontvangt de tekst als platte tekst.
3. Maak met [@BotFather](https://t.me/BotFather) een Telegram-bot. Voeg die als beheerder met publicatierechten toe aan een testkanaal dat je zelf beheert.
4. Open **Connections**. Vul het bot-token en de kanaalgebruikersnaam in, bijvoorbeeld `@ExampleChannel`, of een negatief numeriek chat-ID. Sla de instellingen op.
5. Kies in het goedgekeurde concept **Preview for Telegram**. Controleer de bestemming en de exacte tekst en kies daarna één keer **Send to Telegram**.

## Genereer een bewerkbaar concept

Open **Connections** en kies een schrijfassistent. Voer voor **OpenAI API** een [projectsleutel](https://platform.openai.com/api-keys) en een beschikbaar model in. API-gebruik wordt apart gefactureerd. Voor **Codex CLI** [installeer je de CLI](https://developers.openai.com/codex/cli/), voer je `codex login` uit in een terminal en start je de app opnieuw. Vul de bronnotities in, kies de taal van het concept via het menu **Language** in de kopbalk en kies **Generate draft**. Je kunt in het formulier ook een titel en optionele URL invullen. Alleen de bronnotities en de taal van het concept worden tijdens het genereren naar de gekozen provider gestuurd. Controleer de beweringen en bewerk het resultaat. Een titel is vereist wanneer je het concept aan de wachtrij toevoegt. De URL wordt niet naar de provider gestuurd.

## Privacy en problemen met bezorgen

De app draait op `127.0.0.1`. Bewaar je privébrowserlink en back-ups veilig. Concepten en ontvangstbewijzen worden lokaal als platte tekst in SQLite opgeslagen. De verbindingsinstellingen voor Telegram en OpenAI verlopen zodra je de app afsluit. Codex beheert zijn eigen aanmelding. Als Telegram een verzending weigert, controleer dan de bot, bestemming en rechten voordat je het concept terugzet ter beoordeling. Is de bezorging onzeker of onderbroken, controleer dan het kanaal rechtstreeks en noteer de Telegram-bericht-ID als je het bericht vindt. Een vergrendelde poging kan niet opnieuw worden verzonden vanuit de app.
