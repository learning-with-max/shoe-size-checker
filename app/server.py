"""Type a shoe size, see which shoes in shoes.txt you can buy.

Run:  python app/server.py
Open: http://localhost:8000
"""
import re
import sys
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

import requests

APP = Path(__file__).resolve().parent
LESSON = APP.parent
sys.path.insert(0, str(LESSON))
from check_size import check_size

PORT = 8000
STORE = "http://localhost:8080/products/"
PAGE = (APP / "page.html").read_text(encoding="utf-8")


def read_shoes():
    return (LESSON / "shoes.txt").read_text(encoding="utf-8").split()


def clean_size(text):
    """Write a size the way the store does ("8", "8.5"), or return None if it isn't a size."""
    match = re.fullmatch(r"0*([1-9][0-9]?)(?:[.,]([05]))?", text.strip())
    if not match:
        return None
    return match[1] + (".5" if match[2] == "5" else "")


def check_all(size):
    """Check every shoe, one after another. Return the ones to buy, how many were checked, and how many got no answer."""
    found, checked, no_answer = [], 0, 0
    for handle in read_shoes():
        try:
            answer = check_size(handle, size)
        except (requests.RequestException, KeyError, TypeError) as problem:
            print(f"{handle}: {problem!r}")
            answer = None
        if answer is None:  # we couldn't find out, which is not the same as sold out
            no_answer += 1
            continue
        checked += 1
        available, name, price = answer
        if available:
            found.append((name, price, STORE + quote(handle)))
    return found, checked, no_answer


def shoes(count):
    return "1 shoe" if count == 1 else f"{count} shoes"


def note(kind, title, text=""):
    return f'<div class="note {kind}"><strong>{title}</strong>{f"<p>{text}</p>" if text else ""}</div>'


def show_results(size, found, checked, no_answer):
    total = checked + no_answer
    if total == 0:
        return note("warn", "There are no shoes in shoes.txt.")
    if checked == 0:
        return note("warn", "The store didn't answer.", f"I tried {shoes(total)} and couldn't check any of them. Please try again later.")

    if found:
        title = f"{shoes(len(found))} you can buy in size {size}"
    else:
        title = f"Nothing to buy in size {size} right now"
    count = f"Checked {shoes(total)}." if no_answer == 0 else f"Checked {checked} of {shoes(total)}."
    parts = [f'<h2>{title}</h2><p class="count">{count}</p>']
    if no_answer:
        parts.append(note("warn", f"The store didn't answer for {shoes(no_answer)}.", "They may still have your size."))
    for name, price, link in found:
        parts.append(
            f'<article><h3>{escape(name)}</h3><p class="price">${price:.2f}</p>'
            f'<a href="{escape(link)}" target="_blank" rel="noopener noreferrer">See it at the store</a></article>'
        )
    return "\n".join(parts)


def make_page(typed=None):
    """The whole page. typed is None before the first search."""
    results = ""
    if typed is not None:
        size = clean_size(typed)
        if size is None:
            results = note("warn", "Please type a shoe size.", "For example 8 or 8.5.")
        else:
            typed = size
            results = show_results(size, *check_all(size))
    blanks = {"SIZE": escape(typed or ""), "TOTAL": shoes(len(read_shoes())), "RESULTS": results}
    return re.sub(r"\{\{(\w+)\}\}", lambda blank: blanks[blank[1]], PAGE)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path != "/":  # for example the browser asking for an icon
            self.send_error(404)
            return
        typed = parse_qs(url.query, keep_blank_values=True).get("size", [None])[0]
        body = make_page(typed).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)  # only this computer can open it
    print(f"Open http://localhost:{PORT}  (press Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
