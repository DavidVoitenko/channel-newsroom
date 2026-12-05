import io
import unittest
from contextlib import redirect_stdout
from importlib.resources import files

from channel_newsroom.cli import main

LANGUAGES = "en ru uk es pt de fr it pl nl sv tr hi fil id".split()


class GuideTests(unittest.TestCase):
    def test_every_localized_guide_is_installed(self):
        guides = files("channel_newsroom.guides")
        self.assertEqual(
            {guide.stem for guide in guides.iterdir() if guide.name.endswith(".txt")},
            set(LANGUAGES),
        )
        for language in LANGUAGES:
            with (
                self.subTest(language=language),
                redirect_stdout(io.StringIO()) as output,
            ):
                self.assertEqual(main(["guide", language]), 0)
                self.assertIn("channel-newsroom demo --open", output.getvalue())

    def test_every_locale_is_selectable_in_the_installed_panel(self):
        html = (
            files("channel_newsroom.static")
            .joinpath("panel.html")
            .read_text(encoding="utf-8")
        )
        script = (
            files("channel_newsroom.static")
            .joinpath("labels.js")
            .read_text(encoding="utf-8")
        )
        for language in LANGUAGES:
            with self.subTest(language=language):
                self.assertIn(f'<option value="{language}" lang="{language}">', html)
                self.assertRegex(script, rf'(?m)^  "?{language}"?: \{{')
