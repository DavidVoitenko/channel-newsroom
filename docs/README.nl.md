![Channel Newsroom](images/banner-nl.png)

# Channel Newsroom

Een redactionele werkplek voor de beheerder van één Telegram-kanaal. Verzamel bronnotities, schrijf of genereer een concept, controleer het aan de hand van de bron, keur de definitieve tekst goed en verstuur daarna één bericht tegelijk.

[Probeer in de browser](https://davidvoitenko.github.io/channel-newsroom/?lang=nl) · [Alle releasebestanden](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [CLI](cli.md)

[English](../README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Português](README.pt.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [Filipino](README.fil.md) · [Bahasa Indonesia](README.id.md)

**Download**

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip) · [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Pak het bestand uit en open `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Pak het bestand uit en open `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Pak het bestand uit en voer `./channel-newsroom` uit vanuit de uitgepakte map.

## Probeer de demo

De app opent je standaardbrowser. Kies je taal en **Demowachtrij**. Open een fictief verhaal, bewerk de tekst, sla die op en keur hem goed. De demo heeft een aparte wachtrij en vereist geen account of API-sleutel. Modelverzoeken en Telegram-verzending zijn uitgeschakeld. Bij opnieuw laden worden wijzigingen in de online demo teruggezet.

## Verstuur je eerste bericht

1. Ga naar **Mijn wachtrij**. Voer een titel, eventueel een bron-URL en de tekst in. Kies **Concept toevoegen**. Importeer lokale UTF-8 JSON-, RSS- of Atom-bestanden via **Importeren uit bestand** → **Concepten importeren** (maximaal 1 MB).
2. Controleer de bron, bewerk de tekst en keur het concept goed. De titel is een label. Telegram ontvangt platte tekst.
3. Maak met [@BotFather](https://t.me/BotFather) een Telegram-bot. Voeg die als beheerder met publicatierechten toe aan een testkanaal dat je zelf beheert.
4. Open **Verbindingen**. Vul het bot-token en de kanaalgebruikersnaam in, bijvoorbeeld `@ExampleChannel`, of een negatief numeriek chat-ID. Sla de instellingen op.
5. Kies in het goedgekeurde concept **Voorbeeld voor Telegram**. Controleer de bestemming en de exacte tekst en kies daarna één keer **Naar Telegram sturen**.

## Genereer een bewerkbaar concept

Open **Verbindingen** en kies een schrijfassistent. Voer voor **OpenAI API** een [projectsleutel](https://platform.openai.com/api-keys) en een beschikbaar model in. API-gebruik wordt apart gefactureerd. Voor **Codex CLI** [installeer je de CLI](https://developers.openai.com/codex/cli/), voer je `codex login` uit in een terminal en start je de app opnieuw. Vul de bronnotities in, kies de taal van het concept via het menu **Taal** in de kopbalk en kies **Concept genereren**. Je kunt in het formulier ook een titel en optionele URL invullen. Alleen de bronnotities en de taal van het concept worden tijdens het genereren naar de gekozen provider gestuurd. Controleer de beweringen en bewerk het resultaat. Een titel is vereist wanneer je het concept aan de wachtrij toevoegt. De URL wordt niet naar de provider gestuurd.

## Privacy en problemen met bezorgen

De app draait op `127.0.0.1`. Bescherm je privébrowserlink en back-ups. Concepten en ontvangstbewijzen staan lokaal als platte tekst in SQLite. De verbindingsinstellingen voor Telegram en OpenAI verlopen zodra je de app afsluit. Codex beheert zijn eigen aanmelding. Als Telegram een verzending weigert, controleer dan de bot, bestemming en rechten voordat je het concept terugzet ter beoordeling. Is de bezorging onzeker of onderbroken, controleer dan het kanaal rechtstreeks en noteer de Telegram-bericht-ID als je het bericht vindt. Een vergrendelde poging kan niet opnieuw worden verzonden vanuit de app.
