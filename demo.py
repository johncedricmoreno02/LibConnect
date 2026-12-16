"""Library workflow and ADTs. All records are fictional; operations use in-memory DSA objects."""
from dataclasses import dataclass, asdict
from dsa import LinkedList, Queue, Stack, BST, benchmark

SERVICES=('Laptop','PC','CCL')
class DemoError(ValueError): pass

@dataclass
class Resource:
    id: int
    name: str
    service: str
    occupied: bool=False
    def allocate(self):
        if self.occupied: raise DemoError('Resource is already in use.')
        self.occupied=True
    def release(self): self.occupied=False

@dataclass(frozen=True)
class Request:
    id: int
    student: str
    service: str

@dataclass(frozen=True)
class Session:
    id: int
    request_id: int
    student: str
    resource_id: int
    service: str

@dataclass(frozen=True)
class Action:
    kind: str
    resource: Resource

class Library:
    def __init__(self):
        self.tree=BST(); self.active=LinkedList(); self.history=Stack()
        self.queues={s:Queue() for s in SERVICES}; self.next_id=1
        for id,name,service in [(104,'PC 01','PC'),(102,'Laptop 02','Laptop'),(106,'PC 03','PC'),(101,'Laptop 01','Laptop'),(103,'Laptop 03','Laptop'),(105,'PC 02','PC'),(107,'Content Creation Lab','CCL')]:
            self.tree.insert(id,Resource(id,name,service))
    def service(self,service):
        if service not in SERVICES: raise DemoError('Choose a valid service.')
        return service
    def request(self,student,service):
        service=self.service(service)
        if not isinstance(student,str) or not 1<=len(student.strip())<=60: raise DemoError('Enter a sample student name (1–60 characters).')
        student=student.strip()
        if any(r.student.casefold()==student.casefold() for r in self.queues[service]) or any(s.student.casefold()==student.casefold() and s.service==service for s in self.active):
            raise DemoError('This student already has a pending request or active session for this service.')
        if not any(r.service==service for r in self.tree.inorder()): raise DemoError('No resources registered for this service.')
        r=Request(self.next_id,student,service); self.next_id+=1; self.queues[service].enqueue(r); return r
    def serve(self,service):
        service=self.service(service); queue=self.queues[service]; r=queue.front()
        if not r: raise DemoError('The queue is empty.')
        resource=next((x for x in self.tree.inorder() if x.service==service and not x.occupied),None)
        if not resource: raise DemoError('No available resource. The first request remains in the queue.')
        resource.allocate(); queue.dequeue(); session=Session(r.id,r.id,r.student,resource.id,service); self.active.insert(session); return session
    def finish(self,id):
        s,_=self.active.search(id,lambda x:x.id)
        if not s: raise DemoError('Active session not found; it may already be completed.')
        resource,_=self.tree.search(s.resource_id); resource.release(); self.active.delete(id,lambda x:x.id); return s
    def add(self,id,name,service):
        self.service(service)
        if type(id) is not int or not 1<=id<=999999: raise DemoError('Resource ID must be an integer from 1 to 999999.')
        if not isinstance(name,str) or not 1<=len(name.strip())<=60: raise DemoError('Enter a resource name (1–60 characters).')
        r=Resource(id,name.strip(),service)
        if not self.tree.insert(id,r): raise DemoError('Resource ID already exists.')
        self.history.push(Action('add',r)); return r
    def delete(self,id):
        r,_=self.tree.search(id)
        if not r: raise DemoError('Resource ID not found.')
        if r.occupied: raise DemoError('Cannot delete a resource in use.')
        if self.queues[r.service].front() and sum(x.service==r.service for x in self.tree.inorder())==1: raise DemoError('Cannot delete the last resource while requests are pending.')
        self.tree.delete(id); self.history.push(Action('delete',r)); return r
    def undo(self):
        a=self.history.peek()
        if not a: raise DemoError('Nothing to undo; the stack is empty.')
        r=a.resource
        if a.kind=='add':
            if r.occupied: raise DemoError('Cannot undo an addition while that resource is in use.')
            if self.queues[r.service].front() and sum(x.service==r.service for x in self.tree.inorder())==1: raise DemoError('Cannot undo the last resource while requests are pending.')
            self.tree.delete(r.id)
        elif not self.tree.insert(r.id,r): raise DemoError('Cannot restore a duplicate resource ID.')
        self.history.pop(); return a
    def search(self,id):
        r,path=self.tree.trace(id)
        return {'resource':asdict(r) if r else None,'path':path,'comparisons':len(path)}
    def snapshot(self):
        return {'resources':[asdict(r) for r in self.tree.inorder()], 'queues':{s:[asdict(r) for r in q] for s,q in self.queues.items()}, 'sessions':[asdict(s) for s in self.active], 'stack':[{'kind':a.kind,'id':a.resource.id,'name':a.resource.name} for a in self.history], 'tree':self.tree.structure()}
