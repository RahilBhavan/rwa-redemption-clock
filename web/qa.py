from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from functools import partial
import os, subprocess
from pathlib import Path

with ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory="site")) as httpd:
    Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        subprocess.run(
            ["node", str(Path(__file__).with_suffix(".cjs"))],
            env={**os.environ, "QA_ORIGIN": f"http://127.0.0.1:{httpd.server_port}/"},
            check=True,
        )
    finally:
        httpd.shutdown()
