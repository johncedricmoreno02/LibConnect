import unittest
from demo import Library, DemoError
from dsa import BST, Queue, Stack, LinkedList, benchmark

class DemoTests(unittest.TestCase):
    def setUp(self): self.lib=Library()
    def test_fifo_and_return(self):
        a=self.lib.request('Demo A','Laptop'); b=self.lib.request('Demo B','Laptop')
        self.assertEqual(self.lib.serve('Laptop').request_id,a.id)
        self.assertEqual(self.lib.serve('Laptop').request_id,b.id)
        s=self.lib.snapshot()['sessions'][0]; self.lib.finish(s['id'])
        self.assertEqual(len(self.lib.snapshot()['sessions']),1)
    def test_duplicate_and_empty(self):
        self.lib.request('Demo A','PC')
        with self.assertRaises(DemoError): self.lib.request('Demo A','PC')
        with self.assertRaises(DemoError): self.lib.serve('CCL')
        with self.assertRaises(DemoError): self.lib.undo()
    def test_unavailable_keeps_front(self):
        self.lib.request('A','CCL'); self.lib.serve('CCL'); r=self.lib.request('B','CCL')
        with self.assertRaises(DemoError): self.lib.serve('CCL')
        self.assertEqual(self.lib.queues['CCL'].front().id,r.id)
    def test_undo_lifo(self):
        self.lib.add(200,'Spare laptop','Laptop'); self.lib.add(201,'Spare PC','PC')
        self.lib.undo(); self.assertIsNone(self.lib.tree.search(201)[0]); self.assertIsNotNone(self.lib.tree.search(200)[0])
        self.lib.undo(); self.assertIsNone(self.lib.tree.search(200)[0])
    def test_bst_delete_and_search(self):
        self.lib.delete(104); self.assertIsNone(self.lib.tree.search(104)[0]); ids=[r.id for r in self.lib.tree.inorder()]; self.assertEqual(ids,sorted(ids))
        self.lib.undo(); self.assertIsNotNone(self.lib.tree.search(104)[0])
    def test_active_protection(self):
        self.lib.request('A','Laptop'); s=self.lib.serve('Laptop')
        with self.assertRaises(DemoError): self.lib.delete(s.resource_id)
        self.lib.finish(s.id)
        with self.assertRaises(DemoError): self.lib.finish(s.id)
    def test_unsafe_undo(self):
        self.lib.add(100,'New laptop','Laptop'); self.lib.request('A','Laptop'); self.lib.serve('Laptop')
        with self.assertRaises(DemoError): self.lib.undo()
    def test_raw_dsa(self):
        q=Queue(); self.assertIsNone(q.dequeue()); q.enqueue(1); q.enqueue(2); self.assertEqual(q.dequeue(),1); self.assertEqual(q.dequeue(),2); self.assertIsNone(q.tail)
        s=Stack(); self.assertIsNone(s.pop()); s.push(1); s.push(2); self.assertEqual(s.peek(),2); self.assertEqual(s.pop(),2)
        l=LinkedList(); l.insert(1); l.insert(2); self.assertTrue(l.delete(1)); self.assertEqual(list(l),[2]); self.assertFalse(l.delete(9))
        for k in [1,2,4]:
            t=BST(); [t.insert(x,x) for x in (4,2,6,1,5,7)]; self.assertTrue(t.delete(k)); self.assertEqual(list(t.inorder()),sorted(set((4,2,6,1,5,7))-{k}))
        self.assertEqual(benchmark(127)['bst_comparisons'],7)
if __name__=='__main__': unittest.main()
