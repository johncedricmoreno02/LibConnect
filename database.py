"""SQLite persistence for the actual Python data structures, not SQL substitutes."""
import json
import sqlite3
from contextlib import closing
from dataclasses import asdict
from pathlib import Path
from demo import Library, Resource, Request, Session, Action, SERVICES
from dsa import BST, Queue, LinkedList, Stack


def encode(lib):
    # Preserve object identity across the BST and undo stack, including reused IDs.
    pool, refs = [], {}
    def ref(resource):
        identity = id(resource)
        if identity not in refs:
            refs[identity] = len(pool)
            pool.append(asdict(resource))
        return refs[identity]
    tree = []
    pending = Queue()
    if lib.tree.root:
        pending.enqueue(lib.tree.root)
    while pending.front() is not None:
        node = pending.dequeue()
        tree.append(ref(node.value))
        if node.left: pending.enqueue(node.left)
        if node.right: pending.enqueue(node.right)
    history = [[a.kind, ref(a.resource)] for a in lib.history]
    return json.dumps({'version': 1, 'pool': pool, 'tree': tree, 'history': history,
                       'queues': {s: [asdict(r) for r in lib.queues[s]] for s in SERVICES},
                       'sessions': [asdict(s) for s in lib.active], 'next_id': lib.next_id})


def decode(payload):
    data = json.loads(payload)
    if data['version'] != 1:
        raise ValueError('Unsupported database format.')
    lib = Library()
    lib.tree, lib.active, lib.history = BST(), LinkedList(), Stack()
    pool = [Resource(**r) for r in data['pool']]
    # Breadth-first insertion reconstructs the exact original BST shape.
    for index in data['tree']:
        resource = pool[index]
        lib.tree.insert(resource.id, resource)
    for s in SERVICES:
        for r in data['queues'][s]:
            lib.queues[s].enqueue(Request(**r))
    for s in reversed(data['sessions']):
        lib.active.insert(Session(**s))
    for kind, index in reversed(data['history']):
        lib.history.push(Action(kind, pool[index]))
    lib.next_id = data['next_id']
    return lib


class Store:
    """A single versioned state row keeps the educational demo small and atomic."""
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path, timeout=5)) as db, db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS demo_state (id INTEGER PRIMARY KEY CHECK (id=1), payload TEXT NOT NULL)')
            db.execute('INSERT OR IGNORE INTO demo_state VALUES (1, ?)', (encode(Library()),))

    def run(self, operation, *, write=False):
        with closing(sqlite3.connect(self.path, timeout=5)) as db, db:
            db.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
            lib = decode(db.execute('SELECT payload FROM demo_state WHERE id=1').fetchone()[0])
            result = operation(lib)
            if write:
                db.execute('UPDATE demo_state SET payload=? WHERE id=1', (encode(lib),))
            return result
