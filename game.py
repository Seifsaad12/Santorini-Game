"""Basic Santorini game rules. Only ordinary Python lists, dictionaries and functions.

Member 1: board, workers, state and display.
Member 2: legal moves, building and complete-turn rules.
"""

BOARD_SIZE = 5
PLAYERS = ["human", "ai"]


# ========================= MEMBER 1: GAME STATE =========================

def create_game():
    board = []
    for i in range(BOARD_SIZE):
        board.append([0, 0, 0, 0, 0])

    workers = {
        "human": [None, None],
        "ai": [None, None]
    }

    return {
        "board": board,
        "workers": workers,
        "current_player": "human",
        "winner": None
    }


def copy_game(game):
    """Make independent copies so simulated AI moves never change the real game."""
    new_board = []
    for row in game["board"]:
        new_board.append(row[:])

    new_workers = {
        "human": game["workers"]["human"][:],
        "ai": game["workers"]["ai"][:]
    }
    return {
        "board": new_board,
        "workers": new_workers,
        "current_player": game["current_player"],
        "winner": game["winner"]
    }


def in_board(row, col):
    return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE


def setup_complete(game):
    for player in PLAYERS:
        for position in game["workers"][player]:
            if position is None:
                return False
    return True


def is_occupied(game, row, col):
    for positions in game["workers"].values():
        if (row, col) in positions:
            return True
    return False


def place_worker(game, player, worker_number, row, col):
    if player not in PLAYERS or worker_number not in [0, 1]:
        return False
    if game["winner"] is not None or not in_board(row, col):
        return False
    if game["board"][row][col] == 4 or is_occupied(game, row, col):
        return False
    if game["workers"][player][worker_number] is not None:
        return False

    game["workers"][player][worker_number] = (row, col)
    return True


def show_board(game):
    """Show workers (H1/H2/A1/A2), otherwise show building levels (0..4)."""
    print("       0   1   2   3   4")
    for row in range(BOARD_SIZE):
        print("   " + str(row) + " ", end="")
        for col in range(BOARD_SIZE):
            cell = str(game["board"][row][col])
            for player in PLAYERS:
                for worker_number in range(2):
                    if game["workers"][player][worker_number] == (row, col):
                        if player == "human":
                            cell = "H" + str(worker_number + 1)
                        else:
                            cell = "A" + str(worker_number + 1)
            print(f"{cell:>3} ", end="")
        print()
    print("   H = Human, A = AI, 4 = Dome")


# ========================= MEMBER 2: GAME RULES =========================

def get_legal_moves(game, player, worker_number):
    if player not in PLAYERS or worker_number not in [0, 1]:
        return []

    position = game["workers"][player][worker_number]
    if position is None:
        return []

    row, col = position
    board = game["board"]
    current_height = board[row][col]
    legal_moves = []

    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            new_row = row + dr
            new_col = col + dc

            if not in_board(new_row, new_col):
                continue
            if is_occupied(game, new_row, new_col):
                continue

            new_height = board[new_row][new_col]
            if new_height == 4:
                continue
            if new_height > current_height + 1:
                continue
            legal_moves.append((new_row, new_col))

    return legal_moves


def move_worker(game, player, worker_number, new_row, new_col):
    """Low-level educational helper; the playable game uses play_turn()."""
    if (new_row, new_col) not in get_legal_moves(game, player, worker_number):
        return False
    game["workers"][player][worker_number] = (new_row, new_col)
    return True


def get_legal_builds(game, player, worker_number):
    if player not in PLAYERS or worker_number not in [0, 1]:
        return []
    position = game["workers"][player][worker_number]
    if position is None:
        return []

    row, col = position
    legal_builds = []
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            new_row = row + dr
            new_col = col + dc
            if not in_board(new_row, new_col):
                continue
            if is_occupied(game, new_row, new_col):
                continue
            if game["board"][new_row][new_col] == 4:
                continue
            legal_builds.append((new_row, new_col))
    return legal_builds


def build(game, player, worker_number, build_row, build_col):
    """Low-level educational helper; the playable game uses play_turn()."""
    if (build_row, build_col) not in get_legal_builds(game, player, worker_number):
        return False
    game["board"][build_row][build_col] += 1
    return True


def other_player(player):
    if player == "human":
        return "ai"
    return "human"


def is_winning_move(game, player, worker_number, destination):
    """Winning only when a worker steps UP from level 2 to level 3."""
    old_row, old_col = game["workers"][player][worker_number]
    new_row, new_col = destination
    return (game["board"][old_row][old_col] == 2 and
            game["board"][new_row][new_col] == 3)


def get_legal_turns(game, player=None):
    """Each turn is (worker_index, move_position, build_position).

    A winning move has build_position=None (it wins before building).
    For ordinary moves, there MUST be at least one legal build afterwards.
    """
    if player is None:
        player = game["current_player"]
    if player not in PLAYERS or not setup_complete(game) or game["winner"] is not None:
        return []

    legal_turns = []
    for worker_number in range(2):
        old_position = game["workers"][player][worker_number]
        moves = get_legal_moves(game, player, worker_number)
        for destination in moves:
            if is_winning_move(game, player, worker_number, destination):
                legal_turns.append((worker_number, destination, None))
                continue

            # Temporarily move only to calculate the legal builds.
            game["workers"][player][worker_number] = destination
            builds = get_legal_builds(game, player, worker_number)
            game["workers"][player][worker_number] = old_position

            for build_position in builds:
                legal_turns.append((worker_number, destination, build_position))
    return legal_turns


def has_legal_turn(game, player):
    """Faster check than creating a list of ALL full turns."""
    if player not in PLAYERS or not setup_complete(game) or game["winner"] is not None:
        return False
    for worker_number in range(2):
        old_position = game["workers"][player][worker_number]
        for destination in get_legal_moves(game, player, worker_number):
            if is_winning_move(game, player, worker_number, destination):
                return True
            game["workers"][player][worker_number] = destination
            builds = get_legal_builds(game, player, worker_number)
            game["workers"][player][worker_number] = old_position
            if builds:
                return True
    return False


def apply_turn(game, turn):
    """Apply an ALREADY validated turn. Used internally by AI on game copies."""
    worker_number, destination, build_position = turn
    player = game["current_player"]
    game["workers"][player][worker_number] = destination

    if build_position is None:
        game["winner"] = player
    else:
        build_row, build_col = build_position
        game["board"][build_row][build_col] += 1
        game["current_player"] = other_player(player)


def play_turn(game, player, worker_number, new_row, new_col,
              build_row=None, build_col=None):
    """Public, validated complete turn. Never changes state for an illegal turn."""
    if not setup_complete(game) or game["winner"] is not None:
        return False
    if player != game["current_player"]:
        return False

    destination = (new_row, new_col)
    build_position = None
    if build_row is not None and build_col is not None:
        build_position = (build_row, build_col)

    turn = (worker_number, destination, build_position)
    if turn not in get_legal_turns(game, player):
        return False

    apply_turn(game, turn)
    if game["winner"] is None and not has_legal_turn(game, game["current_player"]):
        game["winner"] = player
    return True
