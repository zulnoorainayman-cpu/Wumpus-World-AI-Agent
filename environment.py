"""The real cave. The agent never receives this object."""
from config import SIZE, START, MOVES, neighbours
from scoring import Score

class Environment:
    def __init__(self, wumpus, pit, gold):
        for cell in (wumpus, pit, gold):
            if not all(0 <= v < SIZE for v in cell) or cell == START:
                raise ValueError(f"Invalid object position {cell}")
        if gold in (wumpus, pit) or wumpus == pit:
            raise ValueError("Objects must be in different rooms")
        self.wumpus, self.pit, self.gold = wumpus, pit, gold
        self.reset()

    def reset(self):
        self.position, self.has_gold, self.over = START, False, False
        self.bump, self.score = False, Score()

    def percept(self):
        near = neighbours(self.position)
        return {"breeze": self.pit in near, "stench": self.wumpus in near,
                "glitter": self.position == self.gold and not self.has_gold,
                "bump": self.bump}

    def execute(self, action):
        if self.over:
            return
        self.bump = False
        if action in MOVES:
            target = tuple(p + d for p, d in zip(self.position, MOVES[action]))
            self.score.add("move")
            if not all(0 <= v < SIZE for v in target):
                self.bump = True
                return
            self.position = target
            if target in (self.pit, self.wumpus):
                self.score.add("death")
                self.over, self.score.status = True, "Game over"
        elif action == "GRAB" and self.position == self.gold and not self.has_gold:
            self.has_gold = True
            self.score.add("gold")
        elif action == "CLIMB" and self.position == START:
            self.over = True
            if self.has_gold:
                self.score.add("home")
            self.score.status = "Success" if self.has_gold else "Stopped safely"
        elif action == "STOP":
            self.over, self.score.status = True, "Stopped"
