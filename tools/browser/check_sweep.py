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
cap=call('session.new',capabilities={})['capabilities'];assert cap['moz:profile'].endswith(r'\.reader\sweepfx')
try:
    def js(expr):
        r=call('script.evaluate',target={'context':tab['context']},expression=expr,awaitPromise=True)
        if r['type']=='exception':raise ValueError(r['exceptionDetails']['text'])
        return r['result'].get('value')
    import time

    import base64

    context=call('browsingContext.create',type='tab')['context']
    tab=dict(context=context)
    root=pathlib.Path(__file__).resolve().parents[2]/'nacie_python'

    root=root/'sweep_final'
    call('browsingContext.setViewport',context=context,viewport=dict(width=1520,height=1290),devicePixelRatio=1)
    for name in ['natural','forced','explorer']:
        call('browsingContext.navigate',context=context,url=(root/(name+'.html')).as_uri(),wait='complete')
        if name=='explorer':
            print(js('document.querySelectorAll("svg").length'))
            print(js('''(()=>{for(let i=0;i<20;i++){count.value=i;for(let j=0;j<3;j++){span.selectedIndex=j;draw();if(document.querySelector('section').innerHTML.includes("NaN"))throw Error("graph error")}}count.value=16;span.selectedIndex=0;draw();return get("note").innerText})()'''))
            js('count.value=5;draw()')
        time.sleep(.25)
        (root/(name+'.png')).write_bytes(base64.b64decode(call('browsingContext.captureScreenshot',context=context,origin='document')['data']))
finally:
    call('browser.close')
