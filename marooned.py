from games import Game, alpha_beta_cutoff_search
from games import query_player, mcts_player, alpha_beta_player, random_player
from collections import namedtuple

""" Name: Rishikesh 
    Description: Play Marooned on a 7x7 board. 
    Date: 6/4/26
    Reflection: I implemented the Marooned game using a GameState namedtuple to keep track of the current player, 
    utility, board state, and positions of both players. The actions method generates legal moves based on queen-like 
    movement, while the result method updates the game state after a move is made. The utility method 
    evaluates the game state for a given player, and terminal_test checks if the game has ended. 
    The intelligent_player uses alpha-beta cutoff search with a custom evaluation function that counts potential moves for both players. 
    I also set up a tournament to test the intelligent player against an MCTS player, tracking wins and draws. 
    Overall, this implementation should allow for competitive play in Marooned while adhering to the constraints of the assignment.
    The only obstacle I faced was running the tournament with 10 games resulted in a longer run time
    due to the  depth of 6 in the alpha-beta search. While running 10 games the intelligent player won 1 games, the MCTS player won 9 games."""
# Define a structure to keep track of the game state
GameState = namedtuple('GameState', ['to_move', 'utility', 'board', 'x_pos', 'o_pos'])

class Marooned(Game):
    

    def __init__(self):
        self.size = 7
        # Board is dict of (x,y) to 'blocked'
        board = {}
        self.initial = GameState(to_move='X', utility=0, board=board, x_pos=(1,1), o_pos=(7,7))

    def actions(self, state):
        """Legal moves: queen moves to empty squares, not through blocked or occupied."""
        if state.to_move == 'X':
            pos = state.x_pos
            opponent_pos = state.o_pos
        else:
            pos = state.o_pos
            opponent_pos = state.x_pos
        
        moves = []
        directions = [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]
        
        for dx, dy in directions:
            x, y = pos
            while True:
                x += dx
                y += dy
                if not (1 <= x <= self.size and 1 <= y <= self.size):
                    break
                if (x,y) == opponent_pos or state.board.get((x,y)) == 'blocked':
                    break
                # Can move here
                moves.append((x,y))
        
        return moves

    def result(self, state, move):
        if move not in self.actions(state):
            if not self.actions(state):
                # Current player has no moves, loses
                utility = -1 if state.to_move == 'X' else 1
                return state._replace(utility=utility)
            else:
                return state  # Illegal move, but shouldn't happen
        
        board = state.board.copy()
        if state.to_move == 'X':
            old_pos = state.x_pos
            new_state = GameState(to_move='O', utility=0, board=board, x_pos=move, o_pos=state.o_pos)
        else:
            old_pos = state.o_pos
            new_state = GameState(to_move='X', utility=0, board=board, x_pos=state.x_pos, o_pos=move)
        
        # Block the vacated square
        board[old_pos] = 'blocked'
        
        # Check if opponent has no moves now
        opponent_moves = self.actions(new_state)
        if not opponent_moves:
            # Opponent loses
            new_state = new_state._replace(utility=1 if state.to_move == 'X' else -1)
        
        return new_state

    def utility(self, state, player):
        #Return 1 if player wins, -1 if loses, 0 if draw
        if player == 'X':
            return state.utility
        else:
            return -state.utility

    def terminal_test(self, state):
        #Tif current player has no moves.
        return len(self.actions(state)) == 0 # or state.utility != 0

    def display(self, state):
        """Display the board. Suppressed for tournament."""
        pass # won't print the board during the tournament to save time

def intelligent_player(game, state):
    """Intelligent player using alpha-beta cutoff search with depth 6."""
    def eval_fn(s):
        def fast_moves(pos, opp_pos, board):
            count = 0
            directions = [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]
            for dx, dy in directions:
                x, y = pos
                x += dx
                y += dy
                if 1 <= x <= 7 and 1 <= y <= 7 and (x,y) != opp_pos and not board.get((x,y)):
                    count += 1
            return count
        
        # For current player, get their position and opponent's position
        player_pos = s.x_pos if s.to_move == 'X' else s.o_pos
        opp_pos = s.o_pos if s.to_move == 'X' else s.x_pos
        player_moves = fast_moves(player_pos, opp_pos, s.board)
        
        # For opponent, switch to_move
        opp_to_move = 'O' if s.to_move == 'X' else 'X'
        opp_player_pos = s.x_pos if opp_to_move == 'X' else s.o_pos
        opp_opp_pos = s.o_pos if opp_to_move == 'X' else s.x_pos
        opp_moves = fast_moves(opp_player_pos, opp_opp_pos, s.board)
        
        return player_moves - opp_moves
    # Using a depth of 6 will take some time compared to using depth of 4 and depth of 2 
    # which will cause the MCTS player to win majority of the games
    return alpha_beta_cutoff_search(state, game, d=6, eval_fn=eval_fn)

# Test line: play against query_player
# game = Marooned()
# print(game.play_game(query_player, intelligent_player))

# Tournament: 100 games against mcts_player changed it to 10 for testing purposes
def run_tournament():
    intelligent_wins = 0
    o_wins = 0
    draws = 0
    #  I can change the number of games to 100 for the actual tournament, but using 10 for testing to save time
    for i in range(10):
        game = Marooned()
        result = game.play_game(intelligent_player, mcts_player)
        if result == 1:
            intelligent_wins += 1
        elif result == -1:
            o_wins += 1
        else:
            draws += 1
    print(f"Intelligent player wins: {intelligent_wins}")
    print(f"O (MCTS) wins: {o_wins}")
    print(f"Draws: {draws}")

if __name__ == "__main__":
    run_tournament() ## Run the tournament