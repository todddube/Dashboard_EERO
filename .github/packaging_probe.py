"""Temporary: features of the packaged backend that load code or data at run time."""
import http.server, json, os, subprocess, sys, tempfile, threading, time, urllib.request

got = []
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        got.append(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        self.send_response(200); self.end_headers(); self.wfile.write(b"{}")
    def log_message(self, *a): pass
srv = http.server.HTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()

with tempfile.TemporaryDirectory() as d:
    env = {**os.environ, "DATA_DIR": d, "EERO_DESKTOP_TOKEN": "t", "APPRISE_URLS": " ".join(f"{k}://127.0.0.1:{srv.server_port}/" for k in ("json", "xml", "form"))}
    log = open(os.path.join(d, "log.txt"), "w+")
    p = subprocess.Popen([*map(os.path.abspath, sys.argv[1:]), "--exit-on-stdin-close"], env=env, text=True,
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log)
    port = None
    for line in p.stdout:
        if line.startswith("EERO_DESKTOP_PORT="):
            port = int(line.split("=")[1]); break
    threading.Thread(target=lambda: [None for _ in p.stdout], daemon=True).start()
    def call(path, data=None):
        r = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data,
                                   headers={"X-Desktop-Token": "t", "Content-Type": "application/json"})
        with urllib.request.urlopen(r, timeout=90) as x:
            return x.read().decode()
    for _ in range(90):
        try: call("/api/health"); break
        except Exception: time.sleep(1)
    page, res = "", {}
    try:
        page = call("/")
        res = json.loads(call("/api/automations/notifications/test", b'{"language": "it"}'))
    except Exception as e:
        print("request failed:", repr(e))
    p.stdin.close(); p.wait(20)
    log.seek(0); text = log.read()
print("notification result:", res)
print("received:", len(got), got)
bad = [l for l in text.splitlines() if "Traceback" in l or "ModuleNotFound" in l or "No module" in l or "not installed" in l]
print("log problems:", bad); print(text[-6000:])
assert "<html" in page.lower() and res.get("apprise_sent") is True and len(got) == 3 and not bad
print("probe passed")
