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
    def js(expr):
        r=call('script.evaluate',target={'context':tab['context']},expression=expr,awaitPromise=True)
        if r['type']=='exception':raise ValueError(r['exceptionDetails']['text'])
        return r['result'].get('value')
    import time

    import base64

    context=call('browsingContext.create',type='tab')['context']
    tab=dict(context=context)
    root=pathlib.Path(__file__).resolve().parents[2]/'nacie_python'
    for name in ['results/viewer','loop_results/viewer','loop_results/graphs']:
        call('browsingContext.navigate',context=context,url=(root/(name+'.html')).as_uri(),wait='complete')
        if name.endswith('viewer'):
            print(js("document.getElementById('detail').innerText"))
            js("el('view').selectedIndex=1;fail.value=fail.max-1;draw()")
            print(js("document.querySelectorAll('ellipse').length"))
            js("fail.value=5;draw()")
        time.sleep(.2)
        print(js("document.querySelectorAll('svg').length"))
        if name!='results/viewer':
            (root/(name+'.png')).write_bytes(base64.b64decode(call('browsingContext.captureScreenshot',context=context,origin='document')['data']))
finally:
    call('session.end')
