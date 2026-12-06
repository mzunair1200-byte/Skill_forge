"""Take screenshots of the running app with headless Microsoft Edge (no extra installs), for visual checks.

Needs: backend on 127.0.0.1:8001 (models ready) and frontend dev server on localhost:5173.
Usage (from skillforge-backend/):
    .\\.venv\\Scripts\\python.exe scripts\\screenshot_app.py --out E:\\sf_shots

What it does: creates a guest account through the API, uploads tests/fixtures/resumes/strong.pdf, then opens
the app in headless Edge logged in as that guest and saves PNGs of the given pages (light, dark, phone width).
The guest account is deleted at the end. Edge's temporary profile folder is created next to --out and removed.
"""

import argparse
import asyncio
import base64
import json
import shutil
import subprocess
import time
import urllib.request
import uuid
from pathlib import Path

import websockets

API = "http://127.0.0.1:8001/api"
APP = "http://localhost:5173"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PORT = 9333
ROOT = Path(__file__).resolve().parents[1]

JOB_POST = """Junior Data Analyst

We are a retail company in Karachi looking for a junior analyst.

Requirements:
- Strong SQL and Excel
- Experience building dashboards in Power BI or Tableau
- Basic statistics

Nice to have:
- Python (pandas)
- Experience with A/B testing
"""


def api(method, path, token=None, body=None, raw=None, ctype="application/json"):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(API + path, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", ctype)
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=120) as res:
        return json.loads(res.read() or b"null")


def wait_for_models(limit: float = 240) -> None:
    started = time.time()
    while time.time() - started < limit:
        try:
            if api("GET", "/health").get("models_status") == "ready":
                return
        except OSError:
            pass
        time.sleep(3)
    raise SystemExit("The backend's AI models are not ready; start the backend first.")


def make_guest(about: bool = False, resume: str = "strong.pdf") -> tuple[str, str]:
    """A fresh guest with the given sample resume analysed ("none" = no resume, for the first-visit pages)."""
    wait_for_models()
    g = api("POST", "/auth/guest", body={"remember_me": True})
    token, pid = g["token"], g["profile_id"]
    if resume == "none":
        return token, pid
    boundary = uuid.uuid4().hex
    pdf = (ROOT / "tests" / "fixtures" / "resumes" / resume).read_bytes()
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{resume}\"\r\n"
            "Content-Type: application/pdf\r\n\r\n").encode() + pdf + f"\r\n--{boundary}--\r\n".encode()
    api("POST", f"/profiles/{pid}/resume", token, raw=body, ctype=f"multipart/form-data; boundary={boundary}")
    api("POST", f"/profiles/{pid}/resume/analysis", token)
    if about:  # fill in "About you" so the interest factor is used
        api("PUT", f"/profiles/{pid}", token, body={
            "interests": ["AI products", "web apps"], "experience_level": "student",
            "preferred_industry": "education technology"})
    return token, pid


class Page:
    def __init__(self, ws):
        self.ws = ws
        self.n = 0

    async def send(self, method, **params):
        self.n += 1
        my_id = self.n
        await self.ws.send(json.dumps({"id": my_id, "method": method, "params": params}))
        while True:
            msg = json.loads(await self.ws.recv())
            if msg.get("id") == my_id:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    async def js(self, expression):
        res = await self.send("Runtime.evaluate", expression=expression, awaitPromise=True, returnByValue=True)
        return res.get("result", {}).get("value")

    async def goto(self, url, wait=5.0):
        # A fresh page load every time (via about:blank): changing only the #hash keeps the running app, which
        # would not pick up a new theme, and on a logged-out app would start a new guest before the reload.
        await self.send("Page.navigate", url="about:blank")
        await asyncio.sleep(0.3)
        await self.send("Page.navigate", url=url)
        await asyncio.sleep(wait)

    async def shot(self, path: Path, width: int):
        await self.send("Emulation.setDeviceMetricsOverride", width=width, height=900, deviceScaleFactor=1,
                        mobile=width < 600)
        await asyncio.sleep(0.8)
        height = await self.js("Math.ceil(document.documentElement.scrollHeight)")
        await self.send("Emulation.setDeviceMetricsOverride", width=width, height=min(int(height), 6000),
                        deviceScaleFactor=1, mobile=width < 600)
        await asyncio.sleep(1.2)
        data = await self.send("Page.captureScreenshot", format="png", captureBeyondViewport=True)
        path.write_bytes(base64.b64decode(data["data"]))
        print("saved", path)


# Phase F1: what a laptop at 100% zoom shows of the page (screen minus the browser's tab and address bars, ~110 px).
FOLD_SIZES = [(1366, 657), (1280, 610)]

LAYOUT_CHECK = """(() => {
  const nav = [...document.querySelectorAll('aside nav')].find(n => n.offsetParent !== null);
  return JSON.stringify({
    sidebarScrolls: nav ? nav.scrollHeight > nav.clientHeight + 1 : null,
    sidebarFits: (() => { const a = document.querySelector('aside > div'); return a ? a.scrollHeight <= innerHeight + 1 : null; })(),
    sideways: document.documentElement.scrollWidth > innerWidth + 1,
  });
})()"""


async def fold_shots(page: "Page", out: Path, pages: list[str]) -> int:
    """Viewport-only screenshots at laptop sizes (light + dark) and a layout check per page; returns the problem count."""
    problems = 0
    for theme in ("light", "dark"):
        await page.js(f"localStorage.setItem('skillforge_theme', '{theme}'); true")
        for name in pages:
            for width, height in FOLD_SIZES:
                await page.send("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=1, mobile=False)
                await page.goto(f"{APP}/#{name}", wait=7)
                data = await page.send("Page.captureScreenshot", format="png")
                path = out / f"{name}_{width}x{height}_{theme}.png"
                path.write_bytes(base64.b64decode(data["data"]))
                check = json.loads(await page.js(LAYOUT_CHECK))
                bad = check["sidebarScrolls"] or check["sidebarFits"] is False or check["sideways"]
                problems += bool(bad)
                print(("PROBLEM " if bad else "ok      ") + f"{path.name}  {check}")
    return problems


async def run(out: Path, pages: list[str], token: str, reduced: bool = False, fold: bool = False):
    with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json") as res:
        target = next(t for t in json.loads(res.read()) if t["type"] == "page")
    async with websockets.connect(target["webSocketDebuggerUrl"], max_size=50_000_000) as ws:
        page = Page(ws)
        await page.send("Page.enable")
        if reduced:  # check that everything still shows when the user turns animations off
            await page.send("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
        await page.goto(APP + "/#landing", wait=3)
        # Warm-up: in dev mode the first chart load (Plotly, ~4 MB) takes a while; load it once before shooting.
        await page.js("import('/node_modules/.vite/deps/plotly__js-dist-min.js').catch(() => null).then(() => true)")
        await page.js(
            "localStorage.clear(); sessionStorage.clear();"
            f"localStorage.setItem('skillforge_auth_token_live', {json.dumps(token)});"
            "localStorage.setItem('skillforge_theme', 'light'); true"
        )
        if fold:
            problems = await fold_shots(page, out, pages)
            print(f"{problems} layout problem(s)")
            return
        for theme in ("light", "dark"):
            await page.js(f"localStorage.setItem('skillforge_theme', '{theme}'); true")
            for name in pages:
                await page.goto(f"{APP}/#{name}", wait=7)
                await page.shot(out / f"{name}_{theme}.png", 1366)
                if name == "resume" and theme == "light":
                    # "Complete your profile" (Phase F4b): career goal Data Scientist (later pages follow it), then Save
                    await page.js(
                        "(() => { const s = document.querySelector('#resume-career-goal'); if (!s) return false;"
                        " const set = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value').set;"
                        " set.call(s, 'role_data_scientist'); s.dispatchEvent(new Event('change', {bubbles: true}));"
                        " setTimeout(() => s.form.querySelector('button[type=submit]').click(), 200); return true; })()"
                    )
                    await asyncio.sleep(2)
                    await page.shot(out / "resume_goal_light.png", 1366)
                if name == "gaps" and theme == "light":
                    # paste a job post and check it
                    await page.js("[...document.querySelectorAll('button')].find(b => b.textContent.includes('Paste a job post')).click(); true")
                    await asyncio.sleep(0.5)
                    await page.js(
                        "(() => { const t = document.querySelector('#job-text');"
                        " const set = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set;"
                        f" set.call(t, {json.dumps(JOB_POST)}); t.dispatchEvent(new Event('input', {{bubbles: true}}));"
                        " const i = document.querySelector('#job-title');"
                        " const seti = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;"
                        " seti.call(i, 'Junior Data Analyst'); i.dispatchEvent(new Event('input', {bubbles: true})); return true; })()"
                    )
                    await asyncio.sleep(0.3)
                    await page.js("document.querySelector('form button[type=submit]').click(); true")
                    await asyncio.sleep(4)
                    await page.shot(out / "gaps_jobpost_light.png", 1366)
        await page.js("localStorage.setItem('skillforge_theme', 'light'); true")
        for name in pages:
            await page.goto(f"{APP}/#{name}", wait=6)
            await page.shot(out / f"{name}_phone.png", 390)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pages", default="gaps")
    parser.add_argument("--reduced", action="store_true", help="emulate prefers-reduced-motion: reduce")
    parser.add_argument("--about", action="store_true", help="also fill in interests, experience level and industry")
    parser.add_argument("--resume", default="strong.pdf",
                        help="sample resume from tests/fixtures/resumes (e.g. weak.pdf), or none")
    parser.add_argument("--fold", action="store_true",
                        help="only what a 1366x768 / 1280x720 laptop shows at 100%% zoom, plus a sidebar / overflow check")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    profile_dir = args.out.parent / (args.out.name + "_edge_profile")

    token, _ = make_guest(args.about, args.resume)
    edge = subprocess.Popen([EDGE, "--headless=new", f"--remote-debugging-port={PORT}", f"--user-data-dir={profile_dir}",
                             "--no-first-run", "--disable-extensions", "--window-size=1366,900", "about:blank"])
    try:
        for _ in range(40):  # Edge can take a while to open its DevTools port on a busy machine
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json", timeout=2).close()
                break
            except OSError:
                time.sleep(0.5)
        asyncio.run(run(args.out, args.pages.split(","), token, args.reduced, args.fold))
    finally:
        edge.terminate()
        edge.wait(timeout=10)
        api("DELETE", "/auth/account", token)
        time.sleep(1)
        shutil.rmtree(profile_dir, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
