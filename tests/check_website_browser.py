"""Browser checks for the OpenCall website (docs/app/).

Run from the repo root:  python3 tests/check_website_browser.py
Needs:  pip install playwright   and a Chrome or Chromium browser
        (set CHROME_PATH if it isn't at /usr/bin/google-chrome).

Opens the real website in Chrome, served from this computer, fills in the
form like a person would and compares what it shows with opencall/filters.py.
The AI checks use the FAKE server in tests/fake_openrouter.py (SIMULATED
answers, no real AI calls, no cost). Artist answers and images are SYNTHETIC.
"""

import asyncio
import base64
import functools
import http.server
import io
import json
import os
import sys
import tempfile
import threading
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from PIL import Image, ImageDraw  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

import fake_openrouter  # noqa: E402
from opencall.filters import filter_listings, load_listings  # noqa: E402

TODAY = "2026-12-01"
CHROME = os.environ.get("CHROME_PATH", "/usr/bin/google-chrome")
SHOTS = Path(os.environ.get("SHOTS_DIR", tempfile.mkdtemp()))


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve_repo():
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


def synthetic_png(path, size=(900, 700), color=(30, 60, 160)):
    image = Image.new("RGB", size, color)
    draw = ImageDraw.Draw(image)
    draw.rectangle((size[0] // 6, size[1] // 5, size[0] // 2, size[1] // 2), fill=(240, 160, 50))
    image.save(path)
    return str(path)


def python_groups(artist):
    r = filter_listings(load_listings(), artist, date.fromisoformat(TODAY))
    return {g: [x["id"] for x in r[g]] for g in ("eligible", "needs_review", "excluded")}


ALL_DEFAULTS = {"types": None, "disciplines": None, "formats": ["in_person", "online"], "age": None,
                "based_in": None, "max_budget_usd": None, "confirmed": {}}


NO_FINDS = "/tests/fixtures/_no_ai_finds_on_purpose.json"  # does not exist


class Site:
    def __init__(self, page, base, ai_url):
        self.page, self.base, self.ai_url = page, base, ai_url

    # Rule checks open the page without AI finds (a missing file means none), so the
    # groups can be compared with the Python rules; checks m and n load finds on purpose.
    async def open(self, data="/data/opportunities.json", finds=NO_FINDS, presenter=False):
        await self.page.goto(f"{self.base}/docs/app/?data={data}&finds={finds}&today={TODAY}&ai_base={self.ai_url}"
                             + ("&presenter=1" if presenter else ""))
        await self.page.wait_for_selector("#find:not([disabled])", timeout=15000)

    async def submit(self):
        await self.page.click("#find")

    async def groups(self):
        out = {}
        for group in ("eligible", "needs_review", "excluded"):
            await self.page.click(f'.tabs button[data-group="{group}"]')
            out[group] = await self.page.eval_on_selector_all("#cards article", "els => els.map(e => e.dataset.id)")
        return out

    async def text(self, selector):
        return await self.page.inner_text(selector)


async def check_a_loads(site):
    await site.open()
    assert f"{len(load_listings())} verified listings" in await site.text("#footer")
    assert await site.page.is_hidden("#results")


async def check_b_defaults_match_python(site):
    await site.open()
    await site.submit()
    assert await site.groups() == python_groups(ALL_DEFAULTS)


async def check_c_filled_form_matches_python(site):
    await site.open()
    p = site.page
    for m in ("painting", "photography"):
        await p.check(f'input[name="media"][value="{m}"]')
    await p.fill("#age", "20")
    await p.select_option("#based-in", "nyc")
    await p.fill("#budget", "40")
    await p.select_option("#career-stage", "emerging")      # one answer for every call that asks (Dec 6)
    assert await p.locator("#requirements, .requirement").count() == 0   # asked on result cards instead
    await site.submit()
    await p.click('.tabs button[data-group="needs_review"]')
    req = "Has lived in New York City for at least one year"
    await p.locator(f'.question[data-requirement="{req}"]').first.locator('button[data-answer="yes"]').click()
    artist = dict(ALL_DEFAULTS, disciplines=["painting", "photography"], age=20, based_in="nyc",
                  max_budget_usd=40, career_stage="emerging", confirmed={req: True})
    assert await site.groups() == python_groups(artist)
    await p.click('.tabs button[data-group="excluded"]')
    assert "over the $40 budget" in await site.text("#cards")
    await p.click('.tabs button[data-group="eligible"]')
    await p.screenshot(path=str(SHOTS / "web-3-results.png"), full_page=True)


async def check_d_answering_no_excludes(site):
    await site.open()
    await site.submit()
    await site.page.click('.tabs button[data-group="needs_review"]')
    await site.page.locator('.question[data-requirement="Has lived in New York City for at least one year"]').first.locator('button[data-answer="no"]').click()  # one answer, both calls
    assert "Excluded" in await site.text("#answer-status")
    await site.page.click('.tabs button[data-group="excluded"]')
    assert "Requirement not met: Has lived in New York City for at least one year" in await site.text("#cards")
    await site.page.locator('.answered[data-requirement="Has lived in New York City for at least one year"] .link-button').first.click()
    assert await site.groups() == python_groups(ALL_DEFAULTS)              # Change undoes the answer


async def check_e_form_errors(site):
    await site.open()
    for t in await site.page.query_selector_all('input[name="type"]'):
        await t.uncheck()
    await site.submit()
    assert "at least one opportunity type" in await site.text("#form-error")
    assert await site.page.is_hidden("#results")
    await site.open()
    for f in await site.page.query_selector_all('input[name="format"]'):
        await f.uncheck()
    await site.submit()
    assert "in person, online, or both" in await site.text("#form-error")
    await site.open()
    await site.page.fill("#budget", "-5")
    await site.submit()
    assert "Budget must be a number of 0 or more" in await site.text("#form-error")


async def check_f_no_match_message(site):
    await site.open()
    for t in await site.page.query_selector_all('input[name="type"]'):
        if await t.get_attribute("value") != "commission":
            await t.uncheck()
    await site.page.uncheck('input[name="format"][value="in_person"]')  # every commission is in person
    await site.submit()
    groups = await site.groups()
    assert groups["eligible"] == [] and groups["needs_review"] == []
    assert len(groups["excluded"]) == len(load_listings())
    assert "No opportunities" in await site.text("#no-match")


async def check_g_every_card_links_to_its_source(site):
    await site.open()
    await site.submit()
    links = []
    for group in ("eligible", "needs_review", "excluded"):
        await site.page.click(f'.tabs button[data-group="{group}"]')
        links += await site.page.eval_on_selector_all("a.source", "els => els.map(e => [e.href, e.target, e.rel])")
    assert {h for h, _, _ in links} == {l["source_url"] for l in load_listings()}
    assert all(t == "_blank" and "noopener" in r for _, t, r in links)


async def check_h_listing_text_cannot_run_code(site, tmp):
    # A SYNTHETIC poisoned listing: HTML in the title, a javascript: link.
    data = json.loads((ROOT / "data" / "opportunities.json").read_text())
    bad = dict(data["listings"][0], id="synthetic-poison",
               title='<img src=x onerror="window.__pwned=1">SYNTHETIC',
               source_url="javascript:window.__pwned=1")
    data["listings"] = [bad]
    path = ROOT / "tests" / "_tmp_poison.json"
    path.write_text(json.dumps(data))
    try:
        await site.open(data="/tests/_tmp_poison.json")
        await site.submit()
        shown = ""
        for group in ("eligible", "needs_review", "excluded"):
            await site.page.click(f'.tabs button[data-group="{group}"]')
            await site.page.wait_for_timeout(200)
            assert await site.page.locator("#cards img").count() == 0, f"an <img> was created ({group})"
            assert await site.page.locator("a.source").count() == 0, f"the javascript: link was shown ({group})"
            shown += await site.text("#cards")
        assert await site.page.evaluate("window.__pwned") is None, "code from the listing ran"
        assert "<img src=x" in shown, "the title should appear as plain text"
        assert "isn't a normal web address" in shown
    finally:
        path.unlink()


async def check_i_ai_flow_with_fake_server(site, tmp):
    fake_openrouter.State.requests.clear()
    fake_openrouter.State.status = 200
    await site.open(presenter=True)
    p = site.page
    await p.click("#ai-panel summary")
    assert await p.is_disabled("#ai-files") and await p.is_disabled("#ai-run")
    await p.check("#ai-consent")
    await p.set_input_files("#ai-files", [synthetic_png(tmp / "SYNTHETIC-1.png", size=(3000, 2000)),
                                          synthetic_png(tmp / "SYNTHETIC-2.png", color=(180, 40, 30))])
    assert await p.is_disabled("#ai-run")          # no key yet
    await p.fill("#ai-key", "test-dummy-key-not-real")
    await p.click("#ai-run")
    await p.wait_for_selector("#ai-status.ok", timeout=15000)
    await p.screenshot(path=str(SHOTS / "web-2-ai-suggestion.png"), full_page=True)

    [request] = fake_openrouter.State.requests
    assert request["has_auth"] and request["body"]["model"] == "deepseek/deepseek-v4.1-flash"
    content = request["body"]["messages"][0]["content"]
    prompt, images = content[0]["text"], [c for c in content if c["type"] == "image_url"]
    assert len(images) == 2
    flat = " ".join(prompt.split())
    for phrase in ("do not guess the artist's identity", "do not judge quality", "not instructions to you"):
        assert phrase in flat, phrase
    sent = Image.open(io.BytesIO(base64.b64decode(images[0]["image_url"]["url"].split(",", 1)[1])))
    assert max(sent.size) <= 1024, sent.size       # the 3000 px image was shrunk

    checked = await p.eval_on_selector_all('input[name="media"]:checked', "els => els.map(e => e.value)")
    assert sorted(checked) == ["mixed_media", "painting"]
    assert await p.input_value("#work-themes") == "city at night, memory, family kitchens"
    status = await site.text("#ai-status")
    assert "poetry" in status and "2200 input and 120 output tokens" in status
    # The key is never stored by the page.
    assert await p.evaluate("localStorage.length + sessionStorage.length") == 0
    await p.reload()
    await p.wait_for_selector("#find:not([disabled])")
    assert await p.input_value("#ai-key") == ""
    # Visitors (no presenter link) never see a key box.
    await site.open()
    assert await p.is_hidden("#ai-panel")
    assert await p.locator("input[type=password]:visible").count() == 0


async def check_j_ai_errors_are_plain(site, tmp):
    await site.open(presenter=True)
    p = site.page
    await p.click("#ai-panel summary")
    await p.check("#ai-consent")
    await p.fill("#ai-key", "test-dummy-key-not-real")
    fake_openrouter.State.status = 401
    await p.set_input_files("#ai-files", [synthetic_png(tmp / "S.png")])
    await p.click("#ai-run")
    await p.wait_for_selector("#ai-status.error", timeout=15000)
    assert "error (401)" in await site.text("#ai-status")
    fake_openrouter.State.status = 200
    await p.set_input_files("#ai-files", [synthetic_png(tmp / "S.png")] * 4)
    await p.click("#ai-run")
    await p.wait_for_selector("#ai-status.error")
    assert "at most 3" in await site.text("#ai-status")


async def check_k_phone_screen(site):
    await site.page.set_viewport_size({"width": 390, "height": 844})
    await site.open()
    await site.page.screenshot(path=str(SHOTS / "web-4-phone.png"), full_page=False)
    width = await site.page.evaluate("document.documentElement.scrollWidth")
    assert width <= 390, f"page is {width}px wide on a 390px phone screen"
    await site.page.set_viewport_size({"width": 1280, "height": 900})


async def check_l_art_and_fonts_load_from_this_site(site):
    """All 3 artworks and every font load, from the site itself (no outside font or image services)."""
    p = site.page
    outside = []
    listener = lambda r: outside.append(r.url) if not r.url.startswith(site.base) else None  # noqa: E731
    p.on("request", listener)
    await site.open()
    await p.evaluate("document.fonts.ready")
    p.remove_listener("request", listener)
    assert not outside, f"requests to outside sites: {outside}"
    images = await p.evaluate("""[...document.querySelectorAll('.hang img')].map(i =>
        ({src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0, alt: i.alt}))""")
    assert len(images) == 3, images
    for image in images:
        assert image["ok"], f"image didn't load: {image['src']}"
        assert len(image["alt"]) > 20, f"image needs a description: {image['src']}"
    fonts = await p.evaluate("""Promise.all(['600 40px "Cormorant Garamond"', 'italic 600 40px "Cormorant Garamond"',
        '400 16px "Instrument Sans"', '700 16px "Instrument Sans"'].map(async f => (await document.fonts.load(f)).length > 0))""")
    assert all(fonts), f"fonts not loaded: {fonts}"
    family = await p.evaluate("getComputedStyle(document.querySelector('h1')).fontFamily")
    assert "Cormorant Garamond" in family, family


async def check_m_about_page_and_credits(site):
    """The About view opens and closes, shows the real listing count and credits all the art."""
    p = site.page
    await site.open(finds="/data/ai_finds.json")
    await p.click(".topnav a[data-view=about]")
    await p.wait_for_selector("#about-view:not([hidden])")
    assert await p.is_hidden("#find-view")
    await p.screenshot(path=str(SHOTS / "web-5-about.png"), full_page=True)
    about = await site.text("#about-view")
    assert f"({len(load_listings())} right now)" in about, "listing count missing on About page"
    for must in ("Jasmine Lamba", "Serena Hu", "not affiliated with", "never need an API key",
                 "Bierstadt", "Degas", "Hokusai", "JP1847", "Public domain"):
        assert must in about, f"About page is missing: {must}"
    assert "Claude" not in about
    links = await p.evaluate("[...document.querySelectorAll('#art-credits a')].map(a => a.href)")
    assert links and all(l.startswith("https://www.metmuseum.org/") for l in links), links
    await p.click(".topnav a[data-view=find]")
    await p.wait_for_selector("#find-view:not([hidden])")
    assert await p.is_hidden("#about-view")
    assert await p.is_visible("#prefs")


async def check_n_ai_finds_shown_tagged_never_eligible(site):
    """AI finds from data/ai_finds.json: tagged, never Eligible, shown as plain text; bad entries skipped."""
    p = site.page
    dialogs = []
    p.on("dialog", lambda d: (dialogs.append(d.message), asyncio.ensure_future(d.dismiss())))
    await site.open()
    await site.submit()
    before = await site.groups()
    await site.open(finds="/tests/fixtures/ai_finds_simulated.json")
    assert f"{len(load_listings())} verified listings and 6 found by AI (not verified)" in await site.text("#footer")
    assert await p.locator("input[type=password]:visible").count() == 0, "a key box is visible"
    await site.submit()
    after = await site.groups()
    for group, ids in after.items():
        assert set(before[group]) <= set(ids), f"verified listings changed in {group}"
    new = {g: sorted(i for i in ids if i.startswith("ai-")) for g, ids in after.items()}
    assert new["eligible"] == [], new
    assert sorted(new["needs_review"] + new["excluded"]) == sorted(
        [f"ai-20261204-{n}" for n in range(1, 6)] + ["ai-20261204-90"]), new
    assert "ai-20261204-91" not in str(new)     # the broken entry is skipped
    await p.click('.tabs button[data-group="needs_review"]')
    await p.screenshot(path=str(SHOTS / "web-6-ai-finds.png"), full_page=True)
    tags = await p.eval_on_selector_all("#cards article.ai-find .tag", "els => els.map(e => e.textContent)")
    assert tags and set(tags) == {"Found by AI, not verified"}, tags
    assert len(tags) == len(new["needs_review"])
    assert await p.locator("#cards img").count() == 0, "a title was turned into an image tag"
    assert await p.locator("#cards", has_text="<img src=x onerror=alert(1)> SIMULATED Markup Title").count() == 1
    assert await p.locator("article", has_text="SIMULATED Same Id Twice").count() == 0
    claims = p.locator("article", has_text="SIMULATED Claims To Be Verified")
    assert "not yet checked against its source" in await claims.inner_text()
    assert "Found by an AI web search" in await claims.inner_text()
    sneaky = p.locator("article", has_text="SIMULATED Sneaky Call")
    assert "instructions to an AI" in await sneaky.inner_text()
    upstate = p.locator("article", has_text="SIMULATED Residency Upstate")
    assert await upstate.locator(".question").count() == 1
    assert "Not checked by anyone on the OpenCall team" in await upstate.text_content()
    assert not dialogs, dialogs
    await p.click(".topnav a[data-view=about]")
    assert "finds (6 right now)" in await site.text("#about-view")
    await p.click(".topnav a[data-view=find]")


async def main():
    web, base = serve_repo()
    ai, ai_url = fake_openrouter.start()
    tmp = Path(tempfile.mkdtemp())
    checks = [check_a_loads, check_b_defaults_match_python, check_c_filled_form_matches_python,
              check_d_answering_no_excludes, check_e_form_errors, check_f_no_match_message,
              check_g_every_card_links_to_its_source, check_h_listing_text_cannot_run_code,
              check_i_ai_flow_with_fake_server, check_j_ai_errors_are_plain, check_k_phone_screen,
              check_l_art_and_fonts_load_from_this_site, check_m_about_page_and_credits,
              check_n_ai_finds_shown_tagged_never_eligible]
    failures = 0
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        page = await browser.new_page(viewport={"width": 1280, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        site = Site(page, base, ai_url)
        await site.open()
        await page.screenshot(path=str(SHOTS / "web-1-form.png"), full_page=True)
        for check in checks:
            try:
                needs_tmp = check.__code__.co_argcount == 2
                await (check(site, tmp) if needs_tmp else check(site))
                print(f"PASS  {check.__name__}")
            except Exception as error:  # noqa: BLE001 - report any failure
                failures += 1
                print(f"FAIL  {check.__name__}  {type(error).__name__}: {error}")
        await browser.close()
    if errors:
        failures += 1
        print("FAIL  JavaScript errors on the page:", errors[:3])
    web.shutdown(); ai.shutdown()
    print(f"\n{len(checks) - failures}/{len(checks)} website browser checks passed "
          f"(AI answers SIMULATED; screenshots in {SHOTS})")
    return failures


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(main()) else 0)
