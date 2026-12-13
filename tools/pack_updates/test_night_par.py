"""Prove minimum push counts independently for the Annex and Stockroom."""
from collections import deque
from functools import lru_cache
from heapq import heappop, heappush
from itertools import permutations

DIRECTIONS = (-10, -1, 1, 10)


def minimum_pushes(room):
    floor = {i for i, cell in enumerate(room) if cell != '#'}
    goals = tuple(i for i, cell in enumerate(room) if cell == '.')
    starting_crates = tuple(i for i, cell in enumerate(room) if cell == 'B')

    # A reverse push requires an empty standing square beyond the source.
    # Ignoring other crates here gives a lower bound for each crate/goal pair.
    cost_to_goal = []
    for goal in goals:
        distance = {goal: 0}
        queue = deque([goal])
        while queue:
            cell = queue.popleft()
            for delta in DIRECTIONS:
                source = cell + delta
                if source not in distance and source in floor and source + delta in floor:
                    distance[source] = distance[cell] + 1
                    queue.append(source)
        cost_to_goal.append(distance)

    unreachable = float('inf')

    @lru_cache(None)
    def lower_bound(crates):
        return min(sum(distance.get(crate, unreachable)
                       for crate, distance in zip(assignment, cost_to_goal))
                   for assignment in permutations(crates))

    def reachable(worker, crates):
        area = {worker}
        queue = [worker]
        for cell in queue:
            for delta in DIRECTIONS:
                dest = cell + delta
                if dest in floor and dest not in crates and dest not in area:
                    area.add(dest)
                    queue.append(dest)
        return area

    # Search legal single pushes. Walking anywhere in the worker's current
    # component costs zero pushes, so one representative describes them all.
    start = room.index('@')
    frontier = [(lower_bound(starting_crates), 0, start, starting_crates)]
    seen = {}
    while frontier:
        _, negative_cost, worker, crates = heappop(frontier)
        cost = -negative_cost
        area = reachable(worker, crates)
        state = (min(area), crates)
        if cost >= seen.get(state, unreachable):
            continue
        seen[state] = cost
        if crates == goals:
            return cost
        for crate in crates:
            for delta in DIRECTIONS:
                dest = crate + delta
                if crate - delta not in area or dest not in floor or dest in crates:
                    continue
                moved = tuple(sorted((set(crates) - {crate}) | {dest}))
                estimate = lower_bound(moved)
                if estimate < unreachable:
                    heappush(frontier, (cost + 1 + estimate, -(cost + 1), crate, moved))
    raise AssertionError('Unsolvable Night Shift bay')


def verify_deck(layouts):
    minima = []
    for line in layouts.splitlines():
        room, par = line.split('\t')
        pushes = minimum_pushes(room)
        assert pushes == int(par), (room, pushes, par)
        minima.append(pushes)
    assert len(minima) == 6, minima
    return minima


def verify_annex(layouts):
    return verify_deck(layouts)


def verify_stockroom(layouts):
    minima = verify_deck(layouts)
    assert minima == [30, 31, 32, 33, 34, 35], minima
    return minima
