# profiler

A lightweight Python profiling utility for measuring execution time of code blocks and functions.

## Usage

### Wrap individual blocks

```python
from python_profiler import begin_profiler, end_profiler, time_block

begin_profiler()

with time_block("fetch data"):
    fetch_data()

with time_block("process data"):
    process_data()

end_profiler()
```

### Decorate functions

```python
from python_profiler import begin_profiler, end_profiler, time_function

@time_function
def my_function():
    ...

@time_function
async def my_async_function():
    ...

begin_profiler()
my_function()
end_profiler()
```

### Nested blocks

Blocks can be nested. `end_profiler` reports both self time (excluding children) and total time (including children) for any block that has nested children.

```python
begin_profiler()

with time_block("outer"):
    with time_block("inner"):
        do_work()

end_profiler()
```

## Output

`end_profiler()` prints a summary to stdout:

```
Total time: 42.00ms
  outer: 42.000ms (95.00%, 100.00% w/children)
  inner: 40.000ms (95.24%)
```

Each line shows:
- Block name
- Total elapsed time in milliseconds
- Self time as a percentage of total (excludes time spent in child blocks)
- For blocks with children: also shows percentage including child time (`w/children`)

## API

| Function / Decorator | Description |
|---|---|
| `begin_profiler()` | Resets all state and starts the overall timer |
| `end_profiler()` | Stops the timer and prints the report |
| `time_block(name)` | Context manager to time a named block |
| `time_function(fn)` | Decorator for sync or async functions; uses `fn.__qualname__` as the block name |
