import random

import pytest

from d_ary_heap_impl import DAryHeap


class TestDAryHeap:
    def test_rejects_a_branching_factor_below_two(self):
        with pytest.raises(ValueError):
            DAryHeap(d=1)

    def test_extract_min_on_an_empty_heap_raises(self):
        heap = DAryHeap()
        with pytest.raises(IndexError):
            heap.extract_min()

    def test_insert_and_extract_in_sorted_order(self):
        heap = DAryHeap(d=3)
        for v in [5, 1, 8, 3, 9, 2]:
            heap.insert(v)
        extracted = [heap.extract_min()[0] for _ in range(6)]
        assert extracted == sorted([5, 1, 8, 3, 9, 2])

    def test_a_binary_heap_is_a_special_case(self):
        heap = DAryHeap(d=2)
        for v in [10, 4, 7, 1, 9, 2]:
            heap.insert(v)
        extracted = [heap.extract_min()[0] for _ in range(6)]
        assert extracted == sorted([10, 4, 7, 1, 9, 2])

    def test_values_are_preserved_alongside_keys(self):
        heap = DAryHeap()
        heap.insert(3, "three")
        heap.insert(1, "one")
        assert heap.extract_min() == (1, "one")
        assert heap.extract_min() == (3, "three")

    def test_decrease_key_moves_an_element_to_the_front(self):
        heap = DAryHeap(d=5)
        handles = [heap.insert(v) for v in [10, 20, 30, 40]]
        heap.decrease_key(handles[3], 1)
        assert heap.find_min() == (1, None)

    def test_decrease_key_rejects_a_larger_key(self):
        heap = DAryHeap()
        handle = heap.insert(10)
        with pytest.raises(ValueError):
            heap.decrease_key(handle, 20)

    def test_delete_removes_exactly_that_element(self):
        heap = DAryHeap(d=4)
        handles = [heap.insert(v) for v in [5, 1, 8, 3]]
        heap.delete(handles[2])
        extracted = [heap.extract_min()[0] for _ in range(3)]
        assert extracted == [1, 3, 5]

    def test_handles_stay_correct_after_swaps_during_sift_operations(self):
        heap = DAryHeap(d=3)
        handles = [heap.insert(v) for v in [50, 40, 30, 20, 10]]
        heap.extract_min()
        heap.extract_min()
        # the two smallest (10, 20) were extracted; decreasing the
        # handle originally holding 50 must still affect that exact
        # element, even though sift operations swapped array slots
        # around under it.
        heap.decrease_key(handles[0], 5)
        assert heap.find_min() == (5, None)


class TestRandomStressAgainstSorting:
    def test_many_random_insert_extract_sequences_match_sorted_order(self):
        """The core correctness property: extracting everything
        must yield sorted order for every branching factor, and
        decrease_key/delete via a stable handle must stay
        consistent across many random sequences that force
        sift-up and sift-down through several levels."""
        rng = random.Random(0)
        for _ in range(200):
            d = rng.randint(2, 6)
            n = rng.randint(0, 60)
            values = [rng.randint(-100, 100) for _ in range(n)]
            heap = DAryHeap(d=d)
            for v in values:
                heap.insert(v)

            assert len(heap) == n
            extracted = [heap.extract_min()[0] for _ in range(n)]
            assert extracted == sorted(values)

    def test_many_random_decrease_key_and_delete_sequences_stay_consistent(self):
        rng = random.Random(1)
        for _ in range(100):
            d = rng.randint(2, 6)
            n = rng.randint(1, 30)
            values = [rng.randint(-100, 100) for _ in range(n)]
            heap = DAryHeap(d=d)
            handles = [heap.insert(v) for v in values]

            expected = list(values)
            for _ in range(rng.randint(0, n)):
                idx = rng.randrange(n)
                new_key = expected[idx] - rng.randint(1, 50)
                heap.decrease_key(handles[idx], new_key)
                expected[idx] = new_key

            deleted = set()
            for _ in range(rng.randint(0, n // 2)):
                remaining = [i for i in range(n) if i not in deleted]
                if not remaining:
                    break
                idx = rng.choice(remaining)
                heap.delete(handles[idx])
                deleted.add(idx)

            remaining_expected = sorted(expected[i] for i in range(n) if i not in deleted)
            extracted = [heap.extract_min()[0] for _ in range(len(remaining_expected))]
            assert extracted == remaining_expected
