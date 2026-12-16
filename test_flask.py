import tempfile
import unittest
from pathlib import Path
from app import create_app


class FlaskTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'test.db'
        self.client = create_app(self.path).test_client()

    def test_restart(self):
        result = self.client.post('/api/action', json={'action':'request','student':'A','service':'CCL'})
        self.assertEqual(result.status_code, 200)
        client = create_app(self.path).test_client()
        self.assertEqual(client.get('/api/state').get_json()['queues']['CCL'][0]['student'], 'A')
        self.assertEqual(client.post('/api/action', json={'action':'serve','service':'CCL'}).status_code, 200)
        self.assertEqual(self.client.get('/api/state').get_json()['sessions'][0]['student'], 'A')

    def test_bad_requests(self):
        for body in ([], {'action': []}, {'action':'search','id':1.5}, {'action':'search','id':True}):
            self.assertEqual(self.client.post('/api/action', json=body).status_code, 400)
        self.assertEqual(self.client.post('/api/action', data='bad').status_code, 415)
        self.assertEqual(self.client.post('/api/action', data='{', content_type='application/json').status_code, 400)
        self.assertEqual(self.client.post('/api/action', json={'action':'reset'}, headers={'Origin':'https://example.com'}).status_code, 403)
        self.assertEqual(self.client.post('/api/action', json={'action':'request','student':'x'*9000}).status_code, 413)
        self.assertEqual(self.client.get('/api/state', headers={'Host':'example.com'}).status_code, 400)
        self.assertEqual(self.client.get('/unknown').status_code, 404)
        self.assertEqual(self.client.get('/api/action').status_code, 405)
