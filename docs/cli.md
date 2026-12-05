# Python and command line

The Python package needs Python 3.11 or later. Download the wheel from the [latest release](https://github.com/DavidVoitenko/channel-newsroom/releases/latest). Open a terminal in the download directory and use the exact wheel filename you downloaded.

**macOS and Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install ./channel_newsroom-0.2.0-py3-none-any.whl
.venv/bin/channel-newsroom demo --open
```

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\channel_newsroom-0.2.0-py3-none-any.whl
.\.venv\Scripts\channel-newsroom.exe demo --open
```

For the remaining examples, activate your virtual environment or call its `channel-newsroom` executable directly as shown above. If you have an extracted source archive or clone, you can install the package with `python -m pip install .` in your virtual environment. Run that command from the directory containing `pyproject.toml`.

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

## Keep your queue when upgrading from 0.1.3

The desktop launcher starts in a per-user data directory. The old CLI starts in `.newsroom` relative to the directory you previously ran it from, or in your former `--data-dir`. A fresh desktop queue can therefore appear empty while your old queue is still on disk.

1. Stop the old server and any newsroom commands using that queue. Back up the entire old data directory, including `newsroom.sqlite3`.
2. Install the new Python package. Replace the example path with the directory containing the old database, then launch the updated panel on the existing queue.

```sh
channel-newsroom --data-dir "/absolute/path/to/old-directory" serve --open
```

Open the old queue directly to preserve draft IDs and delivery states. Reimporting old posts as new drafts can lose that history and duplicate a publication. Keep the same `--data-dir` for future sessions on this queue. If you have an uncertain or interrupted delivery, check the destination and reconcile it before any new send.

## Deliver a reviewed post

Set `TELEGRAM_BOT_TOKEN` in the current shell using your usual method for handling credentials. The bot needs permission to post in the destination. Use a channel you control for the first test. Replace `1` with the ID from `list` and use your channel’s username or negative numeric ID.

```sh
channel-newsroom --data-dir news approve 1
channel-newsroom --data-dir news preview 1
channel-newsroom --data-dir news send 1 --chat-id @ExampleChannel
```

Review and send from a single editor session. Keep the draft unchanged between CLI preview and send, since `send` uses the approved text in the queue when it runs. When sending through the panel, the app checks the text and destination against the confirmation you saw. A successful send records the message ID. A confirmed rejection can be returned with `return 1` for further review once you have corrected its cause. An uncertain or interrupted send remains locked. Check the actual channel when the attempt has ended. If you find the message, use its ID to record delivery.

```sh
channel-newsroom --data-dir news resolve 1 --message-id 123
```

Read an installed quick start with `channel-newsroom guide en`. Available guides include `en`, `ru`, `uk`, `es`, `pt`, `de`, `fr`, `it`, `pl`, `nl`, `sv`, `tr`, `hi`, `fil`, `id`.

[Desktop installation and full workflow](../README.md)
