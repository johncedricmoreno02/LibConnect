import json, threading, unittest, tempfile
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from app import make_server
class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.server=make_server(0, Path(self.tmp.name)/'test.db'); self.url=f'http://127.0.0.1:{self.server.server_port}'; self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start()
    def tearDown(self): self.server.shutdown(); self.server.server_close(); self.thread.join()
    def call(self,action,**kw):
        req=Request(self.url+'/api/action',json.dumps({'action':action,**kw}).encode(),{'Content-Type':'application/json'})
        with urlopen(req,timeout=3) as r: return json.load(r)
    def test_workflow(self):
        for path in ('/','/style.css','/demo.js','/api/state'):
            with urlopen(self.url+path,timeout=3) as r: self.assertEqual(r.status,200)
        self.call('request',student='Demo A',service='Laptop'); self.call('request',student='Demo B',service='Laptop'); r=self.call('serve',service='Laptop'); self.assertEqual(r['state']['sessions'][0]['student'],'Demo A'); self.call('finish',id=1)
        r=self.call('search',id=105); self.assertEqual(r['result']['path'],[104,106,105]); self.call('add',id=200,name='Demo spare',service='PC'); self.call('undo'); self.assertIsNone(self.call('search',id=200)['result']['resource']); self.assertEqual(self.call('benchmark',n=127)['result']['linked_comparisons'],127); self.assertEqual(len(self.call('reset')['state']['sessions']),0)
    def test_errors(self):
        for action,kw in [('serve',{'service':'CCL'}),('add',{'id':104,'name':'duplicate','service':'PC'}),('request',{'student':'','service':'Laptop'}),('search',{'id':'bad'})]:
            with self.assertRaises(HTTPError) as e: self.call(action,**kw)
            self.assertEqual(e.exception.code,400)
if __name__=='__main__': unittest.main()
