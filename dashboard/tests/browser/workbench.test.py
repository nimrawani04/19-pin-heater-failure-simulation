"""Run with Python and Playwright Chromium to check the workbench layout."""
from pathlib import Path

from playwright.sync_api import sync_playwright


def select(page, phase):
    page.locator("#bar nav button").nth(phase).click()
    page.wait_for_selector(f'body[data-phase="{phase}"]')
    page.wait_for_function("!document.getAnimations().some(a => a.playState === 'running' && a.effect?.pseudoElement?.includes('view-transition'))")


def check_layout(page, width, height):
    page.set_viewport_size({"width": width, "height": height})
    page.evaluate("""() => {
        const box = selector => document.querySelector(selector).getBoundingClientRect()
        const center = '[data-pin="1"] [role="button"]'
        window.baseline = null
        window.measure = () => {
            const figure = box('#figure'), pin = box(center), desk = box('#desk')
            const geometry = [figure.width, figure.height, pin.x - figure.x,
                              pin.y - figure.y, pin.width].map(Math.round)
            const bottom = box('form.controls:not([hidden])').top
            if (!window.baseline) window.baseline = geometry
            return document.querySelector('#figure') === window.assembly &&
                figure.bottom < bottom && document.querySelector('#desk').scrollWidth <= desk.width + 1 &&
                geometry.every((v, i) => Math.abs(v - window.baseline[i]) <= 1)
        }
    }""")
    for phase in range(4):
        select(page, phase)
        assert page.input_value("#view") == "plan"
        assert page.evaluate("measure()"), (width, height, phase)
        tabs = ["#resultsBtn", "#setupBtn"] if phase < 2 else ["#data-tab", "#setup-tab"]
        if phase == 3:
            tabs[1:1] = ["#studies-tab", "#accuracy-tab"]
        for tab in tabs:
            page.locator(tab).click()
            assert page.evaluate("measure()"), (width, height, phase, tab)


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(5000)
    page.goto((Path(__file__).resolve().parents[2] / "workbench.html").as_uri())
    page.evaluate("window.assembly = document.querySelector('#figure')")
    for size in [(1366, 768), (1920, 1080), (1080, 720), (1024, 768),
                 (900, 704), (820, 720), (768, 768), (390, 844), (320, 700)]:
        check_layout(page, *size)
    page.set_viewport_size({"width": 1366, "height": 768})
    select(page, 0)
    page.locator('[data-pin="4"] [role="button"]').press("Enter")
    for phase in [1, 2, 3, 2, 1, 0]:
        select(page, phase)
        selector = "#count" if phase >= 2 else "#working"
        assert page.locator(selector).inner_text().startswith("17")
    assert not errors, errors
    browser.close()
    print("Workbench layout and pin selection checks passed.")

