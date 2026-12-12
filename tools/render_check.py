# -*- coding: utf-8 -*-
"""390px 모바일 화면 렌더 · 상호작용 검증 (Playwright)

    LD_LIBRARY_PATH=/workspace/lib/usr/lib/x86_64-linux-gnu python3 tools/render_check.py
"""
import functools
import http.server
import json
import pathlib
import socketserver
import threading

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
PORT = 8134
SHOTS = pathlib.Path("/workspace/projects/apppack-snacks/_screens/sns-debate-local")


class Server(socketserver.TCPServer):
    allow_reuse_address = True


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = Server(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def boxes(page):
    return page.evaluate("""() => {
      const r = {};
      const get = (sel) => { const el = document.querySelector(sel); if (!el) return null;
        const b = el.getBoundingClientRect(); return {x:b.x,y:b.y,w:b.width,h:b.height}; };
      ['#qtitle','#story','#sideA','#sideB','#tagA','#tagB','#takeA','#takeB','#tipBox','#prev','#next','.navbar','.card'].forEach(s => r[s]=get(s));
      r.scrollW = document.documentElement.scrollWidth;
      r.innerW = window.innerWidth;
      return r;
    }""")


def overlap(a, b):
    if not a or not b:
        return 0
    x = max(0, min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]))
    y = max(0, min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"]))
    return x * y


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    httpd, port = serve()
    ok = True
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append("console:" + m.text) if m.type == "error" else None)
        page.goto("http://127.0.0.1:%d/" % port, wait_until="networkidle")
        page.wait_for_timeout(500)

        total = page.evaluate("window.SNACK.items.length")
        print("items:", total)
        if total != 90:
            print("FAIL item count"); ok = False

        # 카드 렌더
        print("title:", page.locator("#qtitle").inner_text())
        print("counter:", page.locator("#counter").inner_text())
        b = boxes(page)
        print("scrollWidth/innerWidth:", b["scrollW"], b["innerW"])
        if b["scrollW"] > b["innerW"] + 1:
            print("FAIL horizontal overflow"); ok = False
        for a, c in [("#tagA", "#takeA"), ("#tagB", "#takeB"), ("#qtitle", "#story"), ("#story", "#sideA")]:
            ov = overlap(b[a], b[c])
            if ov > 1:
                print("FAIL overlap", a, c, ov); ok = False

        page.screenshot(path=str(SHOTS / "01-card.png"), full_page=True)

        # 투표
        page.locator("#voteA").click()
        page.locator("#voteB").click()
        page.wait_for_timeout(200)
        print("votes:", page.locator("#numA").inner_text(), page.locator("#numB").inner_text())
        if page.locator("#numA").inner_text() != "1":
            print("FAIL vote A"); ok = False
        key = page.evaluate("Object.keys(localStorage)")
        print("localStorage keys:", key)
        if not any(k.startswith("ap_sns_debate_") for k in key):
            print("FAIL storage key prefix"); ok = False

        # 다음 이동 5회
        for _ in range(5):
            page.locator("#next").click()
            page.wait_for_timeout(60)
        print("after next x5:", page.locator("#counter").inner_text())
        if page.locator("#counter").inner_text().split("/")[0].strip() != "6":
            print("FAIL next navigation"); ok = False
        page.screenshot(path=str(SHOTS / "02-next5.png"), full_page=True)

        # 이전
        page.locator("#prev").click()
        page.wait_for_timeout(60)
        print("after prev:", page.locator("#counter").inner_text())

        # 필터
        page.locator(".chip", has_text="인스타·SNS").click()
        page.wait_for_timeout(200)
        print("filter badge:", page.locator("#badge").inner_text(), page.locator("#counter").inner_text())
        page.screenshot(path=str(SHOTS / "03-filter-feed.png"), full_page=True)

        # 딥링크
        page.goto("http://127.0.0.1:%d/?q=feed-01" % port, wait_until="networkidle")
        page.wait_for_timeout(300)
        print("deeplink title:", page.locator("#qtitle").inner_text())
        if "맞팔" not in page.locator("#qtitle").inner_text():
            print("FAIL deeplink"); ok = False
        page.screenshot(path=str(SHOTS / "04-deeplink.png"), full_page=True)

        # 데스크톱
        page2 = browser.new_page(viewport={"width": 1280, "height": 900})
        page2.goto("http://127.0.0.1:%d/" % port, wait_until="networkidle")
        page2.wait_for_timeout(300)
        page2.screenshot(path=str(SHOTS / "05-desktop.png"), full_page=True)

        print("js errors:", [e for e in errors if "adsbygoogle" not in e and "fonts.g" not in e][:5])
        browser.close()
    httpd.shutdown()
    print("RESULT:", "PASS" if ok else "FAIL")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
