import socket
import threading
import json
import random
import tkinter as tk

HOST = "10.45.169.110"
PORT = 5000

ROWS = "ABCDEFGHIJ"
SHIP_SHAPES = [

# Patrol Boat
[
 [1,1],
 [1,1]
],

# Destroyer
[
 [1,1,1]
],

# Submarine
[
 [0,1,0],
 [1,1,1]
],

# Battleship
[
 [1,1,1,1],
 [1,1,1,1]
],

# Aircraft Carrier
[
 [0,0,1,1,1],
 [1,1,1,1,1,1]
]

]

SHIP_NAMES = [
    "Patrol Boat",
    "Destroyer",
    "Submarine",
    "Battleship",
    "Aircraft Carrier"
]

def rotate(shape):
    return list(zip(*shape[::-1]))


class GameUI:

    def __init__(self, attack_callback, randomize_callback, confirm_callback):

        self.attack_callback = attack_callback

        self.root = tk.Tk()
        self.root.title("Battleship Multiplayer")
        self.root.configure(bg="#121212")

        title = tk.Label(
            self.root,
            text="⚓ Battleship Multiplayer ⚓",
            font=("Segoe UI", 20, "bold"),
            bg="#121212",
            fg="white"
        )
        title.pack(pady=10)

        self.status = tk.Label(
            self.root,
            text="Randomize ships then press Play",
            font=("Segoe UI", 14, "bold"),
            fg="#00e676",
            bg="#121212"
        )
        self.status.pack()

        boards = tk.Frame(self.root, bg="#121212")
        boards.pack(pady=10)

        self.my_cells = []
        self.radar_cells = []

        self.build_board(boards, "YOUR BOARD", True)
        self.build_board(boards, "RADAR", False)

        controls = tk.Frame(self.root, bg="#121212")
        controls.pack(pady=10)

        tk.Button(
            controls,
            text="🎲 Randomize Ships",
            font=("Segoe UI", 12, "bold"),
            command=randomize_callback,
            bg="#ffa000",
            fg="white"
        ).pack(side=tk.LEFT, padx=10)

        tk.Button(
            controls,
            text="▶ Play",
            font=("Segoe UI", 12, "bold"),
            command=confirm_callback,
            bg="#00c853",
            fg="white"
        ).pack(side=tk.LEFT)

        # Ship legend below controls
        self.build_ship_legend()

    def build_board(self, parent, title, myboard):

        frame = tk.Frame(parent, bg="#121212")
        frame.pack(side=tk.LEFT, padx=20)

        tk.Label(
            frame,
            text=title,
            fg="white",
            bg="#121212"
        ).pack()

        grid = tk.Frame(frame, bg="#121212")
        grid.pack()

        for i in range(10):
            tk.Label(grid, text=i, fg="white", bg="#121212").grid(row=0, column=i+1)

        for y in range(10):

            tk.Label(grid, text=ROWS[y], fg="white", bg="#121212").grid(row=y+1, column=0)

            row = []

            for x in range(10):

                if myboard:

                    cell = tk.Label(
                        grid,
                        width=3,
                        height=1,
                        bg="#4fc3f7",
                        relief="ridge",
                        bd=2
                    )

                else:

                    cell = tk.Button(
                        grid,
                        width=3,
                        height=1,
                        bg="#4fc3f7",
                        relief="ridge",
                        bd=2,
                        command=lambda x=x, y=y: self.attack_callback(x, y)
                    )

                cell.grid(row=y+1, column=x+1)

                row.append(cell)

            if myboard:
                self.my_cells.append(row)
            else:
                self.radar_cells.append(row)

    def build_ship_legend(self):

        legend_frame = tk.Frame(self.root, bg="#121212")
        legend_frame.pack(pady=10)

        tk.Label(
            legend_frame,
            text="SHIP SHAPES",
            font=("Segoe UI", 13, "bold"),
            fg="#ffa000",
            bg="#121212"
        ).pack(pady=(0, 6))

        ships_row = tk.Frame(legend_frame, bg="#121212")
        ships_row.pack()

        CELL_SIZE = 18

        for idx, shape in enumerate(SHIP_SHAPES):

            ship_frame = tk.Frame(ships_row, bg="#121212", padx=12)
            ship_frame.pack(side=tk.LEFT)

            tk.Label(
                ship_frame,
                text=SHIP_NAMES[idx],
                font=("Segoe UI", 9, "bold"),
                fg="white",
                bg="#121212"
            ).pack()

            canvas = tk.Canvas(
                ship_frame,
                bg="#121212",
                highlightthickness=0,
                width=len(shape[0]) * CELL_SIZE,
                height=len(shape) * CELL_SIZE
            )
            canvas.pack()

            for ry, row in enumerate(shape):
                for rx, cell in enumerate(row):
                    if cell:
                        canvas.create_rectangle(
                            rx * CELL_SIZE,
                            ry * CELL_SIZE,
                            rx * CELL_SIZE + CELL_SIZE - 2,
                            ry * CELL_SIZE + CELL_SIZE - 2,
                            fill="#37474F",
                            outline="#90a4ae"
                        )

    def update_boards(self, my_board, radar_board):

        for y in range(10):
            for x in range(10):

                val = my_board[y][x]

                color = "#4fc3f7"

                if val == 1:
                    color = "#37474F"

                if val == 2:
                    color = "#ffffff"

                if val == 3:
                    color = "#ff1744"

                self.my_cells[y][x].config(bg=color)

                val = radar_board[y][x]

                color = "#4fc3f7"

                if val == 2:
                    color = "#ffffff"

                if val == 3:
                    color = "#ff1744"

                self.radar_cells[y][x].config(bg=color)

        self.root.update()

    def set_status(self, text):
        self.status.config(text=text)
        self.root.update()

    def show_game_over(self, winner_num, my_num):

        overlay = tk.Toplevel(self.root)
        overlay.title("Game Over")
        overlay.configure(bg="#121212")
        overlay.geometry("360x180")
        overlay.resizable(False, False)

        if winner_num == my_num:
            msg = "🏆 YOU WON!"
            color = "#00e676"
        else:
            msg = f"💀 Player {winner_num} Won!"
            color = "#ff1744"

        tk.Label(
            overlay,
            text="GAME OVER",
            font=("Segoe UI", 16, "bold"),
            fg="white",
            bg="#121212"
        ).pack(pady=(24, 4))

        tk.Label(
            overlay,
            text=msg,
            font=("Segoe UI", 22, "bold"),
            fg=color,
            bg="#121212"
        ).pack()

        tk.Button(
            overlay,
            text="Close",
            font=("Segoe UI", 11),
            bg="#37474F",
            fg="white",
            command=overlay.destroy
        ).pack(pady=16)

        overlay.grab_set()
        self.root.update()


class BattleshipClient:

    def __init__(self):

        self.player_num = None
        self.my_turn = False
        self.board_locked = False

        self.my_board = [[0]*10 for _ in range(10)]
        self.radar_board = [[0]*10 for _ in range(10)]

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        self.ui = GameUI(
            self.attack_cell,
            self.randomize_ships,
            self.confirm_board
        )

    def clear_board(self):
        self.my_board = [[0]*10 for _ in range(10)]

    def cell_has_neighbor(self, x, y):
        for ny in range(y-1, y+2):
            for nx in range(x-1, x+2):
                if 0 <= nx < 10 and 0 <= ny < 10:
                    if self.my_board[ny][nx] == 1:
                        return True
        return False

    def place_ship_random(self, shape):

        placed = False

        while not placed:

            s = shape

            if random.choice([True, False]):
                s = rotate(s)

            h = len(s)
            w = len(s[0])

            x = random.randint(0, 10-w)
            y = random.randint(0, 10-h)

            valid = True

            for dy in range(h):
                for dx in range(w):

                    if not s[dy][dx]:
                        continue

                    bx = x + dx
                    by = y + dy

                    if self.my_board[by][bx] != 0:
                        valid = False
                        break

                    if self.cell_has_neighbor(bx, by):
                        valid = False
                        break

                if not valid:
                    break

            if not valid:
                continue

            for dy in range(h):
                for dx in range(w):
                    if s[dy][dx]:
                        self.my_board[y+dy][x+dx] = 1

            placed = True

    def randomize_ships(self):

        if self.board_locked:
            return

        self.clear_board()

        for ship in SHIP_SHAPES:
            self.place_ship_random(ship)

        self.ui.update_boards(self.my_board, self.radar_board)

    def confirm_board(self):

        if self.board_locked:
            return

        self.board_locked = True

        self.ui.set_status("Waiting for opponent...")

        self.send({
            "action": "submit_board",
            "payload": {"board": self.my_board}
        })

    def connect(self):

        self.sock.connect((HOST, PORT))

        threading.Thread(
            target=self.receive_messages,
            daemon=True
        ).start()

    def send(self, msg):

        data = json.dumps(msg) + "\n"
        self.sock.sendall(data.encode())

    def attack_cell(self, x, y):

        if not self.my_turn:
            return

        self.send({
            "action": "attack",
            "payload": {"x": x, "y": y}
        })

        self.my_turn = False

    def process(self, msg):

        action = msg["action"]
        payload = msg["payload"]

        if action == "assign_player":

            self.player_num = payload["player_num"]

        elif action == "game_start":

            self.ui.set_status("Game Started")

        elif action == "turn_update":

            turn = payload["current_turn"]

            self.my_turn = (turn == self.player_num)

            if self.my_turn:
                self.ui.set_status("YOUR TURN")
            else:
                self.ui.set_status("Opponent Turn")

        elif action == "attack_result":

            x = payload["x"]
            y = payload["y"]
            attacker = payload["attacker"]

            if attacker == self.player_num:

                if payload["result"] == "Hit":
                    self.radar_board[y][x] = 3
                else:
                    self.radar_board[y][x] = 2

            else:

                if payload["result"] == "Hit":
                    self.my_board[y][x] = 3
                else:
                    self.my_board[y][x] = 2

            self.ui.update_boards(self.my_board, self.radar_board)

            # Handle game over
            if payload.get("game_over"):
                winner = payload.get("winner")
                self.my_turn = False
                self.ui.set_status(
                    f"🏆 You Won!" if winner == self.player_num else f"💀 Player {winner} Won!"
                )
                self.ui.show_game_over(winner, self.player_num)

    def receive_messages(self):

        buffer = ""

        while True:

            data = self.sock.recv(1024).decode()

            if not data:
                break

            buffer += data

            while "\n" in buffer:

                line, buffer = buffer.split("\n", 1)

                msg = json.loads(line)

                self.process(msg)


if __name__ == "__main__":

    client = BattleshipClient()
    client.connect()
    client.ui.root.mainloop()