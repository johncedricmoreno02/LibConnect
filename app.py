"""Local Flask application. Run: python app.py."""
import os
import sqlite3
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from werkzeug.exceptions import HTTPException
from werkzeug.serving import make_server as wsgi_server
from database import Store
from demo import DemoError
from dsa import benchmark

ROOT = Path(__file__).resolve().parent
MUTATIONS = {'request', 'serve', 'finish', 'add', 'delete', 'undo', 'reset'}


def integer(value):
    if type(value) is int or isinstance(value, str):
        return int(value)
    raise ValueError('Integer required.')


def perform(lib, d):
    action = d.get('action')
    result = None
    if action == 'request':
        r = lib.request(d.get('student'), d.get('service'))
        message = f'Enqueue: request {r.id} added to rear.'
    elif action == 'serve':
        s = lib.serve(d.get('service'))
        message = f'Dequeue: request {s.request_id} served first; resource {s.resource_id} allocated; session inserted at head.'
    elif action == 'finish':
        s = lib.finish(integer(d['id']))
        message = f'Linked List delete: session {s.id} completed; resource released.'
    elif action == 'add':
        r = lib.add(d.get('id'), d.get('name'), d.get('service'))
        message = f'BST insert: resource {r.id}; Stack push: addition.'
    elif action == 'delete':
        r = lib.delete(integer(d['id']))
        message = f'BST delete: resource {r.id}; Stack push: deletion.'
    elif action == 'undo':
        a = lib.undo()
        message = f'Stack pop: latest {a.kind} of resource {a.resource.id} reversed.'
    elif action == 'search':
        result = lib.search(integer(d['id']))
        message = 'BST search: ' + ('resource found.' if result['resource'] else 'resource not found.')
    elif action == 'benchmark':
        result = benchmark(integer(d['n']))
        message = 'Benchmark executed on identical synthetic keys.'
    elif action == 'reset':
        lib.__init__()
        message = 'Demo reset to original sample inventory.'
    else:
        raise DemoError('Unknown operation.')
    return {'message': message, 'result': result, 'state': lib.snapshot()}


def create_app(database=None):
    app = Flask(__name__, static_folder=None)
    app.config.update(MAX_CONTENT_LENGTH=8192, TRUSTED_HOSTS=['localhost', '127.0.0.1'])
    store = Store(database or os.environ.get('LIBCONNECT_DB') or ROOT / 'instance' / 'libconnect.db')

    @app.after_request
    def headers(response):
        response.headers['Cache-Control'] = 'no-store'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        return response

    @app.get('/')
    def index():
        return send_from_directory(ROOT / 'static', 'index.html')

    @app.get('/style.css')
    def style():
        return send_from_directory(ROOT / 'static', 'style.css')

    @app.get('/demo.js')
    def script():
        return send_from_directory(ROOT / 'static', 'demo.js')

    @app.get('/api/state')
    def state():
        return jsonify(store.run(lambda lib: lib.snapshot()))

    @app.post('/api/action')
    def action():
        if request.mimetype != 'application/json':
            return jsonify(error='JSON required.'), 415
        origin = request.headers.get('Origin')
        if origin and origin != request.host_url.rstrip('/'):
            return jsonify(error='Cross-origin requests are blocked.'), 403
        d = request.get_json(silent=True)
        if not isinstance(d, dict) or not isinstance(d.get('action'), str):
            return jsonify(error='Invalid input. Check the fields and try again.'), 400
        try:
            return jsonify(store.run(lambda lib: perform(lib, d), write=d['action'] in MUTATIONS))
        except DemoError as exc:
            return jsonify(error=str(exc)), 400
        except (ValueError, TypeError, KeyError):
            return jsonify(error='Invalid input. Check the fields and try again.'), 400

    @app.errorhandler(sqlite3.Error)
    def database_error(exc):
        app.logger.exception('Database operation failed')
        return jsonify(error='Database unavailable. Retry the operation.'), 503

    @app.errorhandler(HTTPException)
    def http_error(exc):
        messages = {404: 'Page not found.', 405: 'Method not allowed.', 413: 'Request is too large.'}
        return jsonify(error=messages.get(exc.code, 'Invalid request.')), exc.code

    @app.errorhandler(Exception)
    def unexpected(exc):
        app.logger.exception('Unexpected application error')
        return jsonify(error='Unexpected server error. Please retry.'), 500

    return app


def make_server(port=8000, database=None):
    return wsgi_server('127.0.0.1', port, create_app(database))


if __name__ == '__main__':
    create_app().run(host='127.0.0.1', port=8000, debug=False)
