# d-ary-heap-impl

A generalized d-ary heap - built entirely from scratch - the same
array-based binary heap everyone learns, generalized from exactly
2 children per node to a configurable `d`. A higher `d` makes the
tree shallower, so `insert` and `decrease_key` (which only ever
walk up one path) get faster, at the cost of `extract_min`'s sift-
down needing to scan up to `d` children per level instead of 2.

## Decisions worth knowing

- **The index arithmetic generalizes directly**: a node at index
  `i` has parent `(i - 1) // d` and children `d*i + 1 .. d*i + d`.
  Setting `d = 2` recovers the ordinary binary heap exactly.
- **Stable handles for decrease-key**: since sift-up and sift-down
  move entries by swapping array slots, `insert` returns a small
  `Handle` object that the heap updates on every swap, so a caller
  can call `decrease_key` any number of times on the same handle
  and always affect the right entry - the same design this
  collection's `binomial-heap-impl` project had to add after
  getting handle stability wrong on a first attempt.

## Usage

```python
from d_ary_heap_impl import DAryHeap

heap = DAryHeap(d=4)   # higher d: cheaper insert/decrease_key, costlier extract_min
a = heap.insert(10, "task-a")
heap.decrease_key(a, 1)
heap.extract_min()      # (1, "task-a")
```

## Tests

`pytest` (11 tests) plus an end-to-end demo: Dijkstra's algorithm
run with branching factors 2, 4 and 8 (the insert/decrease_key-
heavy workload a higher `d` is meant to help), and 100 random
insert/extract sequences across several branching factors checked
against sorted order.

- `test_many_random_decrease_key_and_delete_sequences_stay_consistent`
  is the strongest available correctness check for the handle
  design - matching a plain-list reference across many random
  decrease_key and delete operations that force swaps through
  several tree levels.

## Known limitations

- `d` is fixed for a heap's lifetime; there's no re-tuning the
  branching factor after construction.
- No merge of two heaps - only insert, extract-min, decrease-key
  and delete.
