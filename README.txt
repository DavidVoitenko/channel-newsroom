CHANNEL NEWSROOM
================

Download the wheel or source archive from the latest release.
  https://github.com/DavidVoitenko/channel-newsroom/releases/latest

Read the full guides in 15 languages.
  https://github.com/DavidVoitenko/channel-newsroom/tree/main/src/channel_newsroom/guides

A local, single-editor queue for reviewing text and publishing approved posts to Telegram.

Install and open the demo
-------------------------
Requires Python 3.11 or later. Run inside a Python virtual environment.
To install a downloaded wheel, use `python -m pip install ./FILE.whl`.
Replace FILE.whl with the downloaded filename.
The repository and source archive contain the example files.

  git clone https://github.com/DavidVoitenko/channel-newsroom.git
  cd channel-newsroom
  python -m pip install .
  channel-newsroom demo --open

The sample queue is separate and cannot send messages. The panel only listens on
127.0.0.1. You can try it without a model, API keys, or a Telegram account.

Work with your own queue
-----------------------
  channel-newsroom --data-dir news ingest examples/drafts.json
  channel-newsroom --data-dir news serve --open

You can also add notes in the browser or import a local UTF-8 RSS 2.0 or Atom
1.0 file. JSON input accepts title, body, and optional source_url. A repeated
source and identical normalized text returns the existing draft. Material changes
create a new draft for review. Review the source and edit the body in the panel.
The title is an editor label. Only the reviewed body is sent to Telegram.

Private panel access
--------------------
Use --open with serve or demo to open a private link in your default browser.
The terminal normally displays the local address alone. To open the panel
manually on this computer, print its private link in a trusted terminal.

  channel-newsroom --data-dir news serve --print-link

Anyone with the link and access to the local port can read and edit the queue
while the server runs. The panel removes the key from the address bar on load
and uses the tab's session storage for reloads. Each restart issues a fresh
link. Keep private links out of shared logs and screenshots. Use a trusted
computer and browser, as the browser receives the full link when it launches.

SQLite stores draft text in plaintext. Protect the data directory and backups.
The list, approve, return, preview and resolve commands print draft text.
Treat their output and terminal history as private.

Publish a reviewed draft
------------------------
  channel-newsroom --data-dir news list
  channel-newsroom --data-dir news approve 1
  channel-newsroom --data-dir news preview 1
  channel-newsroom --data-dir news send 1 --chat-id @ExampleChannel

Use the draft ID reported by list. You can also approve it in the panel.
Pass --data-dir before the subcommand. Pass --port after serve or demo.
Without --data-dir, the normal queue is .newsroom/newsroom.sqlite3 and the
demo queue is .newsroom/demo/newsroom.sqlite3, relative to the launch folder.

Set TELEGRAM_BOT_TOKEN in your shell environment first. The bot needs permission
to post in the chosen channel. Start with a channel you control for testing.
The command records a delivery receipt or a failure state in SQLite. An uncertain
or interrupted attempt is locked against another send. Check the actual channel
after the attempt has ended. If you find the message, record its ID with
`channel-newsroom --data-dir news resolve 1 --message-id 123`. A confirmed
rejection can be returned for another
review after the cause has been resolved.

The local edition focuses on file intake, manual review, and explicit text
publication. Workflows that require multiple editors, automatic collection,
model-generated drafts, or media attachments use a different deployment.

Run channel-newsroom guide ru for a localized quick start.
Available guides: en, ru, uk, es, pt, de, fr, it, pl, nl, sv, tr, hi, fil, id.

MIT license. Published by Davyd Voitenko.

The GitHub Actions python-source artifact is the distribution tarball. Its
filesystem ownership and timestamps are normalized before upload.
