import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from database import Store
from demo import DemoError


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'test.db'
        self.store = Store(self.path)

    def write(self, fn):
        return self.store.run(fn, write=True)

    def test_restart_preserves_all_structures(self):
        def prepare(lib):
            lib.add(200, 'Spare PC', 'PC')
            lib.delete(104)
            lib.request('Demo A', 'Laptop')
            lib.request('Demo B', 'Laptop')
            lib.request('Demo C', 'Laptop')
            lib.serve('Laptop')
            lib.serve('Laptop')
            return lib.snapshot()
        before = self.write(prepare)
        reopened = Store(self.path)
        self.assertEqual(reopened.run(lambda lib: lib.snapshot()), before)
        self.assertEqual(reopened.run(lambda lib: lib.request('Demo D', 'PC'), write=True).id, 4)
        self.assertEqual(reopened.run(lambda lib: lib.serve('Laptop'), write=True).student, 'Demo C')

    def test_undo_identity_and_reused_id(self):
        self.write(lambda lib: lib.add(100, 'Old', 'Laptop'))
        self.write(lambda lib: lib.delete(100))
        self.write(lambda lib: lib.add(100, 'New', 'Laptop'))
        self.write(lambda lib: lib.undo())
        self.write(lambda lib: lib.undo())
        self.assertEqual(self.store.run(lambda lib: lib.search(100))['resource']['name'], 'Old')
        self.write(lambda lib: lib.request('A', 'Laptop'))
        self.write(lambda lib: lib.serve('Laptop'))
        with self.assertRaises(DemoError): self.write(lambda lib: lib.undo())
        self.write(lambda lib: lib.finish(1))
        self.write(lambda lib: lib.undo())
        self.assertIsNone(self.store.run(lambda lib: lib.search(100))['resource'])

    def test_rollback(self):
        before = self.store.run(lambda lib: lib.snapshot())
        def fail(lib):
            lib.request('A', 'PC')
            raise DemoError('Abort')
        with self.assertRaises(DemoError): self.write(fail)
        self.assertEqual(self.store.run(lambda lib: lib.snapshot()), before)

    def test_concurrent_allocation(self):
        self.write(lambda lib: lib.request('A', 'CCL'))
        self.write(lambda lib: lib.request('B', 'CCL'))
        def serve(_):
            try: return self.write(lambda lib: lib.serve('CCL')).student
            except DemoError: return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(list(pool.map(serve, range(2))), ['A', None])
        state = self.store.run(lambda lib: lib.snapshot())
        self.assertEqual(state['queues']['CCL'][0]['student'], 'B')
        self.assertEqual(len(state['sessions']), 1)

    def test_reset_persists(self):
        self.write(lambda lib: lib.add(200, 'Spare', 'PC'))
        self.write(lambda lib: lib.__init__())
        reopened = Store(self.path)
        self.assertEqual(len(reopened.run(lambda lib: lib.snapshot())['resources']), 7)
        self.assertEqual(reopened.run(lambda lib: lib.snapshot())['stack'], [])
