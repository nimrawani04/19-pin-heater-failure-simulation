"""Optional Chromium regression checks. Run with Python and Playwright installed."""
from pathlib import Path
from xml.etree import ElementTree as ET

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1366, "height": 768}, has_touch=True)
    page.set_default_timeout(3500)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.goto((ROOT / "index.html").as_uri())
    assert page.get_attribute("#projection","aria-pressed")=="false"
    assert page.input_value("#view")=="plan"
    assert not page.locator("#array").count()
    page.emulate_media(reduced_motion="reduce")
    svg = page.locator("#bundle-svg")
    mouse = page.mouse

    def center(item):
        box = item.bounding_box()
        return (box["x"] + box["width"]/2, box["y"] + box["height"]/2)

    def cap(pin):
        return center(svg.locator(f'[data-pin="{pin}"] ellipse').last)

    def drag(start, dx, dy, button="middle"):
        x, y = start
        mouse.move(x, y)
        mouse.down(button=button)
        mouse.move(x+dx, y+dy, steps=5)
        mouse.up(button=button)
        assert "dragging" not in (svg.get_attribute("class") or "")
        assert page.input_value("#view") == "rotate"

    def count():
        return int(page.inner_text("#count"))

    def save_svg():
        with page.expect_download() as file:
            page.click("#drawing-save")
        drawing = ET.parse(file.value.path()).getroot()
        assert all(ref in {node.get("id") for node in drawing.iter()}
                   for ref in (x.get("href")[1:] for x in drawing.iter()
                               if x.get("href", "").startswith("#")))
        return len(drawing.findall(".//{*}text"))

    assert page.inner_text("#view option:checked")=="Top view"
    assert not page.locator('#view [value="selection"],#pin-key').count()
    assert "30 kW" not in page.inner_text("#setup-page")
    mouse.click(*cap(3))
    assert svg.evaluate("s=>getComputedStyle(s).outlineStyle")=="none"
    mouse.click(*cap(3))

    def layout():
        return page.evaluate("""() => ['.viewport-frame','.drawing','#camera-tools','#info',
          '#navigation','#fit','#run-tabs','#plot-area','#time','#method'].map(s=>{
          const {x,y,width,height}=document.querySelector(s).getBoundingClientRect()
          return [x,y,width,height]
        })""")

    def check_guide():
        assert page.is_visible("#annotations") and page.inner_text("#guide-content").strip()
        assert page.evaluate("""()=>{
          const box=s=>document.querySelector(s).getBoundingClientRect();
          const note=box('#guide-content');
          return note.top>=box('.drawing').bottom && note.bottom<=box('#viewport').bottom &&
            note.left>=box('.lens').right && note.right<=box('#close-guide').left &&
            document.querySelector('#guide-content').scrollWidth<=note.width+1
        }"""), (w,level,page.inner_text("#guide-content"))

    for w,h in [(1366,768),(900,640),(390,844),(320,640)]:
        page.set_viewport_size(dict(width=w,height=h))
        for level in [2,1,3,0]:
            page.click(f'[data-zoom="{level}"]')
            before=layout()
            page.click("#info")
            assert layout()==before, (w,level,before,layout())
            check_guide()
            page.click("#wide")
            check_guide()
            page.keyboard.press("Escape")
            assert page.is_visible("#annotations") and layout()==before
            page.click("#close-guide")
            assert page.get_attribute("#info","aria-pressed")=="false"
            assert layout()==before
    page.set_viewport_size(dict(width=1366,height=768))
    page.click("#home")
    print("Verified top selection, pointer focus and fixed information geometry.")
    # Measure real intermediate geometry, independent of frame rate.
    page.click('[data-zoom="1"]')
    assert page.input_value("#view")=="iso"
    page.emulate_media(reduced_motion="no-preference")
    def widths(reverse=False):
        return page.evaluate("""async reverse=>{
          const button=document.getElementById("compact");
          const width=()=>document.querySelector('#bundle-svg [data-pin="1"] ellipse').getBoundingClientRect().width;
          const widths=[width()];
          button.click();
          const start=performance.now();
          while(performance.now()-start<900){
            await new Promise(requestAnimationFrame);
            widths.push(width());
            if(reverse && performance.now()-start>210){
              reverse=false;
              button.click();
            }
          }
          return widths;
        }""",reverse)
    opening=widths()
    closing=widths()
    assert len(set(opening))>=4 and opening==sorted(opening),opening
    assert len(set(closing))>=4 and closing==sorted(closing,reverse=True),closing
    assert closing[-1]==opening[0] and closing[0]==opening[-1]
    interrupted=widths(True)
    assert max(interrupted)>interrupted[0]==interrupted[-1]
    page.emulate_media(reduced_motion="reduce")
    page.click("#home")
    print("Verified animated FPS expansion, contraction and reversal.")
    page.select_option("#view","iso")
    mouse.click(*cap(3))
    def styles():
        return svg.evaluate("""s=>Array.from(s.querySelectorAll("[data-pin]"),g=>[
          g.dataset.pin, ...Array.from(g.querySelectorAll('ellipse'),el=>el.getAttribute('fill')),
          g.querySelector('ellipse').getBoundingClientRect().width])""")
    ortho=styles()
    page.click("#projection")
    projected=styles()
    for plain,angled in zip(ortho,projected):
        assert plain[:-1]==angled[:-1] and abs(plain[-1]/angled[-1]-1)<.03
    page.click("#home")
    mouse.click(*cap(3))
    assert svg.locator("[data-pin] text").all_text_contents()==list(map(str,[11,12,13,10,3,4,14,9,2,1,5,15,8,7,6,16,19,18,17]))
    for pin in range(1,20):
        mouse.click(*cap(pin))
        assert count()==19-pin, pin
    assert save_svg()==19 and page.is_visible("#warning")
    page.click("#reset-inputs")
    key=svg.get_by_role("button",name="Pin 3",exact=True)
    key.press("Space")
    assert count()==18 and key.get_attribute("aria-pressed")=="false"
    page.fill("#duration","2.375")
    page.select_option("#coolant","1.31")
    page.click("#projection")
    for level in [1,3,0]:
        page.click(f'[data-zoom="{level}"]')
        assert count()==18 and page.is_visible("#run")
    page.click("#zoom-in")
    page.click("#home")
    assert page.input_value("#zoom")=="2" and page.input_value("#view")=="plan"
    assert page.get_attribute("#projection","aria-pressed")=="false"
    assert page.inner_text("#fit")=="100%" and page.input_value("#duration")=="2.375"
    assert page.input_value("#flow")=="1.31" and count()==18
    key.press("Enter")
    assert count()==19
    page.click("#reset-inputs")
    assert page.input_value("#flow")=="2.56" and page.input_value("#duration")=="10"
    page.click("#nav-grid")
    assert page.is_visible("#grid-plane")
    page.click('#orientation button[title="+X view"]')
    page.click('#orientation button[title="+Z view"]')
    assert page.input_value("#view")=="plan"
    page.click('#orientation button[title="+X view"]')
    page.click("#home")
    assert page.input_value("#view")=="plan"
    assert not page.locator("#nav-camera,#nav-pan,#nav-zoom").count()
    page.click("#zoom-in")
    assert page.inner_text("#fit")=="135%"
    page.keyboard.down("Shift")
    x,y=center(svg)
    mouse.move(x,y)
    mouse.down(button="middle")
    mouse.move(x+35,y)
    mouse.up(button="middle")
    page.keyboard.up("Shift")
    assert svg.get_attribute("viewBox")==page.get_attribute("#grid-plane","viewBox")
    assert count()==19
    page.click("#home")
    page.click("#nav-grid")
    before=cap(18)
    page.click("#projection")
    assert all(abs(a-b)<.05 for a,b in zip(cap(18),before))
    assert page.get_attribute("#projection","aria-pressed")=="true"
    for level in [0,1,3,2]:
        page.click(f'[data-zoom="{level}"]')
        surface=page.locator("#pin-rod" if level==3 else "#bundle-svg")
        for preset in ["plan","front","iso"]:
            page.select_option("#view",preset)
            assert "NaN" not in surface.inner_html()
            assert "Infinity" not in page.locator("#grid-plane").inner_html()
    page.click("#projection")
    page.select_option("#view","plan")
    assert cap(18)==before
    page.click("#nav-grid")
    assert not page.is_visible("#grid-plane")
    print("Verified XYZ views, navigation tools and reference grid.")
    # Inspect rendered geometry, independently of the dimension captions.
    page.click('[data-zoom="1"]')
    page.select_option("#view","front")
    measurements=svg.evaluate("""svg=>{
        const at=id=>svg.querySelector('[data-pin="'+id+'"]');
        const pitch=at(5).getCTM().e-at(1).getCTM().e;
        const mm=pitch/8.4;
        const unit=at(1).getCTM().a/mm;
        const metal=at(1).querySelector('path').getBBox();
        const terminal=svg.querySelector('[data-terminal="1"] ellipse');
        return [metal.width*unit,metal.height*unit,
            (terminal.getCTM().f+terminal.cy.baseVal.value*terminal.getCTM().d-at(1).getCTM().f)/mm,
            +svg.querySelector('#wireFront path').getAttribute('stroke-width')*unit,
            (FPSDrawing.depth(38)-FPSDrawing.depth(300))*unit,
            FPSDrawing.depth(0)*unit];
    }""")
    for actual,expected in zip(measurements,[6.55,1330,2000,1.75,262,715]):
        assert abs(actual-expected)<.02, measurements
    page.select_option("#view","plan")
    flats=svg.evaluate("""svg=>{
        const inner=svg.querySelector('polygon');
        const pitch=svg.querySelector('[data-pin="5"]').getCTM().e-svg.querySelector('[data-pin="1"]').getCTM().e;
        return inner.getBBox().height*inner.getCTM().d*8.4/pitch;
    }""")
    assert abs(flats-39.34)<.01,flats
    page.click("#home")
    print("Verified true FPS length, inlet offset, section spacing, pin, wire and inner flats.")
    page.select_option("#view","iso")
    for level in [1,2,3,0]:
        page.click(f'[data-zoom="{level}"]')
        surface=page.locator("#pin-rod" if level==3 else "#bundle-svg")
        surface.hover()
        mouse.wheel(0,-120)
        page.wait_for_function("document.querySelector('#fit').textContent!=='100%'")
        assert page.input_value("#zoom")==str(level)
        for _ in range(10):
            surface.dispatch_event("wheel",{"deltaY":-300,"clientX":300,"clientY":300})
        assert page.inner_text("#fit")=="1200%"
        page.click("#fit")
        assert surface.get_attribute("viewBox")=="0 0 600 525"
        if level==1:
            assert not page.is_visible("#explode")
            old=cap(18)
            page.click("#compact")
            assert svg.get_attribute("data-compact")=="true" and cap(18)!=old
            assert svg.locator("#wireFront path").first.get_attribute("stroke")=="rgb(224,68,8)"
            assert not page.is_visible("#scale-caption")
            page.click("#compact")
            assert cap(18)==old
        if level in (0,2):
            def target():
                return cap(18) if level==2 else center(svg.locator("[data-open-fps] rect"))
            old=target()
            page.click("#explode")
            assert svg.get_attribute("data-exploded")=="true" and target()!=old
            assert count()==19 and not page.is_visible("#scale-caption")
            page.click("#explode")
            assert target()==old
    print("Verified wheel limits, model isolation and reassembly.")
    page.click('[data-zoom="2"]')
    for modifier in ["Shift","Control"]:
        x,y=center(svg)
        page.keyboard.down(modifier)
        mouse.move(x,y)
        mouse.down(button="middle")
        mouse.move(x+35,y-50,steps=4)
        mouse.up(button="middle")
        page.keyboard.up(modifier)
        box=list(map(float,svg.get_attribute("viewBox").split()))
        if modifier=="Shift":
            assert box[0]<0 and box[1]>0 and box[2]==600
        else:
            assert box[2]<600
        page.keyboard.press("Home")
        assert svg.get_attribute("viewBox")=="0 0 600 525"
    def iso():
        page.select_option("#view","iso")
    for zoom in [2, 1]:
        iso()
        page.click(f'[data-zoom="{zoom}"]')
        assert svg.locator("[data-pin]").count() == 19 and count() == 19
        assert not svg.locator("text").count()
        assert page.is_visible("#method")
        for button in ["middle"]:
            iso()
            x, y = cap(18)
            drag((x, y), 35, 0, button)
            # A 2 m FPS fits in the same plate as Detail. Measure the
            # displacement relative to the projected pin, including subpixels.
            cap_width = svg.locator('[data-pin="18"] ellipse').last.bounding_box()["width"]
            assert cap(18)[0] > x+.1*cap_width and count() == 19
            drag(center(svg), -35, 0, button)
            assert abs(cap(18)[0] - x) < 1 and count() == 19
            drag((x, y), 0, 35, button)
            assert cap(18)[1] > y and count() == 19
            drag(center(svg), 0, -35, button)
            assert abs(cap(18)[1] - y) < 1
        x, y = center(svg)
        drag((x-180, y), 490, 0)
        assert count() == 19
        iso()
        if zoom==1:
            page.select_option("#view","plan")
        mouse.click(*cap(18))
        assert count()==(18 if zoom==2 else 19)
        mouse.click(*cap(18))
        assert count()==19
        iso()
        # Drag from the hexagonal collar past the side view and back again.
        x, y = center(svg.locator("polygon").last)
        initial = cap(18)
        drag((x, y), 0, -150)
        assert cap(18)[1] > initial[1] and count() == 19
        drag(center(svg), 0, 150)
        assert abs(cap(18)[1] - initial[1]) < 1 and count() == 19
        assert save_svg() == 0
        page.click("#info")
        assert page.is_visible("#method") and svg.locator("text").count() > 0
        assert save_svg() > 0
        page.click("#wide")
        drag(center(svg), 50, -20)
        assert count() == 19
        page.click("#wide")
        iso()
        page.click("#info")
        print("Verified orbit, pin clicks, fullscreen, annotated and clean exports at scale", zoom)

    page.click("#probes")
    assert svg.locator("[data-tc]").count() == 67
    page.select_option("#sensor-id", "63")
    page.click("#info")
    svg.locator('[data-plane="B"] text').first.click()
    assert page.input_value("#zoom") == "2"
    assert svg.locator("[data-tc]").count() == 19
    page.select_option("#sensor-id", "60")
    assert page.input_value("#zoom") == "1"
    page.click("#probes")
    page.click('[data-zoom="0"]')
    assert svg.locator("[data-probe]").count() == 8
    # At edge-on the upper pipe has almost zero projected width.
    turn = svg.bounding_box()["height"] / .68
    drag(center(svg), turn*.2, 25)
    assert svg.locator('[data-probe="TP105"]').evaluate(
        "el => el.getBBox().y > 0 && el.getBBox().height < 200")
    iso()
    page.click("#info")
    assert not svg.locator("text").count()
    start = center(svg.locator("[data-open-fps] rect"))
    turn = svg.bounding_box()["height"] / .68
    drag(start, turn/2, 0)
    assert page.input_value("#zoom") == "0"
    assert center(svg.locator("[data-open-fps] rect"))[0] > center(svg)[0]
    drag(center(svg), -turn/2, 0)
    assert abs(center(svg.locator("[data-open-fps] rect"))[0] - start[0]) < 1
    svg.locator("[data-open-fps] rect").click()
    assert page.input_value("#zoom") == "1"
    page.click("#home")
    print("Verified sensor maps and loop rotation")
    for width in [320, 390, 768, 1024, 1440]:
        page.set_viewport_size({"width": width, "height": 840})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width

    page.set_viewport_size({"width": 390, "height": 844})
    cdp = page.context.new_cdp_session(page)
    x, y = cap(18)
    for kind, points in [("touchStart", [(x,y)]), ("touchMove", [(x+35,y)]), ("touchEnd", [])]:
        cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [dict(x=u,y=v) for u,v in points]})
    page.wait_for_function("document.getElementById('view').value === 'rotate'")
    assert cap(18)[0] > x and count() == 19
    page.touchscreen.tap(*cap(18))
    assert count() == 18
    assert not errors, errors
    print("Verified mobile widths, single-finger drag and tap")
    browser.close()
