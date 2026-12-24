"""Regression tests for run identity, sample inspection and offline exports."""
import csv
from pathlib import Path
from xml.etree import ElementTree as ET
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width":1366,"height":768}, reduced_motion="reduce")
    page.set_default_timeout(4000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type=="error" else None)
    page.goto((ROOT / "index.html").as_uri())

    def download(selector):
        with page.expect_download() as d:
            page.click(selector)
        return d.value.path()

    def data(section):
        page.click("#data-tab")
        page.click(f'[data-table="{section}"]')
        with download("#csv").open(encoding="utf-8-sig",newline="") as source:
            rows=list(csv.DictReader(source))
        page.click("#setup-tab")
        return rows

    def pin(i):
        page.locator(f'#bundle-svg [data-pin="{i}"] ellipse').last.click()

    assert page.locator("#setup-tab").bounding_box()["y"]==page.locator(".viewport-frame").bounding_box()["y"]
    assert not page.is_visible("#legend") and not page.locator("#setup-page .snapshot").count()
    page.hover("#chart-svg")
    assert page.is_visible("#legend")
    baseline=data("bundle")
    assert len(baseline)==101
    assert abs(float(baseline[-1]["rise_K"])-71.74745)<1e-5
    page.click("#data-tab")
    page.locator("#readings").evaluate("e=>e.scrollTo(180,300)")
    page.emulate_media(reduced_motion="no-preference")
    for frame,button,background in [("#run-folder","#data-wide","#figure"),("#viewport","#wide","#workspace")]:
        pane=page.locator(frame)
        original=pane.bounding_box()
        # Sample and reverse an opening transition without relying on frame rate.
        intermediate=page.evaluate("""([frame,button])=>{
          const el=document.querySelector(frame), toggle=document.querySelector(button);
          toggle.click();
          const motion=el.getAnimations()[0];
          motion.pause();
          motion.currentTime=100;
          const width=el.getBoundingClientRect().width;
          toggle.click();
          return [width,el.getBoundingClientRect().width]
        }""",[frame,button])
        assert original["width"]<intermediate[0]<1366 and abs(intermediate[0]-intermediate[1])<1
        page.wait_for_selector(frame+".maximized",state="detached")
        assert pane.bounding_box()==original
        page.click(button)
        page.wait_for_function("s=>!document.querySelector(s).getAnimations().length",arg=frame)
        assert pane.bounding_box()==dict(x=0,y=0,width=1366,height=768)
        assert page.locator(background).evaluate("e=>e.inert")
        page.keyboard.press("Escape")
        page.wait_for_selector(frame+".maximized",state="detached")
        assert pane.bounding_box()==original
        assert page.locator(button).evaluate("e=>e===document.activeElement")
        assert not page.locator(background).evaluate("e=>e.inert")
    assert page.locator("#readings").evaluate("e=>e.scrollTop===300 && e.scrollLeft===180")
    page.emulate_media(reduced_motion="reduce")
    page.set_viewport_size(dict(width=360,height=740))
    page.click('[data-table="rods"]')
    page.click("#data-wide")
    assert page.locator("#run-folder").bounding_box()==dict(x=0,y=0,width=360,height=740)
    assert page.locator("#run-folder").evaluate("e=>!e.getAnimations().length")
    page.select_option("#history-pin","3")
    page.click('[data-index="97"]')
    page.click("#data-wide")
    assert page.input_value("#history-pin")=="3" and page.input_value("#time")=="97"
    page.set_viewport_size(dict(width=1366,height=768))
    page.click("#setup-tab")
    pin(3)
    assert page.inner_text("#per")=="1.667"
    pin(5)
    assert page.inner_text("#per")=="1.765"
    page.fill("#duration","1.037")
    page.select_option("#coolant","1.31")
    assert page.input_value("#flow")=="1.31" and page.is_visible("#setup-page .pending")
    assert data("bundle")==baseline
    page.click("#run")
    assert not page.is_visible("#setup-page .pending")
    assert "3, 5" in page.text_content("#data .snapshot")
    assert "1.037 s"==page.inner_text("#clock")
    wet=data("bundle")
    assert len(wet)==12 and wet[-1]["time_s"]=="1.037"
    assert all(abs(float(r["residual_J"]))<1e-6 and r["off_ids"]=="3|5" for r in wet)
    assert abs(float(wet[-1]["rise_K"])-140.208755)<1e-5
    rods=data("rods")
    assert len(rods)==19*len(wet)
    assert float(rods[2]["to_coolant_W"])>1400 and rods[2]["electrical_W"]=="0"
    assert float(rods[-17]["stored_change_J"])<0
    page.locator("#setup-tab").press("ArrowRight")
    assert page.is_visible("#data") and not page.is_visible("#setup")
    page.select_option("#history-pin","3")
    page.locator("#time").press("Home")
    for _ in range(5):
        page.locator("#time").press("ArrowRight")
    assert page.inner_text("#clock")=="0.50 s"
    row=page.locator(".current td").all_text_contents()
    assert row[0]=="0.5" and row[1]=="3" and abs(float(row[3])-float(rods[5*19+2]["wall_C"]))<.0001
    page.click('[data-index="3"]')
    assert page.inner_text("#clock")=="0.30 s"
    page.locator("#data-tab").press("ArrowLeft")
    assert page.is_visible("#setup") and not page.is_visible("#data")
    assert page.inner_text("#clock")=="0.30 s"
    page.click("#filter summary")
    page.click("#only3")
    page.click("#filter summary")
    page.check('[aria-label="Plot pin 1"]')
    page.keyboard.press("Escape")
    page.hover("#chart-svg")
    assert page.inner_text("#count")=="17" and "Pin 3 · off" in page.inner_text("#legend")
    page.select_option("#plot-kind","both")
    assert page.locator("#chart-svg polyline").count()==4
    page.fill("#flow","0")
    chart=ET.parse(download("#svg-save")).getroot()
    assert len(chart.findall(".//{*}polyline"))==4 and not chart.findall(".//{*}image")
    labels=" ".join(chart.itertext())
    assert all(v in labels for v in ["Temperature (°C)","Time (s)","Pins off: 3, 5","1.31 kg/s","30 kW","Pin 3","Inlet","Outlet"])
    page.evaluate("window.print=()=>{window.called=true}")
    page.click("#print")
    assert page.evaluate("window.called")
    pdf=page.pdf(prefer_css_page_size=True)
    assert pdf.startswith(b"%PDF") and len(pdf)>5000
    assert page.locator("#print-figure svg").count()==1
    settings={r["parameter"]:r for r in data("settings")}
    assert settings["Nominal power"]["value"]=="30000"
    assert settings["Off pins"]["value"]=="3|5" and settings["Mass flow"]["value"]=="1.31"
    assert settings["Rod capacity"]["classification"]=="assumed" and settings["Run h"]["value"]=="13200"
    assert all(r["source"] for r in settings.values())
    page.click("#run")
    dry=data("bundle")
    assert all(not r["outlet_C"] and not r["inlet_C"] and not r["rise_K"] and r["coolant_W"]=="0" for r in dry)
    assert page.input_value("#plot-kind")=="wall"
    assert page.locator('#plot-kind option[value=coolant]').is_disabled()
    dry_pins=data("rods")
    assert dry_pins[-17]["wall_C"]=="25"
    assert abs(float(dry_pins[-19]["wall_C"])-(25+27000*1.037/(17*67)))<1e-9
    for field,value in [("flow","-1"),("flow",""),("duration","0"),("duration","")]:
        page.fill("#"+field,value)
        page.click("#run")
        assert page.is_visible("#invalid") and data("bundle")==dry
        page.fill("#"+field,"1")
    for flow,label in [("1","below natural"),("1.5","between natural and gas-assisted"),("3","above gas-assisted")]:
        page.fill("#flow",flow)
        assert label in page.inner_text("#flow-note")
        page.click("#run")
        assert ("Outside measured range" in page.text_content("#data .snapshot"))==(flow!="1.5")
    page.click("#reset-inputs")
    page.fill("#duration","21.025")
    page.click("#run")
    page.click("#data-tab")
    page.click("#earlier")
    assert page.inner_text("#clock")=="19.90 s"
    page.click("#later")
    assert page.inner_text("#clock")=="20.00 s"
    page.click("#setup-tab")
    page.click("#reset-inputs")
    for i in range(1,19):
        pin(i)
    assert page.inner_text("#per")=="30.000" and "12.35" in page.inner_text("#warning")
    page.click("#run")
    assert data("rods")[-1]["electrical_W"]=="30000"
    pin(19)
    page.click("#run")
    end=data("bundle")[-1]
    assert end["electrical_W"]=="0" and float(end["stored_change_J"])<0 and float(end["coolant_J"])>0
    page.click("#reset-inputs")
    for width in [320,360,390,414,540,768,851,900,1024,1366]:
        page.set_viewport_size({"width":width,"height":760})
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),width
        blocked=page.locator("#bundle-svg [role=button]").evaluate_all("""els=>els.filter(el=>{
          const b=el.getBoundingClientRect();
          return document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)!==el
        }).map(el=>el.getAttribute('aria-label'))""")
        assert not blocked,(width,blocked)
    assert not errors,errors
    print("Passed run snapshots, flow cases, traces, cursor, all CSVs, SVG, PDF, paging and pin access.")
    browser.close()
