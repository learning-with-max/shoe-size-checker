"""Starts the practice store and the shoe size website together, and opens both in your browser.

Run: python start.py
"""
import sys
import threading
import webbrowser
from pathlib import Path

try:
    import requests  # only to see if it is there
except ModuleNotFoundError:
    python = "python" if sys.platform == "win32" else "python3"
    sys.exit(f"One package is missing. Type this, then try again:\n\n    {python} -m pip install requests\n")

sys.path.insert(0, str(Path(__file__).resolve().parent / "app"))
import server
import store

threading.Thread(target=store.serve, daemon=True).start()
website = server.ThreadingHTTPServer(("127.0.0.1", server.PORT), server.Handler)
print("The practice store:  http://localhost:8080")
print(f"The size website:    http://localhost:{server.PORT}")
print("Press Ctrl+C to stop both.")
webbrowser.open("http://localhost:8080")
webbrowser.open(f"http://localhost:{server.PORT}")
try:
    website.serve_forever()
except KeyboardInterrupt:
    pass
