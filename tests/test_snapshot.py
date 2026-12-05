"""Browser imports use the same file formats as the command line."""

import json
import unittest
from pathlib import Path

from channel_newsroom.intake import import_snapshot
from channel_newsroom.store import Store


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.store = self.enterContext(Store(Path(":memory:")))

    def test_summary_and_duplicate_do_not_change_existing_editor_decision(self):
        item = {"title": "Evening hours", "body": "Reading room open until 8."}
        first = self.store.add(item["title"], "", item["body"])
        self.store.review(first["id"], "approve", "Updated and checked.")
        text = "\ufeff" + json.dumps(
            [item, {"title": "Новина", "body": "Новий розклад."}, {**item, "body": ""}]
        )
        self.assertEqual(
            import_snapshot(self.store, text), dict(added=1, duplicates=1, skipped=1)
        )
        post = self.store.get(first["id"])
        self.assertEqual((post["status"], post["body"]), ("approved", "Updated and checked."))

    def test_feeds_create_unapproved_drafts(self):
        feeds = (
            '<rss version="2.0"><channel><item><title>One</title></item></channel></rss>',
            '<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Two</title></entry></feed>',
        )
        for source in feeds:
            self.assertEqual(import_snapshot(self.store, source)["added"], 1)
        self.assertEqual([row["status"] for row in self.store.list_drafts()], ["draft"] * 2)

    def test_invalid_snapshot_has_no_effect(self):
        for source in (
            "я" * 500_001, "[]", "<rss>", "/tmp/snapshot.json",
            json.dumps([{"title": "One", "body": "Text"}] * 101),
            "[" * 2000,
        ):
            with self.assertRaises(ValueError):
                import_snapshot(self.store, source)
        self.assertFalse(self.store.list_drafts())
