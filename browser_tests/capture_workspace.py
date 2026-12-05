"""Capture the README images from the real local workspace with fictional posts."""

import tempfile
import threading
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from channel_newsroom.panel import make_server
from channel_newsroom.store import Store
from test_workspace import open_workspace, select_queue


SAMPLES = {
    "en": (
        ("A trial bus route adds two stops",
         "The town will try two extra stops for three weeks. The draft timetable is open for feedback."),
        ("Maple Library opens on Saturdays",
         "Starting next month, the library will open Saturdays from 10:00 to 16:00.\nBring your library card to borrow books."),
    ),
    "ru": (
        ("На пробном автобусном маршруте добавят две остановки",
         "Город на три недели добавит две остановки. Проект расписания открыт для предложений."),
        ("Библиотека «Клён» откроется по субботам",
         "Со следующего месяца библиотека будет работать по субботам с 10:00 до 16:00.\nЧтобы взять книги, принесите читательский билет."),
    ),
    "uk": (
        ("На пробному автобусному маршруті додадуть дві зупинки",
         "Місто на три тижні додасть дві зупинки. До проєкту розкладу можна залишити пропозиції."),
        ("Бібліотека «Клен» відкриватиметься в суботу",
         "З наступного місяця бібліотека працюватиме в суботу з 10:00 до 16:00.\nЩоб узяти книжки, візьміть читацький квиток."),
    ),
}


def capture(browser, directory, language, samples):
    database = directory / f"workspace-{language}.sqlite3"
    with Store(database) as store:
        transit, library = samples
        store.add(transit[0], "https://example.org/transit", transit[1])
        approved = store.add(library[0], "https://example.org/library", library[1])
        store.review(approved["id"], "approve")
    with make_server(database, allow_exit=True) as server:
        worker = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
        worker.start()
        page = browser.new_page(viewport={"width": 1360, "height": 960}, device_scale_factor=1)
        try:
            open_workspace(page, server, language)
            select_queue(page, "work")
            expect(page.locator("#drafts > article")).to_have_count(2)
            expect(page.locator("html")).to_have_attribute("lang", language)
            suffix = "" if language == "en" else f"-{language}"
            destination = Path(__file__).resolve().parents[1] / "docs" / "images"
            destination.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=destination / f"workspace{suffix}.png", animations="disabled")
        finally:
            page.close()
            server.shutdown()
            worker.join()


def main():
    with tempfile.TemporaryDirectory() as directory, sync_playwright() as playwright:
        browser = playwright.webkit.launch()
        try:
            for language, samples in SAMPLES.items():
                capture(browser, Path(directory), language, samples)
        finally:
            browser.close()


if __name__ == "__main__":
    main()
