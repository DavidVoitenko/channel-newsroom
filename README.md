![Channel Newsroom](docs/images/banner.png)

# Channel Newsroom

An editorial workspace for one Telegram channel editor. Collect source notes, write or generate a draft, check it against the source, approve the final text, and send one post at a time.

[Try it in your browser](https://davidvoitenko.github.io/channel-newsroom/) · [All release files](https://github.com/DavidVoitenko/channel-newsroom/releases/latest) · [Python and command line](docs/cli.md)

**Read in your language**

[English](README.md) · [Русский](docs/README.ru.md) · [Українська](docs/README.uk.md) · [Español](docs/README.es.md) · [Português](docs/README.pt.md) · [Deutsch](docs/README.de.md) · [Français](docs/README.fr.md) · [Italiano](docs/README.it.md) · [Polski](docs/README.pl.md) · [Nederlands](docs/README.nl.md) · [Svenska](docs/README.sv.md) · [Türkçe](docs/README.tr.md) · [हिन्दी](docs/README.hi.md) · [Filipino](docs/README.fil.md) · [Bahasa Indonesia](docs/README.id.md)

| Download | Open after extracting |
| --- | --- |
| macOS 15+ · [Apple silicon](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-arm64.zip) · [Intel](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-macos-x64.zip) | `Channel Newsroom.app` |
| [Windows x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-windows-x64.zip) | `Channel Newsroom.exe` |
| [Linux x64](https://github.com/DavidVoitenko/channel-newsroom/releases/latest/download/channel-newsroom-linux-x64.tar.gz) | `./channel-newsroom` from the extracted directory |

![Channel Newsroom workspace showing a draft alongside the review queue](docs/images/workspace.png)

## Try the demo

The desktop downloads include everything needed to run the app. Extract the full archive and open the app. It opens the workspace in your default browser. Choose your **Language**, then **Demo queue**. Open a fictional story, edit its text, select **Save edits**, then **Approve**. The demo has its own queue. It needs no account or API key. Model requests and Telegram sending are disabled. The online demo lets you try the review steps without installing anything, and resets its changes on reload.

Linux requires a desktop and browser. The Linux build targets Ubuntu 22.04 or newer on x64. The macOS app has no Apple notarization and the Windows app has no publisher signature. Your operating system may ask you to review the download or may block it. The browser demo and [Python package](docs/cli.md) are also available.

**Upgrading from 0.1.3?** The desktop app uses a different data directory. Open your original queue to keep its delivery history. [Upgrade instructions](docs/cli.md#keep-your-queue-when-upgrading-from-013)

## Publish your first post

1. Switch to **My queue**. Enter a title, an optional source URL, and the post text. Choose **Add draft**. To bring in an existing file, open **Import from file**, select a local UTF-8 JSON, RSS, or Atom file up to 1 MB, and choose **Import drafts**.
2. Open the source, check the facts, and edit the body. Select **Save edits**, then **Approve**. The title is an editor label. Telegram receives the body as plain text.
3. In Telegram, open the official bot account and use `/newbot` to create a bot and receive a token. Add the bot as an administrator with permission to post in a test channel you control. [@BotFather](https://t.me/BotFather) · [Telegram bot setup](https://core.telegram.org/bots/tutorial#obtain-your-bot-token)
4. Open **Connections**. Enter the bot token and channel username in the form `@ExampleChannel`, or enter its negative numeric chat ID. Choose **Save connections**.
5. Choose **Preview for Telegram** in the approved draft. Check the destination and exact text. Choose **Send to Telegram** once and look for the receipt.

## Generate an editable draft

Open **Connections**, choose a writing assistant, and save the connection. Generation is optional.

- **OpenAI API**. Create a key in your OpenAI Platform account. Enter the key in **Connections**. The default model is `gpt-6.2-sol`. You can enter a model available to your project that supports Structured Outputs in the Responses API. Your API project needs billing or credits. [Project API keys](https://platform.openai.com/api-keys) · [API pricing](https://openai.com/api/pricing/)
- **Codex CLI**. Install the official command line program, then run `codex login` in a terminal and sign in with ChatGPT. Run `codex login status` to check the session and restart Channel Newsroom so it can find the CLI. Codex uses its own sign-in, default model, and usage limits. Use source notes you trust. The CLI may also include your global `AGENTS.md` instructions. [Install Codex CLI](https://developers.openai.com/codex/cli/) · [Codex authentication](https://developers.openai.com/codex/auth)

Choose the draft language from **Language** in the header. Add **Source notes** and select **Generate draft**. Include relevant excerpts in your notes. Check the result against your source and edit the body. Enter a title and an optional URL, then choose **Add draft**. Approval and sending are separate steps.

## Data and privacy

The app serves its workspace on `127.0.0.1`. Treat the private browser link as a credential. Drafts, source links, and delivery receipts are stored in plaintext SQLite. Keep the data directory and its backups private.

Telegram and OpenAI connection settings stay in server memory for the current app session. Codex manages its normal sign-in separately. Generating a draft sends your source notes and draft language to the selected provider. Confirming a publication sends the approved body, destination, and bot credential to Telegram. Use **Quit app** to stop the local service when done.

The desktop app stores its data in the following per-user locations.

| Platform | Data directory |
| --- | --- |
| macOS | `~/Library/Application Support/Channel Newsroom` |
| Windows | `%LOCALAPPDATA%\Channel Newsroom` |
| Linux | `$XDG_DATA_HOME/channel-newsroom` or `~/.local/share/channel-newsroom` |

Channel Newsroom is designed for a single editor. It sends plain text posts one at a time. Feed import reads files you provide. Telegram accepts up to 4,096 characters per post.

## Troubleshooting

| If you see | Check |
| --- | --- |
| The browser page does not open | Ensure you have a default browser. Quit any previous instance and reopen the app. |
| Generation fails | For OpenAI API, check your key, model access, and credits. For Codex CLI, check `codex --version` and `codex login status` in a terminal, then relaunch the app. |
| Telegram rejects a send | Check the destination, bot permissions, token, and text length. Choose **Request changes** and approve again before trying again. |
| A send is uncertain or interrupted | Wait for the attempt to finish, including in any other instance or CLI process. Check the channel directly. If you find the post, use **Record confirmed delivery** to enter its Telegram message ID. A locked attempt cannot be resent from the app. |

[Report a problem](https://github.com/DavidVoitenko/channel-newsroom/issues/new/choose) · [MIT license](LICENSE)
