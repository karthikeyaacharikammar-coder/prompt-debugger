"""
run_app.py
Launches the Streamlit server and opens the app directly in Google Chrome,
regardless of what the OS default browser is set to.

Usage:
    python run_app.py

This starts `streamlit run app.py` as a subprocess, waits for the local
server to come up, then opens it in Chrome. If Chrome isn't found on this
machine, it falls back to the system default browser (same as plain
`streamlit run app.py` would do) and prints a note explaining why.
"""

from __future__ import annotations

import subprocess
import sys
import time
import webbrowser

HOST = "localhost"
PORT = 8501
URL = f"http://{HOST}:{PORT}"

# Common Chrome registrations across platforms/installs. webbrowser.get()
# takes the first one it can actually find.
CHROME_CANDIDATES = [
    "google-chrome",
    "google-chrome-stable",
    "chrome",
    "chromium",
    "chromium-browser",
    "windows-default",  # not chrome, but lets Windows users still get a browser
]


def _get_chrome():
    for name in CHROME_CANDIDATES[:-1]:  # skip the windows-default fallback here
        try:
            return webbrowser.get(name)
        except webbrowser.Error:
            continue
    return None


def _wait_for_server(url: str, timeout: float = 20.0) -> bool:
    import urllib.request
    import urllib.error

    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(url, timeout=1)
            return True
        except (urllib.error.URLError, ConnectionError, OSError):
            time.sleep(0.4)
    return False


def main() -> None:
    print(f"Starting Streamlit server on {URL} ...")
    process = subprocess.Popen(
        [
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.headless", "true",  # we handle browser-opening ourselves
            "--server.port", str(PORT),
        ]
    )

    try:
        if _wait_for_server(URL):
            chrome = _get_chrome()
            if chrome:
                print("Opening in Google Chrome...")
                chrome.open(URL)
            else:
                print(
                    "Google Chrome was not found registered on this system — "
                    "opening in your default browser instead. "
                    "Install Chrome or ensure it's on PATH to force Chrome specifically."
                )
                webbrowser.open(URL)
        else:
            print("Server didn't come up in time — open http://localhost:8501 manually.")

        process.wait()
    except KeyboardInterrupt:
        process.terminate()


if __name__ == "__main__":
    main()
