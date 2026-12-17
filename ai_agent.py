
"""Knowledge-based Wumpus World agent."""

from config import SIZE, START, MOVES
from knowledge_base import KnowledgeBase
from pathfinding import bfs


class Agent:
    def __init__(self):
        self.kb = KnowledgeBase()
        self.position = START
        self.has_gold = False

    def decide(self, percept):
        """Return the next action and explanation."""

        # Record the current room's percepts.
        self.kb.tell(
            self.position,
            percept["breeze"],
            percept["stench"]
        )

        # Collect gold when glitter is detected.
        if percept["glitter"] and not self.has_gold:
            self.has_gold = True
            return "GRAB", "Glitter detected. Collecting the gold."

        visited = set(self.kb.visited)

        # Find rooms that are unvisited and logically safe.
        if not self.has_gold:
            goals = {
                (r, c)
                for r in range(SIZE)
                for c in range(SIZE)
                if (r, c) not in visited
                and self.kb.is_safe((r, c))
            }

            path = bfs(self.position, goals, visited)

            if path:
                target = path[-1]
                return (
                    self._move(path[0]),
                    f"Moving towards {target}. "
                    "All remaining models classify this room as safe."
                )

        # Return home when gold is collected or exploration is exhausted.
        if self.position == START:
            if self.has_gold:
                return "CLIMB", "Gold collected. Climbing out successfully."

            return "CLIMB", (
                "No provably safe unvisited room remains. "
                "Stopping safely at the entrance."
            )

        path = bfs(self.position, {START}, visited)

        if path:
            return (
                self._move(path[0]),
                "Returning to the starting room through visited rooms."
            )

        return (
            "STOP",
            "No safe route to the entrance is available."
        )

    def _move(self, target):
        """Calculate the movement action without changing position."""

        delta = (
            target[0] - self.position[0],
            target[1] - self.position[1]
        )

        for action, direction in MOVES.items():
            if direction == delta:
                return action

        raise ValueError(f"Invalid movement target: {target}")

    def confirm_move(self, action, new_position):
        """Synchronize the agent after the environment executes an action."""

        if action in MOVES:
            self.position = new_position

    def sync_position(self, position):
        """Synchronize the agent with the real environment."""

        self.position = position
