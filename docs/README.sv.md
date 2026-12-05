![Channel Newsroom](images/banner-sv.png)

# Channel Newsroom

En redaktionell arbetsyta för redaktören för en Telegram-kanal. Samla källanteckningar, skriv eller generera ett utkast, kontrollera det mot källan, godkänn den slutliga texten och skicka sedan ett inlägg i taget.

[Prova i webbläsaren](https://davidvoitenko.github.io/channel-newsroom/?lang=sv) · [Alla releasefiler](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [CLI](cli.md)

[English](../README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Português](README.pt.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [Filipino](README.fil.md) · [Bahasa Indonesia](README.id.md)

**Nedladdning**

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip) · [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Packa upp filen och öppna `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Packa upp filen och öppna `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Packa upp filen och kör `./channel-newsroom` från den uppackade katalogen.

## Prova demon

Appen öppnar din standardwebbläsare. Välj språk och sedan **Demokö**. Öppna en fiktiv berättelse, redigera texten, spara den och godkänn den. Demoläget har en separat kö. Det kräver inget konto eller någon API-nyckel. Modellförfrågningar och sändning till Telegram är avstängda. Onlinedemon återställer ändringarna när sidan laddas om.

## Publicera ditt första inlägg

1. Byt till **Min kö**. Ange en titel, en valfri käll-URL och brödtexten. Välj **Lägg till utkast**. Importera lokala UTF-8-filer i JSON-, RSS- eller Atom-format via **Importera från fil** → **Importera utkast**. Filerna får vara högst 1 MB.
2. Kontrollera källan, redigera brödtexten och godkänn utkastet. Titeln är en redaktionell etikett. Telegram får brödtexten som oformaterad text.
3. Skapa en Telegram-bot med [@BotFather](https://t.me/BotFather). Lägg till den som administratör med rätt att publicera i en testkanal som du kontrollerar.
4. Öppna **Anslutningar**. Ange bottoken och kanalens användarnamn, till exempel `@ExampleChannel`, eller ett negativt numeriskt chatt-ID. Spara inställningarna.
5. Välj **Förhandsvisning för Telegram** i det godkända utkastet. Kontrollera målet och den exakta texten och välj sedan **Skicka till Telegram** en gång.

## Generera ett redigerbart utkast

Öppna **Anslutningar** och välj en skrivassistent. För **OpenAI API** anger du en [projektnyckel](https://platform.openai.com/api-keys) och en tillgänglig modell. API-användningen faktureras separat. För **Codex CLI** [installerar du CLI](https://developers.openai.com/codex/cli/), kör `codex login` i en terminal och startar om appen. Ange källanteckningar, välj utkastets språk i menyn **Språk** i sidhuvudet och välj **Skapa utkast**. Du kan också ange en titel och valfri URL i formuläret. Endast källanteckningarna och utkastets språk skickas till den valda leverantören när utkastet genereras. Kontrollera påståendena och redigera resultatet. En titel krävs när du lägger till utkastet i kön. Webbadressen skickas inte till leverantören.

## Integritet och leveransproblem

Appen körs på `127.0.0.1`. Förvara din privata webbläsarlänk och dina säkerhetskopior säkert. Utkast och kvitton lagras lokalt i SQLite i klartext. Anslutningsinställningarna för Telegram och OpenAI upphör när du avslutar appen. Codex hanterar sin egen inloggning. Om Telegram avvisar en sändning kontrollerar du boten, målet och behörigheterna innan du skickar tillbaka utkastet för granskning. Om leveransen är osäker eller avbruten kontrollerar du kanalen direkt och antecknar Telegram-meddelandets ID om du hittar inlägget. Ett låst försök kan inte skickas igen från appen.
