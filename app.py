"""Run: python app.py. Local-only educational HTTP server."""
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
import json
from demo import Library, DemoError
from dsa import benchmark

ROOT=Path(__file__).resolve().parent/'static'
class Handler(BaseHTTPRequestHandler):
    def send_data(self, status, data, mime):
        self.send_response(status); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(data))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(data)
    def reply(self,status,payload): self.send_data(status,json.dumps(payload).encode(),'application/json; charset=utf-8')
    def do_GET(self):
        if self.path=='/api/state': return self.reply(200,self.server.library.snapshot())
        paths={'/':('index.html','text/html; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8'),'/demo.js':('demo.js','text/javascript; charset=utf-8')}
        if self.path not in paths: return self.reply(404,{'error':'Page not found.'})
        name,mime=paths[self.path]; self.send_data(200,(ROOT/name).read_bytes(),mime)
    def do_POST(self):
        if self.path!='/api/action': return self.reply(404,{'error':'Page not found.'})
        if self.headers.get_content_type()!='application/json': return self.reply(415,{'error':'JSON required.'})
        origin=self.headers.get('Origin')
        if origin and origin not in ('http://'+self.headers.get('Host',''),): return self.reply(403,{'error':'Cross-origin requests are blocked.'})
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=8192: raise ValueError()
            d=json.loads(self.rfile.read(n)); assert isinstance(d,dict)
            lib=self.server.library; action=d.get('action'); result=None
            if action=='request': r=lib.request(d.get('student'),d.get('service')); message=f'Enqueue: request {r.id} added to rear.'
            elif action=='serve': s=lib.serve(d.get('service')); message=f'Dequeue: request {s.request_id} served first; resource {s.resource_id} allocated; session inserted at head.'
            elif action=='finish': s=lib.finish(int(d['id'])); message=f'Linked List delete: session {s.id} completed; resource released.'
            elif action=='add': r=lib.add(d.get('id'),d.get('name'),d.get('service')); message=f'BST insert: resource {r.id}; Stack push: addition.'
            elif action=='delete': r=lib.delete(int(d['id'])); message=f'BST delete: resource {r.id}; Stack push: deletion.'
            elif action=='undo': a=lib.undo(); message=f'Stack pop: latest {a.kind} of resource {a.resource.id} reversed.'
            elif action=='search': result=lib.search(int(d['id'])); message='BST search: '+('resource found.' if result['resource'] else 'resource not found.')
            elif action=='benchmark': result=benchmark(int(d['n'])); message='Benchmark executed on identical synthetic keys.'
            elif action=='reset': self.server.library=Library(); lib=self.server.library; message='Demo reset to original sample inventory.'
            else: raise DemoError('Unknown operation.')
            self.reply(200,{'message':message,'result':result,'state':lib.snapshot()})
        except DemoError as e: self.reply(400,{'error':str(e)})
        except (ValueError,TypeError,KeyError,AssertionError): self.reply(400,{'error':'Invalid input. Check the fields and try again.'})

def make_server(port=8000):
    server=HTTPServer(('127.0.0.1',port),Handler); server.library=Library(); return server
if __name__=='__main__':
    with make_server() as server:
        print('LibConnect demo: http://127.0.0.1:8000 (Ctrl+C to stop)',flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
