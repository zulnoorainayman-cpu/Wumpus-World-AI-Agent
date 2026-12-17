"""Settings. Rooms are (row, column), zero based; (0, 0) is top left."""
SIZE = 4
START = (0, 0)
DELAY_MS = 600
MOVES = {"UP": (-1, 0), "DOWN": (1, 0), "LEFT": (0, -1), "RIGHT": (0, 1)}
SCORES = {"gold": 100, "move": -1, "home": 50, "death": -1000}
COLORS = {"bg": "#0b1533", "panel": "#15224a", "text": "#eef2ff",
          "agent": "#ffd60a", "visited": "#2e9e5b", "safe": "#2f6fdb",
          "hazard": "#d62f3c", "unknown": "#7a8099", "start": "#8b4fc9"}

def neighbours(cell):
    r, c = cell
    return [(r + a, c + b) for a, b in MOVES.values()
            if 0 <= r + a < SIZE and 0 <= c + b < SIZE]
