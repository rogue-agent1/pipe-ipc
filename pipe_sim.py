#!/usr/bin/env python3
"""Unix pipe simulation."""
import sys, collections
class Pipe:
    def __init__(self,capacity=4096):
        self.buf=collections.deque(); self.cap=capacity; self.closed=False
    def write(self,data):
        if self.closed: raise IOError("Broken pipe")
        for b in data: self.buf.append(b)
    def read(self,n=-1):
        result=[]
        while self.buf and (n<0 or len(result)<n): result.append(self.buf.popleft())
        return ''.join(result)
    def close(self): self.closed=True
# Demo: simulate "echo hello | tr a-z A-Z | wc -c"
p1,p2=Pipe(),Pipe()
# Stage 1: echo
p1.write("hello world\n")
# Stage 2: tr (uppercase)
data=p1.read(); p2.write(data.upper())
# Stage 3: wc -c
result=p2.read()
print(f"Pipeline: echo 'hello world' | tr a-z A-Z | wc -c")
print(f"  Stage 1 output: 'hello world\\n'")
print(f"  Stage 2 output: '{result.strip()}'")
print(f"  Stage 3 output: {len(result)}")
