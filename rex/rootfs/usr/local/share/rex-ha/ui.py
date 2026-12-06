# The setup page, shown inside Home Assistant (sidebar entry "Rex").
import json, os, subprocess, sys, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HEADERS = {"Authorization": "Bearer " + os.environ["SUPERVISOR_TOKEN"], "Content-Type": "application/json"}
PAGE = open("/usr/local/share/rex-ha/setup.html", "rb").read()
BIN = "/data/home/.local/bin/"
# Token to the result of its test request: "testing", "ok", or what went wrong.
tests = {}


def supervisor(path, data=None):
    body = None if data is None else json.dumps(data).encode()
    request = urllib.request.Request("http://supervisor" + path, body, HEADERS)
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)["data"]


def rex(*command):
    out = subprocess.run(("rex",) + command + ("--json",), capture_output=True, text=True).stdout
    return json.loads(out or "{}")


def test_token(token):
    # One small request shows whether Claude accepts the token.
    try:
        done = subprocess.run(
            ["claude", "-p", "--model", "haiku", "--strict-mcp-config", "Reply with the word OK"],
            env={**os.environ, "CLAUDE_CODE_OAUTH_TOKEN": token},
            capture_output=True, text=True, timeout=90)
        tests[token] = "ok" if done.returncode == 0 else (done.stdout + done.stderr).strip()[-300:]
    except subprocess.TimeoutExpired:
        tests[token] = "No answer within 90 seconds."


def read(path):
    return open(path).read() if os.path.exists(path) else ""


def status():
    info = supervisor("/addons/self/info")
    token = info["options"].get("claude_token") or ""
    installed = os.path.exists(BIN + "claude")
    if token and installed and token not in tests:
        tests[token] = "testing"
        threading.Thread(target=test_token, args=(token,), daemon=True).start()
    server = rex("server", "status")
    tailscale = server.get("tailscale") or {}
    address = (tailscale.get("https") or {}).get("url", "")
    devices = [c["principal"] for c in rex("client", "ls").get("clients", [])
               if c["principal"]["kind"] in ("tailscale", "paired_device")]
    return {
        "claude_version": os.path.basename(os.path.realpath(BIN + "claude")) if installed else "",
        "tools_installed": os.path.exists(BIN + "ha-mcp"),
        "claude_token": bool(token),
        "claude_token_at": int(read("/data/rex-ha/claude_token_at") or 0),
        "claude_test": tests.get(token, ""),
        "tailscale": tailscale.get("state", "starting"),
        "tailscale_error": tailscale.get("error", ""),
        "account": (tailscale.get("account") or {}).get("login_name", ""),
        "tailnet": tailscale.get("tailnet_name", ""),
        "auth_url": tailscale.get("auth_url", ""),
        "hostname": info["options"]["tailscale_hostname"],
        "address": address,
        "qr": subprocess.run(["qrencode", "-t", "SVG", "--svg-path", "-m", "1", "-o", "-", address],
                             capture_output=True, text=True).stdout if address else "",
        "devices": [d.get("node") or d.get("display") or "A device" for d in devices],
        "app_version": info["version"],
        "rex_version": server.get("rex_version", ""),
        "sessions": server.get("session_count", 0),
        "protected": info["protected"],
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
        body = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode().strip()
        if self.client_address[0] != "172.30.32.2":
            self.reply(403, b"{}")
        elif self.path.endswith("/retest"):
            tests.clear()
            self.reply(200, b"{}")
        elif not body.startswith("sk-ant-oat"):
            self.reply(400, b"{}")
        else:
            save_token(body)
            self.reply(200, b"{}")

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("172.30.32.1", int(sys.argv[1])), Handler).serve_forever()
