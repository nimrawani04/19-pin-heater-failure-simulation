import sys,json,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[2]/'.browser'))
import websocket
w=websocket.create_connection('ws://127.0.0.1:45839/session',suppress_origin=True,timeout=15)
def call(m,**params):
    w.send(json.dumps(dict(id=1,method=m,params=params)))
    r=json.loads(w.recv())
    while r.get('type')=='event':
        pass
        r=json.loads(w.recv())
    if 'result' not in r: raise ValueError(r)
    return r['result']
cap=call('session.new',capabilities={})['capabilities'];assert cap['moz:profile'].endswith(r'\.reader\mo_sources')
try:
    tabs=call('browsingContext.getTree')['contexts']
    print([t['url'][:100] for t in tabs])
    url='https://playground.openmodelica.org/1.28/simulator/index.html?controlled=19'
    if 'new' in sys.argv:
        ctx=call('browsingContext.create',type='tab')['context']
        call('browsingContext.navigate',context=ctx,url=url,wait='complete')
    tab=next(t for t in call('browsingContext.getTree')['contexts'] if t['url']==url)
    def js(expr):
        r=call('script.evaluate',target={'context':tab['context']},expression=expr,awaitPromise=True)
        if r['type']=='exception':raise ValueError(r['exceptionDetails']['text'])
        return r['result'].get('value')
    import time
    if 'new' in sys.argv:time.sleep(5)
    if 'run' in sys.argv:call('session.subscribe',events=['log.entryAdded'],contexts=[tab['context']])
    if 'refresh' in sys.argv:
        call('browsingContext.reload',context=tab['context'],wait='complete')
        time.sleep(4)
    if 'run' in sys.argv:
        src=json.dumps((pathlib.Path(__file__).resolve().parents[2]/'hotspot_study'/'Controlled19.mo').read_text().replace('Boolean compensate=true','Boolean compensate=false') if 'fixed' in sys.argv else (pathlib.Path(__file__).resolve().parents[2]/'hotspot_study'/'Controlled19.mo').read_text())
        js("(()=>{let e=document.querySelector('#src');e.value="+src+";e.dispatchEvent(new Event('input',{bubbles:true}))})()")
        time.sleep(1)
        if js("document.querySelector('#run').innerText")=='Run':
            js("document.querySelector('#run').click()")
        time.sleep(5)
    print(js("document.body.innerText.slice(0,240)+document.body.innerText.slice(-470)"))
finally:
    if 'close' in sys.argv:call('browser.close')
    else:call('session.end')
