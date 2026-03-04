import asyncio
import time

from typing import Dict, List
from contextlib import contextmanager

# --- Global Profiler state ---
class ProfAnchor:
    def __init__(self):
        self.elapsed = 0
        self.children_elapsed = 0
        self.label = ""

_anchors: Dict[str, ProfAnchor] = {}
_parent_stack: List[str] = []
_profiler_start: int = 0
_profiler_end: int = 0

def _get_anchor(key: str) -> ProfAnchor:
    if key not in _anchors:
        _anchors[key] = ProfAnchor()
    return _anchors[key]

# --- TIME_BLOCK ----

@contextmanager
def time_block(name: str):
    anchor = _get_anchor(name)
    anchor.label = name
    parent_key = _parent_stack[-1] if _parent_stack else None

    _parent_stack.append(name)
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed = time.perf_counter() - start
        _parent_stack.pop()

        anchor.elapsed += elapsed
        if parent_key:
            _get_anchor(parent_key).children_elapsed += elapsed

# --- TIME_FUNCTION ---

def time_function(fn):
    if asyncio.iscoroutinefunction(fn):
        async def wrapper(*args, **kwargs):
            with time_block(fn.__qualname__):
                return await fn(*args, **kwargs)
    else:
        def wrapper(*args, **kwargs):
            with time_block(fn.__qualname__):
                return fn(*args, **kwargs)
    return wrapper

# --- begin_profiler / end_profiler ---

def begin_profiler():
    global _profiler_start
    _anchors.clear()
    _parent_stack.clear()
    _profiler_start = time.perf_counter()

def end_profiler():
    global _profiler_end
    _profiler_end = time.perf_counter()
    total = _profiler_end - _profiler_start
    print(f"\nTotal time: {total * 1000:.2f}ms")
    for key, anchor in _anchors.items():
        self_time = anchor.elapsed - anchor.children_elapsed
        pct = 100 * self_time / total if total else 0
        pct_with_children = 100 * anchor.elapsed / total if total else 0
        if anchor.children_elapsed:
            print(f"  {anchor.label}: {anchor.elapsed*1000:.3f}ms ({pct:.2f}%, {pct_with_children:.2f}% w/children)")
        else:
            print(f"  {anchor.label}: {anchor.elapsed*1000:.3f}ms ({pct:.2f}%)")

