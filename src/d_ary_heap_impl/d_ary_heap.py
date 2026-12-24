"""Generalized d-ary heap - built from scratch - the same array-
based binary heap everyone learns, generalized from exactly 2
children per node to a configurable `d`. A higher `d` makes the
tree shallower (height O(log_d n) instead of O(log_2 n)), so
`decrease_key` and `insert` (which only ever walk up one path) get
faster, at the cost of `extract_min`'s sift-down needing to scan
up to `d` children per level instead of 2.

## Index arithmetic generalizes directly

For a node at index `i`: its parent is at `(i - 1) // d`, and its
children are at `d*i + 1`, `d*i + 2`, ..., `d*i + d`. Setting
`d = 2` recovers the ordinary binary heap exactly - this
implementation is that same formula with `d` as a parameter rather
than hard-coded.

## Stable handles for decrease-key

Since array-based heap operations move entries around by swapping
array slots, an external reference to "the entry I inserted" needs
to track the slot it currently lives in, not a fixed, un-moving
index. `insert` returns a small `Handle` object; every swap during
sift-up or sift-down updates both involved handles' recorded
index, so a caller can call `decrease_key` any number of times on
the same handle and always affect the right entry, as the
`binomial-heap-impl` project in this collection had to fix after
getting this wrong on a first attempt.
"""

from __future__ import annotations

__all__ = ["DAryHeap", "Handle"]


class Handle:
    """A stable reference to an inserted element's current slot
    in the heap's underlying array."""

    __slots__ = ("index",)

    def __init__(self, index: int) -> None:
        self.index = index


class DAryHeap:
    """A min-priority-queue with a configurable branching factor."""

    def __init__(self, d: int = 4) -> None:
        if d < 2:
            raise ValueError("d must be at least 2")

        self._d = d
        self._entries: list[list] = []  # each entry: [key, value, handle]

    def __len__(self) -> int:
        return len(self._entries)

    def is_empty(self) -> bool:
        return len(self._entries) == 0

    def _swap(self, i: int, j: int) -> None:
        self._entries[i], self._entries[j] = self._entries[j], self._entries[i]
        self._entries[i][2].index = i
        self._entries[j][2].index = j

    def _sift_up(self, index: int) -> None:
        while index > 0:
            parent = (index - 1) // self._d
            if self._entries[parent][0] <= self._entries[index][0]:
                break
            self._swap(parent, index)
            index = parent

    def _sift_down(self, index: int) -> None:
        n = len(self._entries)
        while True:
            first_child = self._d * index + 1
            if first_child >= n:
                break

            smallest_child = first_child
            for child in range(first_child + 1, min(first_child + self._d, n)):
                if self._entries[child][0] < self._entries[smallest_child][0]:
                    smallest_child = child

            if self._entries[smallest_child][0] >= self._entries[index][0]:
                break

            self._swap(index, smallest_child)
            index = smallest_child

    def insert(self, key, value=None) -> Handle:
        handle = Handle(len(self._entries))
        self._entries.append([key, value, handle])
        self._sift_up(handle.index)
        return handle

    def find_min(self):
        if not self._entries:
            raise IndexError("heap is empty")
        return self._entries[0][0], self._entries[0][1]

    def extract_min(self):
        if not self._entries:
            raise IndexError("heap is empty")

        key, value, _handle = self._entries[0]
        last = self._entries.pop()
        if self._entries:
            self._entries[0] = last
            last[2].index = 0
            self._sift_down(0)

        return key, value

    def decrease_key(self, handle: Handle, new_key) -> None:
        entry = self._entries[handle.index]
        if new_key > entry[0]:
            raise ValueError("new_key must not be greater than the current key")
        entry[0] = new_key
        self._sift_up(handle.index)

    def delete(self, handle: Handle) -> None:
        self.decrease_key(handle, float("-inf"))
        self.extract_min()
