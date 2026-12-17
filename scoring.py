from config import SCORES

class Score:
    def __init__(self):
        self.points, self.moves, self.status = 0, 0, "Exploring"

    def add(self, event):
        self.points += SCORES[event]
        if event == "move":
            self.moves += 1
