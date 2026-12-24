"""Test 1 layout and integration tests. Requires Playwright with Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    p=browser.new_page(viewport=dict(width=1366,height=768))
    errors=[]
    p.on("pageerror", lambda error: errors.append(str(error)))
    p.set_default_timeout(4000)
    p.goto((ROOT / "Test 1.html").as_uri())
    assert p.inner_text("#view option:checked")=="Perspective 1"
    assert p.get_attribute("#projection","aria-pressed")=="true"
    p.click('#array [data-pin="4"]')
    assert p.inner_text("#count")=="18"
    plot=p.locator("#chart-svg")
    height=plot.bounding_box()["height"]
    p.click("#settings-title button")
    assert plot.bounding_box()["height"]>height+100
    p.click("#settings-title button")
    bar=p.locator("#divider")
    width=plot.bounding_box()["width"]
    bar.press("ArrowLeft")
    assert plot.bounding_box()["width"]>width
    bar.dblclick()
    assert abs(plot.bounding_box()["width"]-width)<1
    p.click("#bundle-switch button:last-child")
    assert p.locator("#bundle-grid tbody tr").count()==101
    p.click("#export")
    with p.expect_download() as download:
        p.click("[data-save=temperatures]")
    assert len(download.value.path().read_text().splitlines())==102
    p.click('[data-zoom="3"]')
    p.wait_for_timeout(200)
    assert p.locator(".zoom-copy").count()==1
    p.wait_for_selector(".zoom-copy",state="detached")
    p.fill("#pin-power","800")
    assert p.inner_text("#pin-A")=="35.00 °C"
    p.emulate_media(reduced_motion="reduce")
    p.click('[data-zoom="2"]')
    assert p.inner_text("#count")=="18" and p.is_visible("#bundle-grid")
    p.click("#bundle-switch button:first-child")
    for w,h in [(1366,768),(1024,768),(1280,720),(940,640),(390,844),(320,720)]:
        p.set_viewport_size(dict(width=w,height=h))
        for level in [2,3]:
            p.click(f'[data-zoom="{level}"]')
            p.wait_for_timeout(80)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),w
            assert p.locator(".panel").evaluate("e=>e.scrollWidth<=e.clientWidth+1"),w
            if w>920:
                assert p.locator(".panel").evaluate("e=>e.scrollHeight<=e.clientHeight+1"),(w,h,level)
    assert not errors,errors
    browser.close()
    print("Passed Test 1 layout, resizing, model transitions, settings and CSV export.")
