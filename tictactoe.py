from games import Game, alpha_beta_cutoff_search
from games import query_player, mcts_player, alpha_beta_player, random_player
from collections import namedtuple

#define a structure to keep track of the game state
GameState = namedtuple('GameState', ['to_move', 'utility', 'board', 'moves'])

class TicTacToe(Game):
    """Play TicTacToe on an h x v board, with Max (first player) playing 'X'.
    A state has the player to move, a cached utility, a list of moves in
    the form of a list of (x, y) positions, and a board, in the form of
    a dict of {(x, y): Player} entries, where Player is 'X' or 'O'."""

    def __init__(self, h=3, v=3, k=3):
        self.h = h
        self.v = v
        self.k = k
        moves = [(x, y) for x in range(1, h + 1)
                 for y in range(1, v + 1)]
        self.initial = GameState(to_move='X', utility=0, board={}, moves=moves)

    def actions(self, state):
        """Legal moves are any square not yet taken."""
        return state.moves

    def result(self, state, move):
        if move not in state.moves:
            return state  # Illegal move has no effect
        board = state.board.copy()
        board[move] = state.to_move
        moves = list(state.moves)
        moves.remove(move)
        return GameState(to_move=('O' if state.to_move == 'X' else 'X'),
                         utility=self.compute_utility(board, move, state.to_move),
                         board=board, moves=moves)

    def utility(self, state, player):
        """Return the value to player; 1 for win, -1 for loss, 0 otherwise."""
        return state.utility if player == 'X' else -state.utility

    def terminal_test(self, state):
        """A state is terminal if it is won or there are no empty squares."""
        return state.utility != 0 or len(state.moves) == 0

    def display(self, state):
        board = state.board
        for x in range(1, self.h + 1):
            for y in range(1, self.v + 1):
                print(board.get((x, y), '.'), end=' ')
            print()

    def compute_utility(self, board, move, player):
        """If 'X' wins with this move, return 1; if 'O' wins return -1; else return 0."""
        if (self.k_in_row(board, move, player, (0, 1)) or
                self.k_in_row(board, move, player, (1, 0)) or
                self.k_in_row(board, move, player, (1, -1)) or
                self.k_in_row(board, move, player, (1, 1))):
            return +1 if player == 'X' else -1
        else:
            return 0

    def k_in_row(self, board, move, player, delta_x_y):
        """Return true if there is a line through move on board for player."""
        (delta_x, delta_y) = delta_x_y
        x, y = move
        n = 0  # n is number of moves in row
        while board.get((x, y)) == player:
            n += 1
            x, y = x + delta_x, y + delta_y
        x, y = move
        while board.get((x, y)) == player:
            n += 1
            x, y = x - delta_x, y - delta_y
        n -= 1  # Because we counted move itself twice
        return n >= self.k


def tictactoe_eval(state):
    """
    Weak heuristic evaluation function for TicTacToe.

    state.board : dictionary {(x,y): 'X' or 'O'}
    player      : player for whom we evaluate ('X' or 'O')

    Returns positive if the position favors 'X',
    negative if it favors the O.
    """
    player = state.to_move
    board = state.board
    opponent = 'O' if player == 'X' else 'X'

    lines = [
        [(1,1),(1,2),(1,3)],
        [(2,1),(2,2),(2,3)],
        [(3,1),(3,2),(3,3)],

        [(1,1),(2,1),(3,1)],
        [(1,2),(2,2),(3,2)],
        [(1,3),(2,3),(3,3)],

        [(1,1),(2,2),(3,3)],
        [(1,3),(2,2),(3,1)]
    ]

    p_score, o_score = 0,0

    for line in lines:

        p_count = 0
        o_count = 0
        empty = 0

        for square in line:
            mark = board.get(square)

            if mark == player:
                p_count += 1
            elif mark == opponent:
                o_count += 1
            else:
                empty += 1

        # ignore blocked lines
        if p_count > 0 and o_count > 0:
            continue

        if p_count == 2 and empty == 1:
            p_score += 10
        elif p_count == 1 and empty == 2:
            p_score += 1
        elif o_count == 2 and empty == 1:
            o_score += 10
        elif o_count == 1 and empty == 2:
            o_score += 1
       
    #Ensure 'O' score is always negative, as min player:
    if player == 'O':
        return o_score - p_score
    else:
        return p_score - o_score
    

def intelligent_player(game, state):
    """player that uses evaluation function in alpha-beta search from depth d onwards"""
    return alpha_beta_cutoff_search(state, game, d=6, cutoff_test=None, eval_fn=tictactoe_eval)

#Create and play the game using specific players
game = TicTacToe()
print(game.play_game(query_player, intelligent_player))
