![Channel Newsroom](images/banner-it.png)

# Channel Newsroom

Uno spazio editoriale per chi gestisce un canale Telegram. Raccogli le note delle fonti, scrivi o genera una bozza, confrontala con la fonte, approva il testo definitivo e invia un post alla volta.

[Provalo nel browser](https://davidvoitenko.github.io/channel-newsroom/?lang=it) · [Tutti i file delle versioni](https://github.com/DavidVoitenko/channel-newsroom/releases/latest)

[English](../README.md) · [Русский](README.ru.md) · [Українська](README.uk.md) · [Español](README.es.md) · [Português](README.pt.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Italiano](README.it.md) · [Polski](README.pl.md) · [Nederlands](README.nl.md) · [Svenska](README.sv.md) · [Türkçe](README.tr.md) · [हिन्दी](README.hi.md) · [Filipino](README.fil.md) · [Bahasa Indonesia](README.id.md)

## Download

- [macOS Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip). Estrai l’archivio e apri `Channel Newsroom.app`.
- [macOS Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip). Estrai l’archivio e apri `Channel Newsroom.app`.
- [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip). Estrai l’archivio e apri `Channel Newsroom.exe`.
- [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz). Estrai l’archivio ed esegui `./channel-newsroom` dalla cartella estratta.

## Prova la demo

L’app apre il browser predefinito. Nell’intestazione, scegli la lingua da **Lingua** e poi **Coda demo**. Apri una notizia fittizia, modifica il testo, salvalo e approvalo. La modalità demo ha una coda separata. Non richiede account né chiavi API. Le richieste ai modelli e l’invio a Telegram sono disattivati. La demo online annulla le modifiche quando ricarichi la pagina.

## Pubblica il tuo primo post

1. Passa a **La mia coda**. Inserisci un titolo, un URL della fonte facoltativo e il testo. Scegli **Aggiungi bozza**. Puoi importare file JSON, RSS o Atom in UTF-8 fino a 1 MB con **Importa da file** → **Importa bozze** o dalla riga di comando.
2. Controlla la fonte, modifica il testo e approva la bozza. Il titolo funge da etichetta editoriale. Telegram riceve il corpo in testo semplice.
3. Crea un bot Telegram con [@BotFather](https://t.me/BotFather). Aggiungilo come amministratore autorizzato a pubblicare in un canale di prova che controlli.
4. Apri **Connessioni**. Inserisci il token del bot e il nome utente del canale, per esempio `@ExampleChannel`, oppure un ID chat numerico negativo. Salva le impostazioni.
5. Nella bozza approvata, scegli **Anteprima per Telegram**. Controlla la destinazione e il testo esatto, poi scegli **Invia a Telegram** una sola volta.

## Genera una bozza modificabile

Apri **Connessioni** e scegli un assistente di scrittura. Per **OpenAI API**, inserisci una [chiave di progetto](https://platform.openai.com/api-keys) e un modello disponibile. L’utilizzo dell’API viene fatturato a parte. Per **Codex CLI**, [installa la CLI](https://developers.openai.com/codex/cli/), esegui `codex login` in un terminale e riavvia l’app. Inserisci le note della fonte, scegli la lingua da **Lingua** nell’intestazione e poi **Genera bozza**. Il titolo e l’URL facoltativo si inseriscono nel modulo, ma non vengono inviati al provider. La generazione invia al provider le note e la lingua. Verifica le affermazioni e modifica il risultato prima di aggiungerlo alla coda. Il titolo è obbligatorio per aggiungere la bozza.

## Privacy e problemi di consegna

L’app funziona su `127.0.0.1`. Proteggi il link privato del browser e i backup. Le bozze e le ricevute sono salvate localmente in SQLite in testo semplice. Le impostazioni di connessione a Telegram e OpenAI scadono quando chiudi l’app. Codex gestisce il proprio accesso. Se Telegram rifiuta un invio, controlla il bot, la destinazione e le autorizzazioni prima di rimandare la bozza in revisione. Se la consegna è incerta o interrotta, controlla direttamente il canale e annota l’ID del messaggio Telegram se trovi il post. L’app non consente di ripetere un tentativo bloccato.
