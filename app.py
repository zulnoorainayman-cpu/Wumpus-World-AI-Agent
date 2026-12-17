
from flask import Flask, jsonify, render_template, request, session
from uuid import uuid4

from ai_agent import Agent
from environment import Environment
from scenarios.scenario_manager import SCENARIOS, load

app = Flask(__name__)
app.secret_key = "wumpus-world-demo-secret-key"

games = {}


def create_game(scenario="1. Default"):
    if scenario not in SCENARIOS:
        scenario = "1. Default"

    env = load(scenario)
    agent = Agent()

    return {
        "env": env,
        "agent": agent,
        "scenario": scenario,
        "history": ["Game started. Agent is at the entrance."],
        "reason": "The agent is ready to explore the cave.",
        "reveal": False,
        "finished": False,
    }


def get_game():
    if "game_id" not in session:
        session["game_id"] = str(uuid4())

    game_id = session["game_id"]

    if game_id not in games:
        games[game_id] = create_game()

    return games[game_id]


def game_state(game):
    env = game["env"]
    agent = game["agent"]
    kb = agent.kb

    cells = []

    for r in range(4):
        for c in range(4):
            pos = (r, c)

            if pos in kb.visited:
                status = "visited"
            elif kb.is_safe(pos):
                status = "safe"
            elif kb.is_hazard(pos):
                status = "hazard"
            else:
                status = "unknown"

            cell = {
                "row": r,
                "col": c,
                "status": status,
                "agent": pos == env.position,
                "start": pos == (0, 0),
                "gold": False,
                "pit": False,
                "wumpus": False,
            }

            if game["reveal"]:
                cell["gold"] = pos == env.gold
                cell["pit"] = pos == env.pit
                cell["wumpus"] = pos == env.wumpus

            elif pos == env.position and env.has_gold:
                cell["gold"] = False

            cells.append(cell)

    percept = env.percept()

    return {
        "cells": cells,
        "position": list(env.position),
        "score": env.score.points,
        "moves": env.score.moves,
        "status": env.score.status,
        "has_gold": env.has_gold,
        "finished": env.over,
        "reveal": game["reveal"],
        "reason": game["reason"],
        "history": game["history"][-30:],
        "sensors": {
            "breeze": percept["breeze"],
            "stench": percept["stench"],
            "glitter": percept["glitter"],
            "bump": percept["bump"],
        },
        "scenario": game["scenario"],
    }


@app.route("/")
def home():
    return render_template(
        "index.html",
        scenarios=list(SCENARIOS.keys())
    )


@app.route("/api/state")
def api_state():
    return jsonify(game_state(get_game()))


@app.route("/api/step", methods=["POST"])
def api_step():
    game = get_game()
    env = game["env"]
    agent = game["agent"]

    if env.over:
        return jsonify(game_state(game))

    old_position = env.position
    percept = env.percept()

    action, reason = agent.decide(percept)

    env.execute(action)
    agent.sync_position(env.position)

    game["reason"] = reason

    if action in ("UP", "DOWN", "LEFT", "RIGHT"):
        if env.bump:
            message = f"{action}: The agent bumped into a wall."
        else:
            message = f"{action}: Moved to {env.position}."
    elif action == "GRAB":
        message = "Gold collected!"
    elif action == "CLIMB":
        message = "Agent climbed out of the cave."
    else:
        message = "Agent stopped."

    game["history"].append(message)

    if env.over:
        game["finished"] = True
        game["history"].append(
            f"Game finished: {env.score.status}."
        )

    return jsonify(game_state(game))


@app.route("/api/reset", methods=["POST"])
def api_reset():
    data = request.get_json(silent=True) or {}
    scenario = data.get("scenario", "1. Default")

    game_id = session.get("game_id")

    if not game_id:
        game_id = str(uuid4())
        session["game_id"] = game_id

    games[game_id] = create_game(scenario)

    return jsonify(game_state(games[game_id]))


@app.route("/api/reveal", methods=["POST"])
def api_reveal():
    game = get_game()
    game["reveal"] = not game["reveal"]

    return jsonify(game_state(game))


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)