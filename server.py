import socket
import threading
import json
import time

HOST = "127.0.0.1"
PORT = 5000


class GameState:
    def __init__(self):
        self.clients = {}
        self.player_conns = {}
        self.boards = {}
        self.current_turn = 1
        self.game_active = False


state = GameState()
lock = threading.Lock()


def broadcast(msg):
    msg = json.dumps(msg) + "\n"
    for conn in list(state.clients.keys()):
        try:
            conn.sendall(msg.encode())
        except:
            pass


def send_to(player, msg):
    conn = state.player_conns.get(player)

    if not conn:
        return

    msg = json.dumps(msg) + "\n"

    try:
        conn.sendall(msg.encode())
    except:
        pass


def check_game_over(player):
    board = state.boards[player]

    for row in board:
        if 1 in row:
            return False

    return True


def handle_client(conn, addr, player):
    print(f"Player {player} connected from {addr}")

    send_to(player, {
        "action": "assign_player",
        "payload": {"player_num": player}
    })

    buffer = ""

    while True:

        try:
            data = conn.recv(1024).decode()

            if not data:
                break

            buffer += data

            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)

                msg = json.loads(line)

                process_message(player, msg)

        except:
            break

    print(f"Player {player} disconnected")
    conn.close()


def process_message(player, msg):

    action = msg.get("action")
    payload = msg.get("payload", {})

    with lock:

        if action == "submit_board":

            state.boards[player] = payload["board"]

            if len(state.boards) == 2 and not state.game_active:

                state.game_active = True

                broadcast({"action": "game_start", "payload": {}})

                broadcast({
                    "action": "turn_update",
                    "payload": {"current_turn": state.current_turn}
                })

        elif action == "attack":

            if player != state.current_turn:
                return

            x = payload["x"]
            y = payload["y"]

            opponent = 2 if player == 1 else 1

            board = state.boards[opponent]

            cell = board[y][x]

            if cell == 0:
                board[y][x] = 2
                result = "Miss"

            elif cell == 1:
                board[y][x] = 3
                result = "Hit"

            else:
                return

            game_over = check_game_over(opponent)

            broadcast({
                "action": "attack_result",
                "payload": {
                    "x": x,
                    "y": y,
                    "result": result,
                    "attacker": player,
                    "game_over": game_over,
                    "winner": player if game_over else None
                }
            })

            if game_over:
                state.game_active = False
                return

            if result == "Miss":
                state.current_turn = opponent

            broadcast({
                "action": "turn_update",
                "payload": {"current_turn": state.current_turn}
            })


def main():

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server.bind((HOST, PORT))
    server.listen(2)

    print("Server started")

    players = 0

    while players < 2:

        conn, addr = server.accept()

        players += 1

        state.clients[conn] = players
        state.player_conns[players] = conn

        threading.Thread(
            target=handle_client,
            args=(conn, addr, players),
            daemon=True
        ).start()

    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
    