import sys,json,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
import websocket
w=websocket.create_connection('ws://127.0.0.1:45829/session',suppress_origin=True,timeout=15)
def call(m,**params):
    w.send(json.dumps(dict(id=1,method=m,params=params)))
    r=json.loads(w.recv())
    while r.get('type')=='event':
        pass
        r=json.loads(w.recv())
    if 'result' not in r: raise ValueError(r)
    return r['result']
call('session.new',capabilities={})
try:
    tabs=call('browsingContext.getTree')['contexts']
    print([t['url'][:100] for t in tabs])
    url='https://playground.openmodelica.org/1.28/simulator/index.html?bundle=19'
    if 'new' in sys.argv:
        ctx=call('browsingContext.create',type='tab')['context']
        call('browsingContext.navigate',context=ctx,url=url,wait='complete')
    tab=next(t for t in call('browsingContext.getTree')['contexts'] if t['url']==url)
    def js(expr):
        r=call('script.evaluate',target={'context':tab['context']},expression=expr,awaitPromise=True)
        if r['type']=='exception':raise ValueError(r['exceptionDetails']['text'])
        return r['result'].get('value')
    import time
    if 'run' in sys.argv:call('session.subscribe',events=['log.entryAdded'],contexts=[tab['context']])
    if 'refresh' in sys.argv:
        call('browsingContext.reload',context=tab['context'],wait='complete')
        time.sleep(4)
    if 'run' in sys.argv:
        src=json.dumps(pathlib.Path('PinField.mo').read_text())
        js("(()=>{let e=document.querySelector('#src');e.value="+src+";e.dispatchEvent(new Event('input',{bubbles:true}))})()")
        time.sleep(1)
        if js("document.querySelector('#run').innerText")=='Run':
            js("document.querySelector('#run').click()")
        time.sleep(5)
    print(js("document.body.innerText.slice(0,190)"))
    if 'iso' in sys.argv:
        js("""(()=>{document.querySelector('button[title="Isometric"]').click();let x=document.querySelector('input.anim-seek');x.value=299;x.dispatchEvent(new Event('input',{bubbles:true}));})()""")
        time.sleep(1)
    if 'zoom' in sys.argv:
        call('input.performActions',context=tab['context'],actions=[dict(type='wheel',id='scroll',actions=[dict(type='scroll',x=881,y=210,deltaX=0,deltaY=-100,duration=50)])])
        time.sleep(.5)
    if 'shot' in sys.argv:
        print(js("Array.from(document.querySelectorAll('input[type=range]')).map(x=>[x.outerHTML.slice(0,250),x.value]).join('|')"))
        import base64
        pathlib.Path('field_screen.png').write_bytes(base64.b64decode(call('browsingContext.captureScreenshot',context=tab['context'])['data']))
        print(js("Array.from(document.querySelectorAll('button,canvas')).filter(x=>x.offsetWidth).map(x=>x.id+' '+x.title).join('|').slice(0,1100)"))
    if 'save'  in sys.argv and 'PinField' in js('document.body.innerText.slice(0,100)'):
        import base64
        pathlib.Path('PinField.png').write_bytes(base64.b64decode(call('browsingContext.captureScreenshot',context=tab['context'])['data']))
        print(js("document.querySelector('#downloadRes').title"))
        js("document.querySelector('#downloadRes').click()")
        time.sleep(1)
finally:
    call('session.end')


