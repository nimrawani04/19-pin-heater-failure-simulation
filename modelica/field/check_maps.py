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

    import base64
    url=pathlib.Path('PinMaps.html').resolve().as_uri()
    original=tab['context']
    context=next((t['context'] for t in tabs if t['url']==url),None) or call('browsingContext.create',type='tab')['context']
    call('browsingContext.navigate',context=context,url=url,wait='complete')
    tab=dict(context=context)
    for n in [1,12,5]:
        js(f"document.getElementById('fail').value={n};draw()")
        time.sleep(.25)
        print(js('document.getElementById("detail").innerText'))
        pathlib.Path(f'map{n}.png').write_bytes(base64.b64decode(call('browsingContext.captureScreenshot',context=context,origin='document')['data']))
    call('browsingContext.activate',context=original)
finally:
    call('session.end')
