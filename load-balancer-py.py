#!/usr/bin/env python3
"""Load balancer: round-robin, weighted, least connections, consistent hash."""
import sys,hashlib

class RoundRobin:
    def __init__(self,servers):self.servers=servers;self.idx=0
    def next(self):
        s=self.servers[self.idx%len(self.servers)];self.idx+=1;return s

class Weighted:
    def __init__(self,servers):
        self.pool=[];
        for s,w in servers:self.pool.extend([s]*w)
        self.idx=0
    def next(self):
        s=self.pool[self.idx%len(self.pool)];self.idx+=1;return s

class LeastConnections:
    def __init__(self,servers):self.conns={s:0 for s in servers}
    def next(self):
        s=min(self.conns,key=self.conns.get);self.conns[s]+=1;return s
    def release(self,s):self.conns[s]=max(0,self.conns[s]-1)

class ConsistentHash:
    def __init__(self,servers,replicas=100):
        self.ring={};self.sorted_keys=[]
        for s in servers:
            for i in range(replicas):
                h=int(hashlib.md5(f"{s}:{i}".encode()).hexdigest(),16)
                self.ring[h]=s
        self.sorted_keys=sorted(self.ring.keys())
    def get(self,key):
        h=int(hashlib.md5(str(key).encode()).hexdigest(),16)
        for k in self.sorted_keys:
            if k>=h:return self.ring[k]
        return self.ring[self.sorted_keys[0]]

def main():
    if len(sys.argv)>1 and sys.argv[1]=="--test":
        # Round robin
        rr=RoundRobin(["a","b","c"])
        assert[rr.next()for _ in range(6)]==["a","b","c","a","b","c"]
        # Weighted
        w=Weighted([("a",2),("b",1)])
        counts={};
        for _ in range(300):s=w.next();counts[s]=counts.get(s,0)+1
        assert counts["a"]>counts["b"]  # ~2:1 ratio
        # Least connections
        lc=LeastConnections(["x","y","z"])
        assert lc.next()=="x";assert lc.next()=="y";assert lc.next()=="z"
        lc.release("x");assert lc.next()=="x"
        # Consistent hash
        ch=ConsistentHash(["s1","s2","s3"])
        s=ch.get("user123")
        assert s in["s1","s2","s3"]
        assert ch.get("user123")==s  # deterministic
        print("All tests passed!")
    else:
        rr=RoundRobin(["web1","web2","web3"])
        for i in range(6):print(f"  Request {i+1} -> {rr.next()}")
if __name__=="__main__":main()
