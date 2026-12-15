from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from html import escape
import subprocess

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            fortune = subprocess.run(
                ["fortune"],
                capture_output=True,
                text=True,
                check=True,
                timeout=5
            )

            cow = subprocess.run(
                ["cowsay"],
                input=fortune.stdout,
                capture_output=True,
                text=True,
                check=True,
                timeout=5
            )

            body = ("<pre>" + escape(cow.stdout) + "</pre>").encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        except (OSError, subprocess.SubprocessError) as error:
            print(f"Application error: {error}", flush=True)
            self.send_error(500, "Could not generate a fortune")

if __name__ == "__main__":
    print("Wisecow listening on port 4499", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 4499), Handler).serve_forever()
