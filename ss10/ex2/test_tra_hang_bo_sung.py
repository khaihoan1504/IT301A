"""Các chuỗi thao tác phản biện và 2.000 thao tác đối chứng cho hai lớp."""
import random

import pytest

from tra_hang import DequeQueue, TwoStackQueue


CASES = [
    ([('enqueue', 'A'), ('enqueue', 'B'), ('dequeue',), ('enqueue', 'C'), ('dequeue',)],
     ["dequeue:'A'", "dequeue:'B'"]),
    ([('enqueue', 'A'), ('peek',)], ["peek:'A'"]),
    ([('enqueue', 'A'), ('enqueue', 'B'), ('enqueue', 'C'), ('dequeue',), ('size',)],
     ["dequeue:'A'", "size:2"]),
    ([('dequeue',)], ['dequeue:IndexError(hàng đợi rỗng)']),
    ([('peek',)], ['peek:IndexError(hàng đợi rỗng)']),
    ([('enqueue', 'A'), ('enqueue', 'B'), ('dequeue',), ('dequeue',), ('enqueue', 'C'),
      ('peek',), ('size',), ('dequeue',), ('size',)],
     ["dequeue:'A'", "dequeue:'B'", "peek:'C'", "size:1", "dequeue:'C'", "size:0"]),
    ([('enqueue', 'A'), ('enqueue', 'B'), ('dequeue',), ('peek',), ('enqueue', 'C'),
      ('peek',), ('size',), ('dequeue',), ('dequeue',)],
     ["dequeue:'A'", "peek:'B'", "peek:'B'", "size:2", "dequeue:'B'", "dequeue:'C'"]),
    ([('enqueue', 'A'), ('enqueue', 'A'), ('dequeue',), ('peek',), ('dequeue',)],
     ["dequeue:'A'", "peek:'A'", "dequeue:'A'"]),
]


@pytest.mark.parametrize("queue_type", [TwoStackQueue, DequeQueue])
@pytest.mark.parametrize("operations, expected", CASES)
def test_cac_bo_du_lieu_phan_bien(queue_type, operations, expected):
    queue = queue_type()
    actual = []
    for operation in operations:
        name = operation[0]
        if name == 'enqueue':
            queue.enqueue(operation[1])
            continue
        try:
            result = getattr(queue, name)()
            actual.append(f'{name}:{result!r}')
        except IndexError as error:
            actual.append(f'{name}:IndexError({error})')
    assert actual == expected


@pytest.mark.parametrize("queue_type", [TwoStackQueue, DequeQueue])
def test_2000_thao_tac_ngau_nhien_voi_list_doi_chung(queue_type):
    rng = random.Random(10)
    queue = queue_type()
    reference = []
    for step in range(2000):
        operation = rng.choice(('enqueue', 'dequeue', 'peek', 'size'))
        if operation == 'enqueue':
            ticket = f'TH{step:04d}'
            assert queue.enqueue(ticket) is None
            reference.append(ticket)
        elif operation == 'size':
            assert queue.size() == len(reference)
        elif not reference:
            with pytest.raises(IndexError) as error:
                getattr(queue, operation)()
            assert str(error.value) == 'hàng đợi rỗng'
        elif operation == 'dequeue':
            assert queue.dequeue() == reference.pop(0)
        else:
            assert queue.peek() == reference[0]
    assert queue.size() == len(reference)
    while reference:
        assert queue.dequeue() == reference.pop(0)
    assert queue.size() == 0
