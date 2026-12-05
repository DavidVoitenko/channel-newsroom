"""Exercise the installed workspace in WebKit with temporary SQLite queues."""

import http.client
import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright

from channel_newsroom.panel import make_server
from channel_newsroom.providers import ProviderError
from channel_newsroom.store import Store, _SAMPLES


TELEGRAM_TOKEN = "123456789:synthetic_test_value_12345"
DESTINATION = "@test_newsroom"
OPENAI_KEY = "sk-synthetic-openai-test-key"
MODEL = "gpt-test-model"
TITLE = "Library update"
FIRST_BODY = "The library opens on Saturdays."
REVISED_BODY = "The library opens at 10:00.\nBring your library card."
SOURCE = "https://example.org/library-schedule"


def open_workspace(page, server, language="en"):
    origin = f"http://127.0.0.1:{server.server_port}"

    def local_requests_only(route):
        if route.request.url.startswith(origin + "/"):
            route.continue_()
        else:
            route.abort()

    page.route("**/*", local_requests_only)
    query = f"?lang={language}" if language else ""
    with page.expect_response(f"{origin}/panel.css") as stylesheet:
        page.goto(f"{origin}/{query}#access={server.access_token}")
    if not stylesheet.value.ok:
        raise AssertionError(f"Workspace stylesheet returned HTTP {stylesheet.value.status}")
    expect(page.locator("#new-draft")).to_be_visible()


def select_queue(page, queue):
    selector = page.locator(f'[data-queue="{queue}"]')
    selector.click()
    expect(selector).to_have_attribute("aria-pressed", "true")
    expect(page.locator("#new-draft input[name=title]")).to_be_editable()


def article(page, title):
    return page.locator("#drafts > article").filter(
        has=page.get_by_role("heading", name=title, exact=True)
    )


def action(card, name):
    return card.locator(f'button[data-action="{name}"]')


def add_draft(page, title, body, source=""):
    composer = page.locator("#new-draft")
    composer.locator('[name="title"]').fill(title)
    composer.locator('[name="source_url"]').fill(source)
    composer.locator('[name="body"]').fill(body)
    composer.locator('button[type="submit"]').click()
    card = article(page, title)
    expect(card).to_have_attribute("data-status", "draft")
    return card


def open_connections(page):
    connections = page.locator("#connections")
    if connections.get_attribute("open") is None:
        connections.locator("summary").click()
    return page.locator("#settings")


def configure_telegram(page):
    settings = open_connections(page)
    page.locator("#telegram-token").fill(TELEGRAM_TOKEN)
    page.locator("#chat-id").fill(DESTINATION)
    settings.locator('button[type="submit"]').click()
    expect(page.locator("#status")).to_have_attribute("data-tone", "success")


class WorkspaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        playwright = cls.enterClassContext(sync_playwright())
        cls.browser = playwright.webkit.launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.database = directory / "newsroom.sqlite3"
        self.enterContext(patch.dict(os.environ, {
            "OPENAI_API_KEY": "", "TELEGRAM_BOT_TOKEN": "", "TELEGRAM_CHAT_ID": "",
        }))
        self.enterContext(patch.object(
            http.client.HTTPSConnection, "connect",
            side_effect=AssertionError("External HTTPS is disabled during browser tests"),
        ))
        self.telegram = self.enterContext(patch(
            "channel_newsroom.delivery.send_message", return_value=("sent", 42),
        ))
        self.generate = self.enterContext(patch(
            "channel_newsroom.providers.generate", return_value=REVISED_BODY,
        ))
        self.enterContext(patch("channel_newsroom.providers.codex_available", return_value=True))
        self.server = self.enterContext(make_server(self.database, allow_exit=True))
        worker = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02})
        worker.start()
        self.addCleanup(worker.join, 5)
        self.addCleanup(self.server.shutdown)

    def new_page(self, width=1280, height=900, language="en"):
        page = self.browser.new_page(viewport={"width": width, "height": height}, locale="en-US")
        page.set_default_timeout(8_000)
        self.addCleanup(page.close)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        self.addCleanup(lambda: self.assertEqual(errors, [], "Uncaught browser errors"))
        open_workspace(page, self.server, language)
        return page

    def test_edit_review_cancel_and_send_the_confirmed_text(self):
        page = self.new_page(width=375, height=812)
        select_queue(page, "work")
        card = add_draft(page, TITLE, FIRST_BODY, SOURCE)
        expect(card.locator(f'a[href="{SOURCE}"]')).to_be_visible()
        card.locator("textarea").fill(REVISED_BODY)
        action(card, "save").click()
        expect(page.locator("#status")).to_have_attribute("data-tone", "success")
        page.reload()
        expect(card.locator("textarea")).to_have_value(REVISED_BODY)
        action(card, "approve").click()
        expect(card).to_have_attribute("data-status", "approved")
        self.telegram.assert_not_called()

        settings = open_connections(page)
        page.locator("#telegram-token").fill(TELEGRAM_TOKEN)
        page.locator("#chat-id").fill("invalid channel address")
        settings.locator('button[type="submit"]').click()
        expect(page.locator("#status")).to_have_attribute("data-tone", "error")
        expect(page.locator("#chat-id")).to_have_value("invalid channel address")
        page.locator("#chat-id").fill(DESTINATION)
        settings.locator('button[type="submit"]').click()
        expect(page.locator("#status")).to_have_attribute("data-tone", "success")
        expect(page.locator("#telegram-token")).to_have_value("")

        action(card, "preview").click()
        dialog = page.get_by_role("dialog")
        expect(dialog).to_be_visible()
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.assertEqual(page.locator("#confirmation-text").text_content(), REVISED_BODY)
        expect(page.locator("#confirmation-destination")).to_contain_text(DESTINATION)
        page.locator("#cancel").click()
        expect(dialog).to_be_hidden()
        expect(card).to_have_attribute("data-status", "approved")
        self.telegram.assert_not_called()

        action(card, "preview").click()
        page.keyboard.press("Escape")
        expect(dialog).to_be_hidden()
        self.telegram.assert_not_called()

        action(card, "preview").click()
        page.locator("#confirm").click()
        expect(dialog).to_be_hidden()
        expect(card).to_have_attribute("data-status", "sent")
        self.telegram.assert_called_once_with(TELEGRAM_TOKEN, DESTINATION, REVISED_BODY)
        with Store(self.database) as store:
            saved = store.list_drafts()[0]
        self.assertEqual((saved["destination"], saved["message_id"]), (DESTINATION, 42))

    def test_demo_is_separate_and_mobile_editing_keeps_unsaved_text(self):
        page = self.new_page(width=375, height=812, language="uk")
        expect(page.locator("html")).to_have_attribute("lang", "uk")
        select_queue(page, "work")
        card = add_draft(page, TITLE, FIRST_BODY, SOURCE + "/" + "long-link-" * 25)
        card.locator("textarea").fill(REVISED_BODY)
        page.locator('#new-draft [name="title"]').fill("Pending intake title")
        page.locator('#new-draft [name="body"]').fill("Pending intake text")
        select_queue(page, "demo")
        expect(page.locator("#drafts > article")).to_have_count(2)
        expect(card).to_have_count(0)
        expect(page.locator("#connections")).to_be_hidden()
        expect(page.locator("#generate")).to_be_hidden()
        demo_card = page.locator("#drafts > article").first
        action(demo_card, "approve").click()
        expect(demo_card).to_have_attribute("data-status", "approved")
        expect(action(demo_card, "preview")).to_have_count(0)
        expect(action(demo_card, "setupTelegram")).to_have_count(0)
        select_queue(page, "work")
        expect(card.locator("textarea")).to_have_value(REVISED_BODY)
        expect(page.locator('#new-draft [name="title"]')).to_have_value("Pending intake title")
        expect(page.locator('#new-draft [name="body"]')).to_have_value("Pending intake text")
        page.locator("#refresh").click()
        expect(card.locator("textarea")).to_have_value(REVISED_BODY)
        page.locator("#language").select_option("ru")
        expect(page.locator("html")).to_have_attribute("lang", "ru")
        expect(card.locator("textarea")).to_have_value(REVISED_BODY)
        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
        self.telegram.assert_not_called()
        self.generate.assert_not_called()

    def test_selected_language_is_remembered_in_a_fresh_browser_context(self):
        page = self.new_page()
        page.locator("#language").select_option("uk")
        expect(page.locator("html")).to_have_attribute("lang", "uk")
        page.locator("#refresh").click()
        expect(page.locator("#status")).to_be_empty()
        fresh_page = self.new_page(language=None)
        expect(fresh_page.locator("html")).to_have_attribute("lang", "uk")

    def test_stale_review_does_not_replace_another_edit_or_erase_local_text(self):
        page = self.new_page()
        select_queue(page, "work")
        card = add_draft(page, TITLE, FIRST_BODY)
        other = self.new_page()
        select_queue(other, "work")
        other_card = article(other, TITLE)
        card.locator("textarea").fill("A local edit still pending.")
        other_card.locator("textarea").fill("Already saved from the other browser tab.")
        action(other_card, "save").click()
        expect(other.locator("#status")).to_have_attribute("data-tone", "success")
        action(card, "approve").click()
        expect(page.locator("#status")).to_have_attribute("data-tone", "error")
        expect(card.locator("textarea")).to_have_value("A local edit still pending.")
        with Store(self.database) as store:
            saved = store.list_drafts()[0]
        self.assertEqual(saved["status"], "draft")
        self.assertEqual(saved["body"], "Already saved from the other browser tab.")

    def test_openai_model_and_notes_are_used_and_generation_never_queues_a_draft(self):
        page = self.new_page()
        select_queue(page, "work")
        settings = open_connections(page)
        page.locator("#provider").select_option("openai")
        page.locator("#model").fill(MODEL)
        page.locator("#openai-key").fill(OPENAI_KEY)
        settings.locator('button[type="submit"]').click()
        expect(page.locator("#status")).to_have_attribute("data-tone", "success")
        expect(page.locator("#model")).to_have_value(MODEL)
        expect(page.locator("#openai-key")).to_have_value("")
        composer = page.locator("#new-draft")
        notes = "Saturday at 10:00. Bring a library card."
        composer.locator('[name="title"]').fill(TITLE)
        composer.locator('[name="source_url"]').fill(SOURCE)
        composer.locator('[name="notes"]').fill(notes)
        composer.locator('[name="body"]').fill(FIRST_BODY)
        with page.expect_event("dialog") as canceled:
            page.once("dialog", lambda dialog: dialog.dismiss())
            page.locator("#generate").click()
        self.assertEqual(canceled.value.type, "confirm")
        expect(composer.locator('[name="body"]')).to_have_value(FIRST_BODY)
        self.generate.assert_not_called()

        self.generate.side_effect = ProviderError("provider_failed")
        page.once("dialog", lambda dialog: dialog.accept())
        page.locator("#generate").click()
        expect(page.locator("#status")).to_have_attribute("data-tone", "error")
        expect(composer.locator('[name="body"]')).to_have_value(FIRST_BODY)

        self.generate.side_effect = None
        self.generate.reset_mock()
        page.once("dialog", lambda dialog: dialog.accept())
        page.locator("#generate").click()
        expect(composer.locator('[name="body"]')).to_have_value(REVISED_BODY)
        expect(composer.locator('[name="title"]')).to_have_value(TITLE)
        expect(composer.locator('[name="source_url"]')).to_have_value(SOURCE)
        self.generate.assert_called_once_with(
            provider="openai", model=MODEL, api_key=OPENAI_KEY, body=notes, language="en",
        )
        with Store(self.database) as store:
            self.assertEqual(store.list_drafts(), [])
        composer.locator('button[type="submit"]').click()
        expect(article(page, TITLE)).to_have_attribute("data-status", "draft")
        self.telegram.assert_not_called()

    def test_changing_the_destination_invalidates_an_open_confirmation(self):
        page = self.new_page()
        select_queue(page, "work")
        card = add_draft(page, TITLE, REVISED_BODY)
        action(card, "approve").click()
        expect(card).to_have_attribute("data-status", "approved")
        configure_telegram(page)
        action(card, "preview").click()
        expect(page.locator("#confirmation-destination")).to_contain_text(DESTINATION)

        other = self.new_page()
        select_queue(other, "work")
        other_settings = open_connections(other)
        other.locator("#chat-id").fill("@another_newsroom")
        other_settings.locator('button[type="submit"]').click()
        expect(other.locator("#status")).to_have_attribute("data-tone", "success")

        page.locator("#confirm").click()
        expect(page.locator("#status")).to_have_attribute("data-tone", "error")
        expect(card).to_have_attribute("data-status", "approved")
        self.telegram.assert_not_called()

    def test_uncertain_delivery_can_record_a_receipt_without_sending_again(self):
        self.telegram.return_value = ("uncertain", None)
        page = self.new_page()
        select_queue(page, "work")
        configure_telegram(page)
        card = add_draft(page, TITLE, REVISED_BODY)
        action(card, "approve").click()
        action(card, "preview").click()
        page.locator("#confirm").click()
        expect(card).to_have_attribute("data-status", "uncertain")
        expect(action(card, "preview")).to_have_count(0)
        page.locator("#refresh").click()
        action(card, "resolve").click()
        expect(page.locator("#confirmation-destination")).to_contain_text(DESTINATION)
        exact_id = 2**53 + 1
        page.locator("#message-id").fill(str(exact_id))
        page.locator("#confirm").click()
        expect(card).to_have_attribute("data-status", "sent")
        expect(card).to_contain_text(str(exact_id))
        self.telegram.assert_called_once_with(TELEGRAM_TOKEN, DESTINATION, REVISED_BODY)

    def test_import_reads_a_local_file_and_leaves_existing_edits_intact(self):
        page = self.new_page()
        select_queue(page, "work")
        card = add_draft(page, TITLE, FIRST_BODY)
        card.locator("textarea").fill(REVISED_BODY)
        page.locator("#import > summary").click()
        file_input = page.locator("#import-file")
        submit = page.locator('#import-form button[type="submit"]')
        file_input.set_input_files({
            "name": "invalid.json", "mimeType": "application/json", "buffer": b"{",
        })
        submit.click()
        expect(page.locator("#status")).to_have_attribute("data-tone", "error")
        expect(card.locator("textarea")).to_have_value(REVISED_BODY)
        imported = {"title": "Imported draft", "body": "News item from a local file.",
                    "source_url": "https://example.org/local-file"}
        file_input.set_input_files({
            "name": "drafts.json", "mimeType": "application/json",
            "buffer": json.dumps([imported]).encode(),
        })
        submit.click()
        expect(article(page, imported["title"])).to_have_attribute("data-status", "draft")
        expect(card.locator("textarea")).to_have_value(REVISED_BODY)
        self.telegram.assert_not_called()

    def test_pristine_demo_sample_localizes_until_review(self):
        original_title, source, original_body = _SAMPLES[0]
        with Store(self.database) as store:
            store.add(*_SAMPLES[0])
        page = self.new_page(language="uk")
        select_queue(page, "demo")
        card = page.locator("article").filter(has=page.locator(f'a[href="{source}"]'))
        title, body = page.evaluate("[labels.uk.previewLibraryTitle, labels.uk.previewLibraryBody]")
        expect(card.locator("h3")).to_have_text(title)
        expect(card.locator("textarea")).to_have_value(body)
        action(card, "approve").click()
        expect(card).to_have_attribute("data-status", "approved")
        page.locator("#language").select_option("en")
        page.locator("#refresh").click()
        expect(card.locator("h3")).to_have_text(title)
        expect(card.locator("pre")).to_have_text(body)
        action(card, "return").click()
        card.locator("textarea").fill("Editor's own text")
        action(card, "save").click()
        expect(action(card, "save")).to_be_disabled()
        page.locator("#language").select_option("ru")
        select_queue(page, "work")
        expect(card.locator("h3")).to_have_text(original_title)
        expect(card.locator("textarea")).to_have_value(original_body)
        select_queue(page, "demo")
        expect(page.locator("#drafts article")).to_have_count(2)
        expect(card.locator("h3")).to_have_text(title)
        expect(card.locator("textarea")).to_have_value("Editor's own text")
