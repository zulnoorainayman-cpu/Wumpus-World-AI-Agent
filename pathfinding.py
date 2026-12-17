
"""Breadth-First Search pathfinding."""

from collections import deque
from config import neighbours


def bfs(start, goals, allowed):
    """
    Find the shortest path from start to the nearest goal.

    Args:
        start: Starting room.
        goals: Set of destination rooms.
        allowed: Rooms through which the agent may travel.

    Returns:
        List of rooms excluding start, or None if no path exists.
        Returns [] when start is already a goal.
    """

    goals = set(goals)
    allowed = set(allowed)

    if start in goals:
        return []

    if not goals:
        return None

    queue = deque([(start, [])])
    visited = {start}

    while queue:
        current, path = queue.popleft()

        for neighbour in neighbours(current):

            if neighbour in visited:
                continue

            if neighbour not in allowed and neighbour not in goals:
                continue

            new_path = path + [neighbour]

            if neighbour in goals:
                return new_path

            visited.add(neighbour)
            queue.append((neighbour, new_path))

    return None
