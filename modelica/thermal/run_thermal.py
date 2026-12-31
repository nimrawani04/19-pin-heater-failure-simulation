import sys,json,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
import websocket
w=websocket.create_connection('ws://127.0.0.1:45829/session',suppress_origin=True,timeout=15)
def call(m,**params):
    w.send(json.dumps(dict(id=1,method=m,params=params)))
    r=json.loads(w.recv())
    if 'result' not in r: raise ValueError(r)
    return r['result']
call('session.new',capabilities={})
try:
    tabs=call('browsingContext.getTree')['contexts']
    print([t['url'][:100] for t in tabs])
    tab=next(t for t in tabs if t['url'].startswith('https://playground.openmodelica.org/1.28/simulator/'))
    def js(expr):
        r=call('script.evaluate',target={'context':tab['context']},expression=expr,awaitPromise=True)
        if r['type']=='exception':raise ValueError(r['exceptionDetails']['text'])
        return r['result'].get('value')
    import time
    if 'refresh' in sys.argv:
        call('browsingContext.reload',context=tab['context'],wait='complete')
        time.sleep(4)
    if 'run' in sys.argv:
        src=json.dumps(pathlib.Path('NACIEthermal.mo').read_text())
        js("(()=>{let e=document.querySelector('#src');e.value="+src+";e.dispatchEvent(new Event('input',{bubbles:true}))})()")
        time.sleep(1)
        if 'NACIEthermal' not in js("document.body.innerText.slice(0,90)"):
            js("document.querySelector('#run').click()")
        time.sleep(3)
    print(js("document.body.innerText.slice(0,500)"))
    if 'save' in sys.argv and 'NACIEthermal' in js('document.body.innerText.slice(0,100)'):
        import base64
        pathlib.Path('NACIEthermal.png').write_bytes(base64.b64decode(call('browsingContext.captureScreenshot',context=tab['context'])['data']))
        print(js("document.querySelector('#downloadRes').title"))
        js("document.querySelector('#downloadRes').click()")
        time.sleep(1)
finally:
    call('session.end')

