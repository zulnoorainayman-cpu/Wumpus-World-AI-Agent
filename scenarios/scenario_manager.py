from environment import Environment

# name: (wumpus, pit, gold)
SCENARIOS = {"1. Default": ((0, 2), (2, 1), (3, 3)),
             "2. Alternative": ((2, 0), (1, 2), (2, 3)),
             "3. Challenging": ((2, 2), (0, 2), (3, 3))}

def load(name):
    return Environment(*SCENARIOS[name])
