# Python and command line

The Python package runs on Python 3.11 or later. Use a virtual environment and download the wheel from the [latest release](https://github.com/DavidVoitenko/channel-newsroom/releases/latest). These commands use the release wheel. Run them in the directory containing the download.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install ./channel_newsroom-0.2.0-py3-none-any.whl
channel-newsroom demo --open
```

In Windows PowerShell, use `py -3 -m venv .venv` and `.\.venv\Scripts\Activate.ps1`. You can also call `.\.venv\Scripts\python.exe -m pip` and `.\.venv\Scripts\channel-newsroom.exe` directly. If installing from an extracted source archive or clone, use `python -m pip install .` from the directory containing `pyproject.toml`.

## Start a real queue

```sh
channel-newsroom --data-dir news serve --open
```

Add a draft in the panel or ingest a local file from a second terminal. The source archive and repository include [example JSON](../examples/drafts.json) and [example RSS](../examples/rss.xml). JSON accepts records with `title`, `body`, and optional `source_url`. Feed intake supports local UTF-8 RSS 2.0 and Atom 1.0 files. A repeated source and identical normalized text returns the existing draft. Material changes create a draft for review.

```sh
channel-newsroom --data-dir news ingest examples/drafts.json
channel-newsroom --data-dir news list
```

The local database is `.newsroom/newsroom.sqlite3` by default, relative to the launch directory. `--data-dir` changes the directory for the command and belongs before the subcommand. `demo` adds a `demo` subdirectory. A demo database blocks delivery. Pass `--port` after `serve` or `demo`. Use `--port 0` to let the system choose a free port.

If the browser cannot open, restart with `--print-link` and paste the link in a trusted browser on the same machine. The panel listens on `127.0.0.1`. Anyone with the private link and access to the local port can use the queue while the server runs. The panel removes the token from the address bar on load and uses tab session storage for reloads. A restart creates a new token. Keep it out of terminal logs, screenshots and shared messages. Commands that return draft text can expose it in the console.

## Deliver a reviewed post

Set `TELEGRAM_BOT_TOKEN` in the current shell using your usual method for handling credentials. The bot needs permission to post in the destination. Use a channel you control for the first test. Replace `1` with the ID from `list` and use your channel’s username or negative numeric ID.

```sh
channel-newsroom --data-dir news approve 1
channel-newsroom --data-dir news preview 1
channel-newsroom --data-dir news send 1 --chat-id @ExampleChannel
```

A successful send records the message ID. A confirmed rejection can be returned with `return 1` for further review once you have corrected its cause. An uncertain or interrupted send remains locked. Check the actual channel when the attempt has ended. If you find the message, use its ID to record delivery.

```sh
channel-newsroom --data-dir news resolve 1 --message-id 123
```

Read an installed quick start with `channel-newsroom guide en`. Available guides include `en`, `ru`, `uk`, `es`, `pt`, `de`, `fr`, `it`, `pl`, `nl`, `sv`, `tr`, `hi`, `fil`, `id`.

[Desktop installation and full workflow](../README.md)
