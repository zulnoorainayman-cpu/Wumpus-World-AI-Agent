
"""Knowledge base for the Wumpus World AI agent."""

from config import SIZE, START, neighbours


class KnowledgeBase:
    def __init__(self):
        self.cells = {
            (r, c)
            for r in range(SIZE)
            for c in range(SIZE)
        }

        self.visited = set()
        self.observations = {}

        self.models = []
        self.pits = set()
        self.wumpus = set()

        self._enumerate_models()

    def tell(self, cell, breeze, stench):
        self.visited.add(cell)
        self.observations[cell] = {
            "breeze": bool(breeze),
            "stench": bool(stench)
        }

        self._enumerate_models()

    def _enumerate_models(self):
        candidates = self.cells - {START} - self.visited
        models = []

        for pit in candidates:
            for wumpus in candidates:
                if pit == wumpus:
                    continue

                consistent = True

                for cell, observation in self.observations.items():
                    adjacent = set(neighbours(cell))

                    expected_breeze = pit in adjacent
                    expected_stench = wumpus in adjacent

                    if (
                        expected_breeze != observation["breeze"]
                        or expected_stench != observation["stench"]
                    ):
                        consistent = False
                        break

                if consistent:
                    models.append((pit, wumpus))

        self.models = models
        self.pits = {pit for pit, _ in models}
        self.wumpus = {wumpus for _, wumpus in models}

    def is_safe(self, cell):
        if cell in self.visited:
            return False

        if not self.models:
            return False

        return all(
            cell != pit and cell != wumpus
            for pit, wumpus in self.models
        )

    def is_hazard(self, cell):
        if not self.models:
            return False

        return all(
            cell == pit or cell == wumpus
            for pit, wumpus in self.models
        )

    def status(self, cell):
        if cell in self.visited:
            return "visited"

        if self.is_safe(cell):
            return "safe"

        if self.is_hazard(cell):
            return "hazard"

        return "possible"

    def summary(self):
        return (
            f"Consistent models: {len(self.models)}\n"
            f"Possible pit rooms: {sorted(self.pits)}\n"
            f"Possible Wumpus rooms: {sorted(self.wumpus)}"
        )
