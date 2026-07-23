#!/usr/bin/env python3
import sys
import time
import random
from typing import List, Tuple, Optional, Set, Dict

class Piece:
    def __init__(self, piece_type: str, color: str):
        self.piece_type = piece_type.upper()
        self.color = color  # 'red' or 'blue'
        
    def __str__(self):
        return self.piece_type if self.color == 'red' else self.piece_type.lower()
    
    def __repr__(self):
        return f"{self.color[0].upper()}{self.piece_type}"

class Board:
    def __init__(self):
        self.board = [[None for _ in range(8)] for _ in range(8)]
        self.captured = {'red': [], 'blue': []}
        self.move_count = 0
    
    def setup_from_sequence(self, red_seq: str, blue_seq: str):
        """Setup board from starting sequences"""
        # Place red pieces on rows 0-1 (a-b)
        for i, piece_char in enumerate(red_seq):
            row = i // 8
            col = i % 8
            self.board[row][col] = Piece(piece_char, 'red')
        
        # Place blue pieces on rows 6-7 (g-h)  
        for i, piece_char in enumerate(blue_seq):
            row = 6 + i // 8
            col = i % 8
            self.board[row][col] = Piece(piece_char.upper(), 'blue')
    
    def get_piece(self, row: int, col: int) -> Optional[Piece]:
        if 0 <= row < 8 and 0 <= col < 8:
            return self.board[row][col]
        return None
    
    def set_piece(self, row: int, col: int, piece: Optional[Piece]):
        if 0 <= row < 8 and 0 <= col < 8:
            self.board[row][col] = piece
    
    def is_empty(self, row: int, col: int) -> bool:
        return 0 <= row < 8 and 0 <= col < 8 and self.board[row][col] is None
    
    def find_wazir(self, color: str) -> Optional[Tuple[int, int]]:
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece and piece.piece_type == 'W' and piece.color == color:
                    return (row, col)
        return None
    
    def copy(self):
        new_board = Board()
        new_board.board = [[self.board[i][j] for j in range(8)] for i in range(8)]
        new_board.captured = {'red': self.captured['red'][:], 'blue': self.captured['blue'][:]}
        new_board.move_count = self.move_count
        return new_board

class MoveGenerator:
    @staticmethod
    def get_piece_moves(board: Board, row: int, col: int) -> List[Tuple[int, int]]:
        piece = board.get_piece(row, col)
        if not piece:
            return []
        
        moves = []
        piece_type = piece.piece_type
        
        if piece_type == 'W':  # Wazir: 1 step orthogonally
            for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 8 and 0 <= new_col < 8:
                    target = board.get_piece(new_row, new_col)
                    if not target or target.color != piece.color:
                        moves.append((new_row, new_col))
        
        elif piece_type == 'N':  # Knight: 1,2 moves
            knight_moves = [(1, 2), (1, -2), (-1, 2), (-1, -2), 
                           (2, 1), (2, -1), (-2, 1), (-2, -1)]
            for dr, dc in knight_moves:
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 8 and 0 <= new_col < 8:
                    target = board.get_piece(new_row, new_col)
                    if not target or target.color != piece.color:
                        moves.append((new_row, new_col))
        
        elif piece_type == 'F':  # Ferz: 1 step diagonally
            for dr, dc in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 8 and 0 <= new_col < 8:
                    target = board.get_piece(new_row, new_col)
                    if not target or target.color != piece.color:
                        moves.append((new_row, new_col))
        
        elif piece_type == 'D':  # Dabbaba: 2 steps orthogonally
            for dr, dc in [(0, 2), (0, -2), (2, 0), (-2, 0)]:
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 8 and 0 <= new_col < 8:
                    target = board.get_piece(new_row, new_col)
                    if not target or target.color != piece.color:
                        moves.append((new_row, new_col))
        
        elif piece_type == 'A':  # Alfil: 2 steps diagonally
            for dr, dc in [(2, 2), (2, -2), (-2, 2), (-2, -2)]:
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 8 and 0 <= new_col < 8:
                    target = board.get_piece(new_row, new_col)
                    if not target or target.color != piece.color:
                        moves.append((new_row, new_col))
        
        return moves
    
    @staticmethod
    def get_all_moves(board: Board, color: str) -> List[str]:
        moves = []
        
        # Regular piece moves
        for row in range(8):
            for col in range(8):
                piece = board.get_piece(row, col)
                if piece and piece.color == color:
                    piece_moves = MoveGenerator.get_piece_moves(board, row, col)
                    for new_row, new_col in piece_moves:
                        from_square = chr(ord('a') + row) + str(col + 1)
                        to_square = chr(ord('a') + new_row) + str(new_col + 1)
                        moves.append(from_square + to_square)
        
        # Revival moves
        for piece_type in board.captured[color]:
            piece_char = piece_type if color == 'red' else piece_type.lower()
            for row in range(8):
                for col in range(8):
                    if board.is_empty(row, col):
                        square = chr(ord('a') + row) + str(col + 1)
                        moves.append(piece_char + square)
        
        return moves

class GameEngine:
    def __init__(self):
        self.board = Board()
        self.current_player = 'red'
        self.red_sequence = ""
        self.blue_sequence = ""
    
    def make_move(self, move: str) -> bool:
        """Execute a move and return True if successful"""
        if len(move) == 4:  # Regular move
            from_square, to_square = move[:2], move[2:]
            from_row, from_col = ord(from_square[0]) - ord('a'), int(from_square[1]) - 1
            to_row, to_col = ord(to_square[0]) - ord('a'), int(to_square[1]) - 1
            
            piece = self.board.get_piece(from_row, from_col)
            if not piece or piece.color != self.current_player:
                return False
            
            # Check if move is legal
            legal_moves = MoveGenerator.get_piece_moves(self.board, from_row, from_col)
            if (to_row, to_col) not in legal_moves:
                return False
            
            # Capture if there's an enemy piece
            target = self.board.get_piece(to_row, to_col)
            if target:
                self.board.captured[self.current_player].append(target.piece_type)
            
            # Make the move
            self.board.set_piece(to_row, to_col, piece)
            self.board.set_piece(from_row, from_col, None)
            
        elif len(move) == 3:  # Revival move
            piece_char, square = move[0], move[1:]
            piece_type = piece_char.upper()
            color = 'red' if piece_char.isupper() else 'blue'
            
            if color != self.current_player:
                return False
            
            if piece_type not in self.board.captured[color]:
                return False
            
            row, col = ord(square[0]) - ord('a'), int(square[1]) - 1
            if not self.board.is_empty(row, col):
                return False
            
            # Place the piece
            self.board.captured[color].remove(piece_type)
            self.board.set_piece(row, col, Piece(piece_type, color))
        
        else:
            return False
        
        self.board.move_count += 1
        self.current_player = 'blue' if self.current_player == 'red' else 'red'
        return True
    
    def is_game_over(self) -> Tuple[bool, Optional[str]]:
        """Check if game is over, return (is_over, winner)"""
        red_wazir = self.board.find_wazir('red')
        blue_wazir = self.board.find_wazir('blue')
        
        if not red_wazir:
            return True, 'blue'
        if not blue_wazir:
            return True, 'red'
        if self.board.move_count >= 102:
            return True, None  # Draw
        
        return False, None

class SimpleAI:
    def __init__(self, color: str):
        self.color = color
        self.opponent = 'blue' if color == 'red' else 'red'
        self.piece_values = {'W': 1000, 'N': 350, 'F': 300, 'D': 200, 'A': 150}
    
    def evaluate_move(self, engine: GameEngine, move: str) -> int:
        """Quick evaluation of a move"""
        # Create copy and try move
        new_engine = GameEngine()
        new_engine.board = engine.board.copy()
        new_engine.current_player = engine.current_player
        new_engine.red_sequence = engine.red_sequence
        new_engine.blue_sequence = engine.blue_sequence
        
        if not new_engine.make_move(move):
            return -1000000  # Illegal move
        
        # Check immediate win
        game_over, winner = new_engine.is_game_over()
        if winner == self.color:
            return 1000000
        elif winner == self.opponent:
            return -1000000
        
        score = 0
        
        # Material count
        for row in range(8):
            for col in range(8):
                piece = new_engine.board.get_piece(row, col)
                if piece:
                    value = self.piece_values[piece.piece_type]
                    if piece.color == self.color:
                        score += value
                    else:
                        score -= value
        
        # Captured pieces
        for piece_type in new_engine.board.captured[self.color]:
            score += self.piece_values[piece_type] // 2
        for piece_type in new_engine.board.captured[self.opponent]:
            score -= self.piece_values[piece_type] // 2
        
        # Mobility
        my_moves = len(MoveGenerator.get_all_moves(new_engine.board, self.color))
        opp_moves = len(MoveGenerator.get_all_moves(new_engine.board, self.opponent))
        score += (my_moves - opp_moves) * 2
        
        return score
    
    def get_best_move(self, engine: GameEngine) -> str:
        """Get best move using simple evaluation"""
        legal_moves = MoveGenerator.get_all_moves(engine.board, self.color)
        if not legal_moves:
            return "Quit"
        
        # Check for immediate wins first
        for move in legal_moves:
            new_engine = GameEngine()
            new_engine.board = engine.board.copy()
            new_engine.current_player = engine.current_player
            new_engine.red_sequence = engine.red_sequence
            new_engine.blue_sequence = engine.blue_sequence
            
            if new_engine.make_move(move):
                game_over, winner = new_engine.is_game_over()
                if winner == self.color:
                    return move  # Winning move!
        
        # Evaluate all moves quickly
        best_move = legal_moves[0]
        best_score = float('-inf')
        
        for move in legal_moves:
            score = self.evaluate_move(engine, move)
            if score > best_score:
                best_score = score
                best_move = move
        
        return best_move
    
    def get_starting_sequence(self) -> str:
        """Generate starting sequence"""
        if self.color == 'red':
            return "WNFFDDDDAAAAAAAA"  # Standard arrangement
        else:
            return "wnffddddaaaaaaaa"  # Standard arrangement

def main():
    my_color = None
    engine = None
    ai = None
    
    try:
        while True:
            line = input().strip()
            
            if line == "Start":
                # We are Red player
                my_color = 'red'
                engine = GameEngine()
                ai = SimpleAI(my_color)
                
                # Generate starting sequence
                sequence = ai.get_starting_sequence()
                engine.red_sequence = sequence
                print(sequence)
                sys.stdout.flush()
            
            elif line == "Quit":
                break
            
            elif my_color is None:
                # We are Blue player, received Red's starting sequence
                my_color = 'blue'
                engine = GameEngine()
                ai = SimpleAI(my_color)
                
                engine.red_sequence = line
                
                # Generate our starting sequence
                sequence = ai.get_starting_sequence()
                engine.blue_sequence = sequence
                print(sequence)
                sys.stdout.flush()
                
                # Setup board
                engine.board.setup_from_sequence(engine.red_sequence, engine.blue_sequence)
                engine.current_player = 'red'  # Red moves first after setup
            
            elif len(engine.red_sequence) > 0 and len(engine.blue_sequence) == 0:
                # We are Red, received Blue's starting sequence
                engine.blue_sequence = line
                
                # Setup board
                engine.board.setup_from_sequence(engine.red_sequence, engine.blue_sequence)
                engine.current_player = 'red'  # Red moves first
                
                # Generate our first move
                move = ai.get_best_move(engine)
                print(move)
                sys.stdout.flush()
                
                if move != "Quit":
                    engine.make_move(move)
            
            else:
                # Regular game move
                if engine.make_move(line):
                    # Check if game is over
                    game_over, winner = engine.is_game_over()
                    if game_over:
                        break
                    
                    # Generate our move
                    move = ai.get_best_move(engine)
                    print(move)
                    sys.stdout.flush()
                    
                    if move == "Quit":
                        break
                    
                    engine.make_move(move)
                    
                    # Check if game is over after our move
                    game_over, winner = engine.is_game_over()
                    if game_over:
                        break
                else:
                    # Invalid move received
                    break
    
    except EOFError:
        pass
    except Exception:
        # On any error, quit gracefully
        try:
            print("Quit")
            sys.stdout.flush()
        except:
            pass

if __name__ == "__main__":
    main()