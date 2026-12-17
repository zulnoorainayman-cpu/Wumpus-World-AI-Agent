
const board = document.getElementById("board");

let autoTimer = null;
let currentState = null;

function drawBoard(state) {
    currentState = state;
    board.innerHTML = "";

    state.cells.forEach(cell => {
        const tile = document.createElement("div");

        tile.className = `cell ${cell.status}`;

        if (cell.agent) tile.classList.add("current");
        if (cell.start) tile.classList.add("start");

        const coordinates = document.createElement("span");
        coordinates.className = "coordinates";
        coordinates.textContent = `${cell.row},${cell.col}`;

        const symbol = document.createElement("div");
        symbol.className = "symbol";

        let label = "";

        if (cell.agent) {
            symbol.textContent = "🤖";
            label = "AGENT";
        } else if (cell.gold) {
            symbol.textContent = "🧰";
            label = "GOLD";
        } else if (cell.wumpus) {
            symbol.textContent = "👹";
            label = "WUMPUS";
        } else if (cell.pit) {
            symbol.textContent = "🕳️";
            label = "PIT";
        } else if (cell.start) {
            symbol.textContent = "🚪";
            label = "START";
        } else if (cell.status === "safe") {
            symbol.textContent = "✓";
            label = "SAFE";
        } else if (cell.status === "hazard") {
            symbol.textContent = "⚠";
            label = "HAZARD?";
        } else if (cell.status === "visited") {
            symbol.textContent = "·";
            label = "VISITED";
        } else {
            symbol.textContent = "?";
            label = "UNKNOWN";
        }

        const cellLabel = document.createElement("span");
        cellLabel.className = "cell-label";
        cellLabel.textContent = label;

        tile.append(coordinates, symbol, cellLabel);
        board.appendChild(tile);
    });

    updateInformation(state);
}

function updateInformation(state) {
    document.getElementById("score").textContent = state.score;
    document.getElementById("moves").textContent = state.moves;
    document.getElementById("goldStatus").textContent =
        state.has_gold ? "Collected" : "No";
    document.getElementById("status").textContent = state.status;

    document.getElementById("breeze").textContent =
        `Breeze: ${state.sensors.breeze ? "Detected" : "Not detected"}`;

    document.getElementById("stench").textContent =
        `Stench: ${state.sensors.stench ? "Detected" : "Not detected"}`;

    document.getElementById("glitter").textContent =
        `Glitter: ${state.sensors.glitter ? "Detected" : "Not detected"}`;

    document.getElementById("bump").textContent =
        `Bump: ${state.sensors.bump ? "Yes" : "No"}`;

    document.getElementById("reason").textContent = state.reason;

    const history = document.getElementById("history");
    history.innerHTML = "";

    state.history.forEach(entry => {
        const item = document.createElement("div");
        item.className = "history-entry";
        item.textContent = entry;
        history.appendChild(item);
    });

    history.scrollTop = history.scrollHeight;

    document.getElementById("nextBtn").disabled = state.finished;
    document.getElementById("autoBtn").disabled = state.finished;
}

async function requestState(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers: { "Content-Type": "application/json" },
            ...options
        });

        if (!response.ok) {
            throw new Error("Server returned an error.");
        }

        const state = await response.json();
        drawBoard(state);
        return state;
    } catch (error) {
        alert("Could not connect to the game server. Please check that Flask is running.");
        pauseGame();
        return null;
    }
}

async function nextMove() {
    if (autoTimer) return;

    const state = await requestState("/api/step", {
        method: "POST"
    });

    if (state && state.finished) {
        pauseGame();
    }
}

function pauseGame() {
    if (autoTimer) {
        clearInterval(autoTimer);
        autoTimer = null;
    }
}

function autoPlay() {
    if (autoTimer || (currentState && currentState.finished)) return;

    autoTimer = setInterval(async () => {
        const state = await requestState("/api/step", {
            method: "POST"
        });

        if (!state || state.finished) {
            pauseGame();
        }
    }, 900);
}

async function resetGame() {
    pauseGame();

    const scenario = document.getElementById("scenario").value;

    await requestState("/api/reset", {
        method: "POST",
        body: JSON.stringify({ scenario })
    });
}

async function revealCave() {
    pauseGame();

    await requestState("/api/reveal", {
        method: "POST"
    });
}

document.getElementById("nextBtn").addEventListener("click", nextMove);
document.getElementById("autoBtn").addEventListener("click", autoPlay);
document.getElementById("pauseBtn").addEventListener("click", pauseGame);
document.getElementById("resetBtn").addEventListener("click", resetGame);
document.getElementById("revealBtn").addEventListener("click", revealCave);

document.getElementById("scenario").addEventListener("change", resetGame);

requestState("/api/state");
