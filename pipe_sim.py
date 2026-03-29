#!/usr/bin/env python3
"""Pipes and IPC — Unix inter-process communication."""
import sys
from collections import deque

class Pipe:
    def __init__(self, capacity=4096):
        self.buffer = deque(); self.capacity = capacity; self.closed_write = False
        self.bytes_written = 0; self.bytes_read = 0
    def write(self, data):
        if self.closed_write: raise IOError("Broken pipe")
        self.buffer.append(data); self.bytes_written += len(data)
        return len(data)
    def read(self, n=None):
        if not self.buffer:
            return "" if self.closed_write else None
        data = self.buffer.popleft()
        if n and len(data) > n:
            self.buffer.appendleft(data[n:]); data = data[:n]
        self.bytes_read += len(data); return data
    def close_write(self): self.closed_write = True
    def __repr__(self): return f"Pipe(buf={len(self.buffer)}, w={self.bytes_written}, r={self.bytes_read})"

class MessageQueue:
    def __init__(self, name, max_msgs=100):
        self.name = name; self.queue = deque(); self.max = max_msgs
    def send(self, msg, priority=0):
        if len(self.queue) >= self.max: return False
        self.queue.append((priority, msg)); return True
    def receive(self):
        if not self.queue: return None
        self.queue = deque(sorted(self.queue, reverse=True))
        return self.queue.pop()[1]

class SharedMemory:
    def __init__(self, name, size=4096):
        self.name = name; self.data = bytearray(size); self.size = size
    def write(self, offset, data):
        end = min(offset + len(data), self.size)
        self.data[offset:end] = data[:end-offset].encode() if isinstance(data, str) else data[:end-offset]
    def read(self, offset, length):
        return bytes(self.data[offset:offset+length])

if __name__ == "__main__":
    print("=== Pipe ===")
    p = Pipe()
    p.write("Hello"); p.write(" World"); p.close_write()
    while True:
        data = p.read()
        if data is None or data == "": break
        print(f"  Read: {data!r}")
    print(f"  {p}")
    print("\n=== Message Queue ===")
    mq = MessageQueue("tasks")
    mq.send("low priority task", 1); mq.send("HIGH priority", 10); mq.send("medium", 5)
    for _ in range(3): print(f"  Recv: {mq.receive()}")
    print("\n=== Shared Memory ===")
    shm = SharedMemory("data", 256)
    shm.write(0, "Hello shared memory!")
    print(f"  Read: {shm.read(0, 20)}")
