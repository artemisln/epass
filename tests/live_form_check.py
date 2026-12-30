"""Fill the real form with made-up data and check that only the ID and tax number stay empty.

Nothing is submitted: every POST to the site is blocked. Needs Playwright and Google Chrome.
Run it by hand when the form may have changed: python3 tests/live_form_check.py
"""
import asyncio
import json
import sys
import tempfile
from pathlib import Path

from playwright.async_api import async_playwright

URL = "https://www.naodos.gr/diodia-e-pass/diodia_eisodou/thelo-na-gino-sindromitis/"
JS = (Path(__file__).parents[1] / "skills/apply/scripts/fill_form.js").read_text()
DATA = dict(
    firstName="ΜΑΡΙΑ", lastName="ΔΟΚΙΜΗ", fatherName="ΓΕΩΡΓΙΟΣ",
    company="ΔΟΚΙΜΗ ΑΕ", representative="ΜΑΡΙΑ ΔΟΚΙΜΗ", contact="ΜΑΡΙΑ ΔΟΚΙΜΗ",
    job="Ιδιωτικός υπάλληλος", region="Νομός Αττικής", city="Δήμος Αθηναίων", zip="10431",
    street="ΔΟΚΙΜΗΣ", number="1", phone="2100000000", mobile="6900000000",
    email="test@example.com", plate="ΑΒΕ1234", category=2,
)
FORMS = {
    "private": ("idiotes", 9, (78, 103, 82)),
    "freelancer": ("epagelmaties", 10, (31, 52, 45, 49)),
    "company": ("etaireies", 11, (32, 53, 46, 52)),
}


async def guard(route):
    req = route.request
    if req.method != "POST" or "naodos.gr" not in req.url:
        return await route.continue_()
    if "gf_page" in req.url:  # pretend the upload worked
        reply = {"status": "ok", "data": {"temp_filename": "x.pdf", "uploaded_filename": "dummy.pdf"}}
        return await route.fulfill(status=200, content_type="application/json", body=json.dumps(reply))
    await route.abort()


async def check(browser, kind, delivery, dummy):
    tab, form, files = FORMS[kind]
    context = await browser.new_context(locale="el-GR")
    page = await context.new_page()
    await page.route("**/*", guard)
    await page.goto(URL, wait_until="load", timeout=40000)
    await page.evaluate("document.getElementById('iagree').click()")
    await page.evaluate(f"document.querySelector('[data-target={tab}]').click()")
    call = json.dumps({**DATA, "type": kind, "delivery": delivery})
    filled = await page.evaluate(f"{JS}\n;epassFill({call})")
    for n in files:
        await page.set_input_files(f"#field_{form}_{n} input[type=file]", dummy)
    await page.wait_for_timeout(1500)
    status = await page.evaluate(f"epassStatus('{kind}')")
    await context.close()

    bad = [line for line in filled.splitlines() if not line.endswith(": ok")]
    empty = status.split("Still empty:\n")[1].split("\nFiles:")[0].splitlines()
    attached = status.split("Files:\n")[1].count("dummy.pdf") >= len(files)
    expected = 3 if delivery == "boxnow" else 2
    ok = not bad and len(empty) == expected and "ΑΦΜ*" in empty and attached
    print(f"{'PASS' if ok else 'FAIL'}  {kind}, {delivery}")
    if not ok:
        print("\n".join(bad), status, sep="\n")
    return ok


async def main():
    with tempfile.TemporaryDirectory() as tmp:
        dummy = Path(tmp) / "dummy.pdf"
        dummy.write_bytes(b"%PDF-1.4 test")
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(channel="chrome")
            jobs = [(k, "courier") for k in FORMS] + [("private", "boxnow")]
            results = await asyncio.gather(*(check(browser, k, d, dummy) for k, d in jobs))
            await browser.close()
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
