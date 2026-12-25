# Synthetic regression test: no real site, network account or database.
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import threading

class FixtureHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"ok": true}')

def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), FixtureHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with TemporaryDirectory() as tmp:
            suite = Path(tmp) / "smoke.robot"
            suite.write_text(f"""*** Settings ***
Library    Collections
Library    RequestsLibrary
*** Test Cases ***
Synthetic library smoke
    ${{items}}=    Create List    1    2    3
    Length Should Be    ${{items}}    3
    ${{res}}=    GET    http://127.0.0.1:{server.server_port}/fixture
    Should Be Equal As Integers    ${{res.status_code}}    200
    Should Be True    ${{res.json()}}[ok]
""", encoding="utf-8")
            subprocess.run([sys.executable, "-m", "robot", "--outputdir", tmp, str(suite)], check=True)
    finally:
        server.shutdown()
        server.server_close()

if __name__ == "__main__":
    main()
