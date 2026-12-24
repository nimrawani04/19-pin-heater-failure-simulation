"""Offline Pin 3 regression checks. Requires Playwright with Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from xml.etree import ElementTree
import csv

ROOT = Path(__file__).resolve().parents[1]

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width':1366,'height':768})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_default_timeout(3500)
    page.goto((ROOT / 'index.html').as_uri())
    assert page.get_attribute("#projection","aria-pressed")=="false"
    page.select_option("#view","iso")
    page.locator('#bundle-svg [data-pin="3"] ellipse').last.click()
    page.click("#run")
    def zoom(level):
        page.click(f'[data-zoom="{level}"]')
        assert page.input_value('#zoom') == str(level)
    def get(name):
        return page.locator('#pin-'+name)
    drawing=page.locator('.drawing')
    initial=drawing.bounding_box()
    zoom(3)
    assert page.locator('.zoom-copy').count()==1
    page.wait_for_selector('.zoom-copy',state='detached')
    assert drawing.bounding_box()==initial
    rod=get('rod')
    assert not rod.locator('text,[data-i]').count()
    for name in ['probes','view','home','info','wide']:
        assert page.locator('#'+name).is_visible()
    def wire():
        return rod.locator('#solo-wireFront path').first.get_attribute('d')
    def axis():
        return rod.locator('[data-pin="3"] > path').first.bounding_box()
    start=axis()
    initial_wire=wire()
    x=start['x']+start['width']/2
    y=start['y']+start['height']/2
    page.mouse.move(x,y)
    page.mouse.down(button="middle")
    page.mouse.move(x+110,y,steps=5)
    page.mouse.up(button="middle")
    assert wire()!=initial_wire
    assert all(abs(axis()[k]-start[k])<.1 for k in start)
    page.select_option('#view','iso')
    assert wire()==initial_wire
    get('width').click()
    assert 6 < axis()['width']/start['width'] <= 10
    get('width').click()
    for preset in ['front','plan','iso']:
        page.select_option('#view',preset)
        assert 'NaN' not in rod.inner_html()
        zoom(2)
        zoom(3)
        assert page.input_value('#view')==preset
    page.wait_for_selector('.zoom-copy',state='detached')
    assert "Pin 3 · off" in page.text_content("#legend")
    assert "295.38" in page.text_content("#legend")
    page.click("#info")
    assert rod.locator("text").count()==3
    assert drawing.bounding_box()==initial
    page.click("#probes")
    assert rod.locator("ellipse[rx='4.5']").count()==3
    page.click("#probes")
    def save(selector):
        with page.expect_download() as download:
            page.click(selector)
        return download.value.path()
    assert "A · 38 mm" in rod.text_content()
    ElementTree.parse(save("#drawing-save"))
    page.emulate_media(reduced_motion="reduce")
    page.click("#info")
    zoom(2)
    assert page.inner_text("#count")=="18"
    page.click("#reset-inputs")
    for w,h in [(1366,768),(1280,720),(1440,900),(1024,768),(390,844),(900,768),(1280,640)]:
        page.set_viewport_size(dict(width=w,height=h))
        for level in [2,3,1,0]:
            zoom(level)
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(level,w)
            if w>850:
                assert page.evaluate("document.documentElement.scrollHeight<=innerHeight"),(level,w,h)
    zoom(3)
    assert "Pin 3 · on" in page.text_content("#legend")
    page.goto((ROOT / "pin.html").as_uri())
    page.wait_for_selector("#pin-rod")
    assert page.input_value("#zoom")=="3" and page.is_visible("#setup")
    # Historical Test 1 retains the separate ideal electrical demo.
    page.goto((ROOT / "Test 1.html").as_uri())
    zoom(3)
    def readings():
        return [get(k).inner_text().split()[0] for k in "ABC"]
    assert readings()==["45.00"]*3
    for field,value,expected in [("voltage","40","30.00"),("current","20","45.00"),("power","0","25.00"),("power","800","35.00")]:
        get(field).fill(value)
        assert readings()==[expected]*3
    assert get("current").input_value().startswith("14.142")
    page.click("#export")
    data=list(csv.reader(save("[data-pin-save=profile]").open()))
    assert len(data)==102 and data[51]==["0.50","30.00","30.00","30.00"]
    page.click("#pin-switch button:last-child")
    assert page.locator("#pin-grid tbody tr").evaluate_all("rs=>rs.map(r=>Array.from(r.cells,c=>c.innerText))")==data[1:]
    page.click("#pin-switch button:first-child")
    zoom(2)
    page.click('#array [data-pin="3"]')
    page.click("#bundle-switch button:last-child")
    def bundle_rows():
        return page.locator("#bundle-grid tbody tr").evaluate_all("rs=>rs.map(r=>Array.from(r.cells,c=>c.innerText))")
    table=bundle_rows()
    assert len(table)==101 and len(table[0])==20 and table[100][3]=="25.00" and table[100][1]=="45.83"
    page.locator("#time").evaluate("e=>{e.value=50;e.dispatchEvent(new Event('input'))}")
    assert page.inner_text("#bundle-grid .current td:first-child")=="0.50"
    page.click("#export")
    assert list(csv.reader(save("[data-save=temperatures]").open()))[1:]==table
    page.select_option("#preset","none")
    assert all(v=="25.00" for r in bundle_rows() for v in r[1:])
    page.click("#bundle-switch button:first-child")
    assert page.is_visible("#chart-svg")
    page.select_option("#preset","all")
    zoom(3)
    assert readings()==["35.00"]*3
    page.click("#reset-all")
    assert readings()==["45.00"]*3
    assert not errors,errors
    print("Passed Pin 3 rotation, linked results, mobile widths, drawing export and legacy electrical checks.")
    browser.close()
