"""Minimal multi-thread append-only log writer (very small & readable).

Features:
1. Per-thread ordering (intra-thread order kept, inter-thread interleaving allowed).
2. push() is non-blocking (memory copy only; enqueue full segment).
3. Buffered I/O via fixed-size thread-local segments.
4. Crash recovery using 4-byte length prefix per record.

Deliberate simplifications: no writev, fsync policy, backpressure, or large-record optimization.
"""

from __future__ import annotations

import os
import threading
from dataclasses import dataclass
from queue import SimpleQueue, Empty
from typing import Optional

__all__ = [
    "SimpleLogAppender",
    "recover_simple_log",
]


@dataclass
class SimpleMetrics:
    records: int = 0
    enqueued_segments: int = 0
    flushed_segments: int = 0
    bytes_enqueued: int = 0
    bytes_flushed: int = 0


class _ThreadState:
    __slots__ = ("seg", "pos")
    def __init__(self) -> None:
        self.seg: Optional[bytearray] = None
        self.pos: int = 0


class SimpleLogAppender:
    def __init__(self, file_path: str, segment_size: int = 64 * 1024, flush_interval_ms: int = 5) -> None:
        self.file_path = file_path
        self.segment_size = max(1024, segment_size)
        self.flush_interval = flush_interval_ms / 1000.0
        self._fd = os.open(file_path, os.O_CREAT | os.O_APPEND | os.O_WRONLY, 0o644)
        self._queue: "SimpleQueue[memoryview]" = SimpleQueue()
        self._local = threading.local()  # .state -> _ThreadState
        # 为什么线程关闭后还能 flush 其它线程的数据？
        # 维护一个 _all_states 列表，创建 thread-local state 时登记。
        # close() 时遍历这些 state，把还未封存的 segment 入队，再等后台线程 flush 完。
        self._all_states: list[_ThreadState] = []  # for close()
        self._all_states_lock = threading.Lock()
        self._stop = threading.Event()
        self._metrics = SimpleMetrics()
        # runs in the background as a daemon thread, looping on the queue.
        self._flush_thread = threading.Thread(target=self._flush_loop, name="SimpleLogFlush", daemon=True)
        self._flush_thread.start()

    # ---------------- Public API -----------------
    def push(self, data: bytes) -> None:
        if not isinstance(data, (bytes, bytearray, memoryview)):
            raise TypeError("data must be bytes-like")
        ln = len(data)
        if ln == 0:
            return
        need = 4 + ln
        state: _ThreadState = getattr(self._local, 'state', None)  # type: ignore
        if state is None:
            state = _ThreadState()
            setattr(self._local, 'state', state)
            with self._all_states_lock:
                self._all_states.append(state)
        seg = state.seg # push() writes to a thread-local buffer;
        pos = state.pos
        if seg is None:
            seg = state.seg = bytearray(self.segment_size)
            pos = 0
        if need > len(seg) - pos:
            if pos > 0:
                self._enqueue(seg, pos) # Enqueue a memoryview of the segment
            seg = bytearray(self.segment_size)
            state.seg = seg
            pos = 0
        seg[pos:pos+4] = ln.to_bytes(4, 'big')
        pos += 4
        seg[pos:pos+ln] = data # push 写入内存 segment
        pos += ln
        state.pos = pos
        self._metrics.records += 1
        self._metrics.bytes_enqueued += need

    def metrics(self) -> SimpleMetrics:
        return self._metrics

    def fsync_all(self) -> None:
        os.fsync(self._fd)

    def close(self) -> None:
        with self._all_states_lock:
            # close() 时遍历这些 state，把还未封存的 segment 入队，再等后台线程 flush 完
            for st in self._all_states:
                if st.seg and st.pos > 0:
                    self._enqueue(st.seg, st.pos)
                    st.seg = None
                    st.pos = 0
        self._stop.set()
        self._flush_thread.join(timeout=2)
        os.close(self._fd)

    # --------------- Internal helpers ---------------
    def _enqueue(self, seg: bytearray, used: int) -> None:
        self._queue.put(memoryview(seg)[:used])
        self._metrics.enqueued_segments += 1

    def _flush_loop(self) -> None:
        # segment 满 → memoryview(segment)[:used] 入队。
        # 后台线程循环 queue.get(timeout) → os.write(fd, memoryview)。
        while not self._stop.is_set() or not self._queue.empty():
            try:
                # only consumes from the queue and writes to the file descriptor
                mv = self._queue.get(timeout=self.flush_interval)
            except Empty:
                continue
            try:
                written = os.write(self._fd, mv)
            except Exception:
                # real system: log & maybe stop; here we raise.
                self._stop.set()
                raise
            self._metrics.flushed_segments += 1
            self._metrics.bytes_flushed += written
        # final implicit flush: OS buffers still pending


def recover_simple_log(file_path: str) -> int:
    size = os.path.getsize(file_path)
    with open(file_path, 'rb') as f:
        offset = 0
        count = 0
        while offset + 4 <= size:
            hdr = f.read(4)
            if len(hdr) < 4:
                break
            ln = int.from_bytes(hdr, 'big')
            if offset + 4 + ln > size:
                break
            f.seek(ln, os.SEEK_CUR)
            offset += 4 + ln
            count += 1
    if offset != size:
        with open(file_path, 'r+b') as w:
            w.truncate(offset)
    return count


# ---------------- Demonstration -----------------
def _demo():  # pragma: no cover
    import threading, time, os
    path = 'simple_demo.bin'
    if os.path.exists(path):
        os.remove(path)
    app = SimpleLogAppender(path, segment_size=4096)

    def worker(tid: int):
        for i in range(500):
            # 模拟不同大小 payload
            payload = f"T{tid}:{i}".encode()
            app.push(payload)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(4)]
    start = time.time()
    for t in threads: t.start()
    for t in threads: t.join()
    app.close()
    print('Elapsed ms', int((time.time()-start)*1000))
    print('Metrics', app.metrics())
    print('Recovered', recover_simple_log(path))
    with open(path,'rb') as f:
        for _ in range(3):
            ln = int.from_bytes(f.read(4),'big')
            print('Sample', f.read(ln))

if __name__ == '__main__':  # pragma: no cover
    _demo()
