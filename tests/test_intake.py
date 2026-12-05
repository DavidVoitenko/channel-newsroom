import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from channel_newsroom.cli import main

_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel><title>Local sample</title>
    <item>
      <title>Café bulletin</title>
      <link>HTTPS://EXAMPLE.INVALID:443/events</link>
      <description><![CDATA[<p>A &amp; B.</p><script>hidden</script><p>Next line.</p>]]></description>
    </item>
  </channel>
</rss>"""
_ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>Local sample</title>
  <entry>
    <title>Cafe\u0301  bulletin</title>
    <link rel="self" href="https://example.invalid/feed"/>
    <link rel="alternate" href="https://example.invalid/events"/>
    <summary type="html">&lt;p&gt;A &amp;amp; B. Next line.&lt;/p&gt;</summary>
  </entry>
</feed>"""


class IntakeTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.source = root / "snapshot"
        self.queue = root / "news"
        network = patch(
            "socket.socket.connect", side_effect=AssertionError("unexpected network")
        )
        network.start()
        self.addCleanup(network.stop)

    def _invoke(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(["--data-dir", str(self.queue), *args])
        output = stdout.getvalue()
        return code, json.loads(output) if output else None, stderr.getvalue()

    def _ingest(self, content):
        if isinstance(content, str):
            content = content.encode("utf-8")
        self.source.write_bytes(content)
        return self._invoke("ingest", str(self.source))

    def _accepted_ids(self, content):
        code, result, stderr = self._ingest(content)
        self.assertEqual((code, stderr), (0, ""))
        self.assertEqual(result["errors"], [])
        return result["draft_ids"]

    def test_local_rss_and_atom_share_normalized_duplicate(self):
        first = self._accepted_ids("\ufeff" + _RSS)
        self.assertEqual(len(first), 1)
        self.assertEqual(self._accepted_ids(_RSS), first)
        self.assertEqual(self._accepted_ids(_ATOM), first)

        changed = self._accepted_ids(_ATOM.replace("Next line.", "Updated line."))
        self.assertEqual(len(changed), 1)
        self.assertNotEqual(first, changed)
        code, drafts, stderr = self._invoke("list")
        self.assertEqual((code, stderr), (0, ""))
        self.assertEqual([draft["id"] for draft in drafts], changed + first)
        self.assertEqual(drafts[0]["body"], "A & B. Updated line.")
        self.assertEqual(drafts[0]["source_url"], "https://example.invalid/events")
        self.assertEqual(drafts[1]["title"], "Café bulletin")
        self.assertEqual(drafts[1]["body"], "A & B.\nNext line.")

    def test_atom_xhtml_content_preserves_nested_text(self):
        source = """<feed xmlns="http://www.w3.org/2005/Atom">
          <entry>
            <title type="xhtml"><div xmlns="http://www.w3.org/1999/xhtml">Café <b>bulletin</b></div></title>
            <content type="xhtml"><div xmlns="http://www.w3.org/1999/xhtml"><p>First line.</p><p>Next <b>line</b>.</p></div></content>
          </entry>
        </feed>"""
        self.assertEqual(len(self._accepted_ids(source)), 1)
        code, drafts, stderr = self._invoke("list")
        self.assertEqual((code, stderr), (0, ""))
        self.assertEqual(drafts[0]["title"], "Café bulletin")
        self.assertEqual(drafts[0]["body"], "First line.\nNext line.")

    def test_rss_without_title_uses_a_bounded_label_and_keeps_the_body(self):
        first = "a" * 301
        feed = f"""<rss version="2.0"><channel><item>
          <description><![CDATA[<p>{first}</p>Next line]]></description>
        </item></channel></rss>"""
        self._accepted_ids(feed)
        draft = self._invoke("list")[1][0]
        self.assertEqual(draft["title"], first[:300])
        self.assertEqual(draft["body"], first + "\nNext line")

    def test_atom_inherits_xml_base_and_reads_html_media_type(self):
        feed = """<feed xmlns="http://www.w3.org/2005/Atom"
                   xml:base="https://example.invalid/archive/">
          <entry xml:base="2026/">
            <title>Update</title>
            <link xml:base="stories/" href="one"/>
            <content type="text/html; charset=utf-8">&lt;p&gt;Café&lt;/p&gt;</content>
          </entry>
        </feed>"""
        self._accepted_ids(feed)
        draft = self._invoke("list")[1][0]
        self.assertEqual(
            draft["source_url"], "https://example.invalid/archive/2026/stories/one"
        )
        self.assertEqual(draft["body"], "Café")

    def test_malformed_input_is_rejected_without_partial_ingest(self):
        cases = {
            "bad JSON": '[{"title":"Local bulletin",',
            "wrong JSON fields": '[{"title":"Valid","body":"Local"},{"unknown":"field"}]',
            "bad XML": "<rss><channel>",
            "wrong RSS version": _RSS.replace('version="2.0"', 'version="0.91"'),
            "RSS with no version": _RSS.replace(' version="2.0"', ""),
            "wrong namespace": '<feed xmlns="urn:example:feed"><entry/></feed>',
            "bad encoding": b"\xff\xfe\x00",
        }
        for label, content in cases.items():
            with self.subTest(label=label):
                code, result, stderr = self._ingest(content)
                self.assertEqual((code, result), (1, None))
                self.assertTrue(stderr.startswith("channel-newsroom:"))
                self.assertNotIn("Traceback", stderr)
                self.assertEqual(self._invoke("list"), (0, [], ""))

    def test_byte_size_limit_accepts_boundary_and_rejects_larger_input(self):
        valid = '[{"title":"Café bulletin","body":"Local news."}]'.encode("utf-8")
        boundary = valid.ljust(1_000_000, b" ")
        self.assertEqual(len(self._accepted_ids(boundary)), 1)
        code, result, stderr = self._ingest(boundary + b" ")
        self.assertEqual((code, result), (1, None))
        self.assertIn("at most 1 MB", stderr)
        self.assertEqual(len(self._invoke("list")[1]), 1)

    def test_dtd_and_entity_declarations_are_rejected(self):
        rss = _RSS.split("\n", 1)[1]
        for declaration in (
            '<!DOCTYPE rss SYSTEM "https://example.invalid/network.dtd">',
            '<!DOCTYPE rss [<!ENTITY draft "fictional content">]>',
        ):
            with self.subTest(declaration=declaration):
                code, result, stderr = self._ingest(declaration + "\n" + rss)
                self.assertEqual((code, result), (1, None))
                self.assertIn("DTD or entity declarations", stderr)
                self.assertEqual(self._invoke("list"), (0, [], ""))


if __name__ == "__main__":
    unittest.main()
