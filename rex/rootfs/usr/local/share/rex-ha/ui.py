# The setup page, shown inside Home Assistant (sidebar entry "Rex").
import json, os, subprocess, sys, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HEADERS = {"Authorization": "Bearer " + os.environ["SUPERVISOR_TOKEN"], "Content-Type": "application/json"}
PAGE = open("/usr/local/share/rex-ha/setup.html", "rb").read()


def supervisor(path, data=None):
    body = None if data is None else json.dumps(data).encode()
    request = urllib.request.Request("http://supervisor" + path, body, HEADERS)
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)["data"]


def run(*command):
    return subprocess.run(command, capture_output=True, text=True).stdout


def status():
    tailscale = json.loads(run("rex", "server", "status", "--json") or "{}").get("tailscale") or {}
    address = (tailscale.get("https") or {}).get("url", "")
    options = supervisor("/addons/self/info")["options"]
    return {
        "claude_installed": os.path.exists("/data/home/.local/bin/claude"),
        "claude_token": bool(options.get("claude_token")),
        "tailscale": tailscale.get("state", "starting"),
        "auth_url": tailscale.get("auth_url", ""),
        "hostname": options["tailscale_hostname"],
        "address": address,
        "qr": run("qrencode", "-t", "SVG", "--svg-path", "-m", "1", "-o", "-", address) if address else "",
    }


def save_token(token):
    options = supervisor("/addons/self/info")["options"]
    options["claude_token"] = token
    supervisor("/addons/self/options", {"options": options})
    # New terminals read this file, so the token works at once.
    with open("/run/rex-ha/claude-token", "w") as f:
        f.write(token)


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body, kind="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        # Home Assistant reaches the page through the Supervisor, and only it may.
        if self.client_address[0] != "172.30.32.2":
            self.reply(403, b"{}")
        elif self.path.endswith("/status"):
            self.reply(200, json.dumps(status()).encode())
        else:
            self.reply(200, PAGE, "text/html; charset=utf-8")

    def do_POST(self):
        token = self.rfile.read(int(self.headers["Content-Length"])).decode().strip()
        if self.client_address[0] != "172.30.32.2":
            self.reply(403, b"{}")
        elif not token.startswith("sk-ant-oat"):
            self.reply(400, b"{}")
        else:
            save_token(token)
            self.reply(200, b"{}")

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("172.30.32.1", int(sys.argv[1])), Handler).serve_forever()
