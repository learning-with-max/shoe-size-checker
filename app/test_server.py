"""Tests with made-up answers. requests.get is replaced in every test, so the store is never asked.

Run: python app/test_server.py
"""
import threading
import unittest
from unittest.mock import patch
from urllib.request import urlopen

import requests

import server

SHOES = ["shoe-a", "shoe-b", "shoe-c"]


def shoe(title, cents, **sizes):
    """A made-up store answer. Sizes are written s8=True, s8_5=False."""
    variants = [{"title": s[1:].replace("_", "."), "available": ok, "price": cents} for s, ok in sizes.items()]
    return 200, {"title": title, "variants": variants}


NORMAL = {
    "shoe-a": shoe("Shoe A", 6000, s7=True, s8=False),
    "shoe-b": shoe("Shoe <B>", 8450, s8=True, s8_5=True),
    "shoe-c": shoe("Shoe C", 9600, s8=True),
}


class FakeStore:
    def __init__(self, answers):
        self.answers, self.asked = answers, []

    def get(self, url, timeout=None):
        handle = url.rsplit("/", 1)[1].removesuffix(".js")
        self.asked.append(handle)
        answer = self.answers[handle]
        if isinstance(answer, Exception):
            raise answer
        status, data = answer

        class Reply:
            status_code = status

            def json(self):
                return data

        return Reply()


class WebsiteTest(unittest.TestCase):
    def open(self, address, answers=NORMAL, shoes=SHOES):
        """Open a page of the running website, with a made-up store behind it."""
        self.store = FakeStore(answers)
        website = server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        threading.Thread(target=website.serve_forever, daemon=True).start()
        try:
            with (
                patch("requests.get", self.store.get),
                patch("server.read_shoes", lambda: shoes),
                patch("server.Handler.log_message"),
                patch("builtins.print"),
            ):
                return urlopen(f"http://127.0.0.1:{website.server_port}{address}", timeout=10).read().decode()
        finally:
            website.shutdown()
            website.server_close()

    def test_first_page_asks_the_store_nothing(self):
        page = self.open("/")
        self.assertIn("Your shoe size", page)
        self.assertEqual(self.store.asked, [])

    def test_shows_only_shoes_in_stock(self):
        page = self.open("/?size=8")
        self.assertEqual(self.store.asked, SHOES)  # every shoe once, in order
        self.assertIn("2 shoes you can buy in size 8", page)
        self.assertIn("Checked 3 shoes.", page)
        self.assertNotIn("Shoe A", page)
        self.assertIn("Shoe &lt;B&gt;", page)
        self.assertIn("$84.50", page)
        self.assertIn('href="http://localhost:8080/products/shoe-c"', page)
        self.assertNotIn("didn't answer", page)

    def test_nothing_in_stock(self):
        page = self.open("/?size=12")
        self.assertIn("Nothing to buy in size 12 right now", page)
        self.assertIn("Checked 3 shoes.", page)
        self.assertNotIn("<article>", page)

    def test_not_a_size(self):
        for typed in ("", "+", "big", "0", "8.3", "-8", "%3Cscript%3E"):
            with self.subTest(typed):
                page = self.open(f"/?size={typed}")
                self.assertIn("Please type a shoe size.", page)
                self.assertNotIn('value="<script>', page)
                self.assertEqual(self.store.asked, [])

    def test_other_ways_to_write_a_size(self):
        for typed, size in {"+8+": "8", "8.0": "8", "08": "8", "8,5": "8.5", "8.5": "8.5", "10": "10"}.items():
            with self.subTest(typed):
                self.assertIn(f"in size {size}", self.open(f"/?size={typed}"))

    def test_store_does_not_answer(self):
        for problem in (requests.ConnectionError(), requests.Timeout(), (503, None)):
            with self.subTest(problem):
                page = self.open("/?size=8", dict.fromkeys(SHOES, problem))
                self.assertIn("The store didn't answer.", page)
                self.assertIn("couldn't check any", page)
                self.assertNotIn("Nothing to buy", page)

    def test_store_answers_for_some_shoes(self):
        page = self.open("/?size=8", NORMAL | {"shoe-b": requests.Timeout()})
        self.assertEqual(self.store.asked, SHOES)
        self.assertIn("1 shoe you can buy in size 8", page)
        self.assertIn("Checked 2 of 3 shoes.", page)
        self.assertIn("The store didn't answer for 1 shoe.", page)

    def test_strange_answer_counts_as_no_answer(self):
        page = self.open("/?size=8", NORMAL | {"shoe-b": (200, {})})
        self.assertIn("Checked 2 of 3 shoes.", page)

    def test_empty_shoe_list(self):
        self.assertIn("There are no shoes in shoes.txt.", self.open("/?size=8", shoes=[]))


if __name__ == "__main__":
    unittest.main()
