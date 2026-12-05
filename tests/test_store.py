import os
import shutil
import sqlite3
import stat
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from threading import Barrier

from channel_newsroom.store import ReviewConflict, Store, review_revision


class StoreTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "drafts.sqlite"

    def test_old_approved_queue_migrates_under_concurrent_open(self):
        with closing(sqlite3.connect(self.path)) as database:
            database.executescript("""
                CREATE TABLE IF NOT EXISTS drafts (
                    id INTEGER PRIMARY KEY,
                    title TEXT NOT NULL,
                    source_url TEXT NOT NULL,
                    body TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'draft' CHECK (
                        status IN ('draft', 'returned', 'approved', 'sending', 'sent', 'uncertain', 'rejected')
                    ),
                    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
                    destination TEXT,
                    message_id INTEGER,
                    source_key TEXT NOT NULL,
                    content_key TEXT NOT NULL,
                    UNIQUE (source_key, content_key)
                );
                CREATE TABLE IF NOT EXISTS metadata (
                    key TEXT PRIMARY KEY
                );
                INSERT INTO drafts (id, title, source_url, body, status, destination,
                                    message_id, source_key, content_key)
                VALUES (1, 'Old', '', 'Reviewed', 'approved', NULL, NULL, '', 'one'),
                       (2, 'Old', '', 'Incomplete', 'sending', '@example', NULL, '', 'two'),
                       (3, 'Old', '', 'Unconfirmed', 'uncertain', '@example', NULL, '', 'three'),
                       (4, 'Old', '', 'Delivered', 'sent', '@example', 123, '', 'four');
            """)
        demo = self.path.with_name("demo.sqlite")
        shutil.copyfile(self.path, demo)
        with closing(sqlite3.connect(demo)) as database, database:
            database.execute("INSERT INTO metadata VALUES ('demo')")
        with Store(demo) as store, self.assertRaisesRegex(ValueError, "Demo databases"):
            store.claim_delivery(1, "@example")
        start = Barrier(2, timeout=5)

        def open_old(_):
            start.wait()
            with Store(self.path) as store:
                return store.get(1)

        with ThreadPoolExecutor(max_workers=2) as workers:
            original, other = workers.map(open_old, range(2))
        self.assertEqual(original, other)
        self.assertEqual(original["body"], "Reviewed")
        self.assertEqual(original["status"], "approved")
        with Store(self.path) as store:
            for draft_id, status in ((2, "sending"), (3, "uncertain"), (4, "sent")):
                draft = store.get(draft_id)
                self.assertEqual(draft["status"], status)
                self.assertEqual(draft["destination"], "@example")
                with self.assertRaises(ValueError):
                    store.claim_delivery(draft_id, "@example")
            self.assertEqual(store.get(4)["message_id"], 123)
            store.review(1, "return")
            renewed = store.review(1, "approve")
            with self.assertRaises(ReviewConflict):
                store.claim_delivery(1, "@example", revision=review_revision(original))
            claimed = store.claim_delivery(
                1, "@example", revision=review_revision(renewed)
            )
            self.assertEqual(claimed["body"], "Reviewed")
            self.assertEqual(claimed["status"], "sending")

    def test_deduplicates_an_original_even_when_review_changes_body(self):
        with Store(self.path) as store:
            draft = store.add(
                "Café  bulletin", "HTTPS://EXAMPLE.INVALID:443", "First\n  dispatch."
            )
            self.assertEqual(draft["status"], "draft")
            self.assertEqual(draft["body"], "First\n  dispatch.")
            self.assertIsNone(draft["destination"])
            self.assertIsNone(draft["message_id"])
            revised = store.review(draft["id"], "return", "Revised dispatch.")
            duplicate = store.add(
                "Cafe\u0301 bulletin", "https://example.invalid/", "First dispatch."
            )
            different = store.add(
                "Café bulletin", "https://example.invalid/", "Second dispatch."
            )
            self.assertEqual(duplicate, revised)
            self.assertNotEqual(different["id"], draft["id"])
            self.assertEqual(store.list_drafts(), [different, revised])

    def test_source_can_be_empty_or_absolute_http_url(self):
        with Store(self.path) as store:
            for url in (
                "file:///story",
                "//example.invalid/story",
                "https:no-host",
                "https://a:bad",
                "http://a b",
                "https://synthetic:dummy@example.invalid/story",
                "https://@example.invalid/story",
                "https://example.invalid\\story",
            ):
                with self.subTest(url=url), self.assertRaises(ValueError):
                    store.add("Bulletin", url, "An example.")
            manual = store.add("Bulletin", "", "An example.")
            sourced = store.add(
                "Bulletin", "http://example.invalid/story", "An example."
            )
            self.assertNotEqual(manual["id"], sourced["id"])
            self.assertEqual(store.add("Bulletin", " ", "An example."), manual)
            self.assertEqual(manual["source_url"], "")

    def test_limit_is_enforced_for_import_and_review(self):
        prefix = "https://example.invalid/"
        url = prefix + "x" * (2048 - len(prefix))
        with Store(self.path) as store:
            at_limit = store.add("t" * 300, url, "b" * 20_000)
            for field, title, source, body in (
                ("title", "t" * 301, url, "Bulletin"),
                ("URL", "Bulletin", url + "x", "A report."),
                ("body", "Bulletin", "", "b" * 20_001),
            ):
                with (
                    self.subTest(field=field),
                    self.assertRaisesRegex(ValueError, field),
                ):
                    store.add(title, source, body)
            with self.assertRaisesRegex(ValueError, "body"):
                store.review(at_limit["id"], "approve", "b" * 20_001)
            self.assertEqual(store.list_drafts(), [at_limit])

    def test_demo_cannot_claim_from_an_open_connection_or_a_copied_database(self):
        with Store(self.path) as store:
            draft_id = store.add("Bulletin", "", "An example.")["id"]
            store.review(draft_id, "approve")
            self.assertFalse(store.is_demo())
            with Store(self.path) as marker:
                marker.mark_demo()
                marker.mark_demo()
            with self.assertRaisesRegex(ValueError, "Demo databases"):
                store.claim_delivery(draft_id, "@example")

        copied_path = self.path.with_name("copied.sqlite")
        shutil.copyfile(self.path, copied_path)
        with Store(copied_path) as store:
            self.assertTrue(store.is_demo())
            with self.assertRaisesRegex(ValueError, "Demo databases"):
                store.claim_delivery(draft_id, "@example")
            self.assertEqual(store.get(draft_id)["status"], "approved")

    @unittest.skipUnless(os.name == "posix", "requires POSIX file modes")
    def test_new_database_gets_private_mode_and_existing_mode_is_preserved(self):
        with Store(self.path):
            self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)
        self.path.chmod(0o640)
        with Store(self.path):
            self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o640)

    def test_approval_and_sent_delivery_use_the_reviewed_body(self):
        with Store(self.path) as store:
            draft_id = store.add("Bulletin", "", "Original dispatch.")["id"]
            for state in ("draft", "returned"):
                with self.subTest(state=state), self.assertRaises(ValueError):
                    store.claim_delivery(draft_id, "@example")
                self.assertEqual(store.review(draft_id, "return")["status"], "returned")
            self.assertEqual(
                store.review(draft_id, "approve", "Edited dispatch.")["status"],
                "approved",
            )
            claim = store.claim_delivery(draft_id, "@example")
            self.assertEqual(claim["body"], "Edited dispatch.")
            self.assertEqual(claim["status"], "sending")
            self.assertEqual(claim["destination"], "@example")
            with self.assertRaises(ValueError):
                store.review(draft_id, "return")
            with self.assertRaises(ValueError):
                store.finish_delivery(draft_id, "sent")
            sent = store.finish_delivery(draft_id, "sent", 42)
            self.assertEqual(sent["status"], "sent")
            self.assertEqual(sent["message_id"], 42)
        with Store(self.path) as store:
            with self.assertRaises(ValueError):
                store.review(draft_id, "return", "An attempted edit.")
            with self.assertRaises(ValueError):
                store.finish_delivery(draft_id, "uncertain")
            self.assertEqual(store.get(draft_id), sent)

    def test_concurrent_claim_and_restart_do_not_reclaim(self):
        with Store(self.path) as store:
            draft_id = store.add("Bulletin", "", "An example.")["id"]
            store.review(draft_id, "approve")

        start = Barrier(2, timeout=5)

        def claim(destination):
            with Store(self.path) as store:
                start.wait()
                try:
                    return store.claim_delivery(draft_id, destination)
                except ValueError:
                    return None

        with ThreadPoolExecutor(max_workers=2) as workers:
            results = list(workers.map(claim, ("@first_example", "@second_example")))
        claims = [result for result in results if result is not None]
        self.assertEqual(len(claims), 1)

        with Store(self.path) as store:
            with self.assertRaises(ValueError):
                store.claim_delivery(draft_id, "@example")
            self.assertEqual(store.get(draft_id), claims[0])
            uncertain = store.finish_delivery(draft_id, "uncertain")
            self.assertEqual(uncertain["status"], "uncertain")
            with self.assertRaises(ValueError):
                store.review(draft_id, "return")
            with self.assertRaises(ValueError):
                store.claim_delivery(draft_id, "@example")
            with self.assertRaises(ValueError):
                store.finish_delivery(draft_id, "sent", 42)
            self.assertEqual(store.get(draft_id), uncertain)

    def test_rejected_requires_explicit_return_and_fresh_approval(self):
        with Store(self.path) as store:
            draft_id = store.add("Bulletin", "", "An example.")["id"]
            store.review(draft_id, "approve")
            store.claim_delivery(draft_id, "@example")
            self.assertEqual(
                store.finish_delivery(draft_id, "rejected")["status"], "rejected"
            )
            with self.assertRaises(ValueError):
                store.claim_delivery(draft_id, "@example")
            with self.assertRaises(ValueError):
                store.review(draft_id, "approve")
            returned = store.review(draft_id, "return", "Corrected dispatch.")
            self.assertIsNone(returned["destination"])
            with self.assertRaises(ValueError):
                store.claim_delivery(draft_id, "@other_example")
            store.review(draft_id, "approve")
            second = store.claim_delivery(draft_id, "@other_example")
            self.assertEqual(second["body"], "Corrected dispatch.")
            self.assertEqual(second["destination"], "@other_example")

    def test_resolution_only_records_confirmed_message_for_incomplete_delivery(self):
        for outcome in ("sending", "uncertain"):
            with self.subTest(outcome=outcome), Store(self.path) as store:
                draft_id = store.add("Bulletin", "", f"Example for {outcome}.")["id"]
                store.review(draft_id, "approve")
                with self.assertRaisesRegex(ValueError, "approved"):
                    store.resolve_delivery(draft_id, 42)
                store.claim_delivery(draft_id, "@example")
                if outcome == "uncertain":
                    store.finish_delivery(draft_id, "uncertain")
                with self.assertRaisesRegex(ValueError, "Message ID"):
                    store.resolve_delivery(draft_id, 0)
                self.assertEqual(store.get(draft_id)["status"], outcome)
                resolved = store.resolve_delivery(draft_id, 42)
                self.assertEqual(resolved["status"], "sent")
                self.assertEqual(resolved["message_id"], 42)
                self.assertEqual(resolved["destination"], "@example")
                with self.assertRaisesRegex(ValueError, "sent"):
                    store.resolve_delivery(draft_id, 43)
                with self.assertRaisesRegex(ValueError, "sent"):
                    store.claim_delivery(draft_id, "@example")

    def test_context_manager_closes_connection(self):
        with Store(self.path) as store:
            self.assertEqual(store.list_drafts(), [])
        with self.assertRaises(sqlite3.ProgrammingError):
            store.list_drafts()
