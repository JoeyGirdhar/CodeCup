#!/usr/bin/env python3
"""
Zero Point One Bot - Back to Basics Version
Focus: Absolute correctness in move generation and legality
"""

import sys
import time

class ZeroPointOneBot:
    def __init__(self):
        self.board = [['' for _ in range(8)] for _ in range(8)]
        self.my_color = None
        self.captured_pieces = []  # Pieces I've captured that I can revive
        self.move_count = 0
        
    def pos_to_coords(self, pos):
        """Convert position like 'a1' to (row, col) coordinates"""
        if len(pos) != 2:
            return None
        col = ord(pos[0]) - ord('a')
        row = int(pos[1]) - 1
        if 0 <= row < 8 and 0 <= col < 8:
            return (row, col)
        return None
    
    def coords_to_pos(self, row, col):
        """Convert (row, col) to position like 'a1'"""
        if 0 <= row < 8 and 0 <= col < 8:
            return chr(ord('a') + col) + str(row + 1)
        return None
    
    def setup_initial_board(self, red_setup, blue_setup):
        """Set up the board with initial piece placement"""
        # Clear board
        self.board = [['' for _ in range(8)] for _ in range(8)]
        
        # Place Red pieces (rows 0 and 1)
        red_pieces = list(red_setup)
        for col in range(8):
            self.board[0][col] = red_pieces[col]  # Row a
            self.board[1][col] = red_pieces[col + 8]  # Row b
            
        # Place Blue pieces (rows 6 and 7) 
        blue_pieces = list(blue_setup)
        for col in range(8):
            self.board[6][col] = blue_pieces[col]  # Row g
            self.board[7][col] = blue_pieces[col + 8]  # Row h
    
    def get_piece_moves(self, piece, row, col):
        """Get all possible moves for a piece at given position"""
        moves = []
        piece_type = piece.lower()
        
        if piece_type == 'w':  # Wazir: 1 square orthogonally
            directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            for dr, dc in directions:
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 8 and 0 <= new_col < 8:
                    moves.append((new_row, new_col))
                    
        elif piece_type == 'n':  # Knight: L-shaped moves
            knight_moves = [(2, 1), (2, -1), (-2, 1), (-2, -1),
                           (1, 2), (1, -2), (-1, 2), (-1, -2)]
            for dr, dc in knight_moves:
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 8 and 0 <= new_col < 8:
                    moves.append((new_row, new_col))
                    
        elif piece_type == 'f':  # Ferz: 1 square diagonally
            directions = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
            for dr, dc in directions:
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 8 and 0 <= new_col < 8:
                    moves.append((new_row, new_col))
                    
        elif piece_type == 'd':  # Dabbaba: 2 squares orthogonally
            directions = [(0, 2), (0, -2), (2, 0), (-2, 0)]
            for dr, dc in directions:
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 8 and 0 <= new_col < 8:
                    moves.append((new_row, new_col))
                    
        elif piece_type == 'a':  # Alfil: 2 squares diagonally
            directions = [(2, 2), (2, -2), (-2, 2), (-2, -2)]
            for dr, dc in directions:
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < 8 and 0 <= new_col < 8:
                    moves.append((new_row, new_col))
        
        return moves
    
    def is_my_piece(self, piece):
        """Check if piece belongs to me"""
        if self.my_color == 'red':
            return piece.isupper()
        else:
            return piece.islower()
    
    def is_enemy_piece(self, piece):
        """Check if piece belongs to opponent"""
        if self.my_color == 'red':
            return piece.islower()
        else:
            return piece.isupper()
    
    def generate_regular_moves(self):
        """Generate all regular piece moves"""
        moves = []
        
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if piece and self.is_my_piece(piece):
                    possible_moves = self.get_piece_moves(piece, row, col)
                    
                    for new_row, new_col in possible_moves:
                        target_piece = self.board[new_row][new_col]
                        
                        # Can move to empty square or capture enemy piece
                        if not target_piece or self.is_enemy_piece(target_piece):
                            from_pos = self.coords_to_pos(row, col)
                            to_pos = self.coords_to_pos(new_row, new_col)
                            if from_pos and to_pos:
                                moves.append(f"{from_pos}{to_pos}")
        
        return moves
    
    def generate_revival_moves(self):
        """Generate moves for reviving captured pieces"""
        moves = []
        
        if not self.captured_pieces:
            return moves
        
        # Find all empty squares
        for row in range(8):
            for col in range(8):
                if not self.board[row][col]:  # Empty square
                    pos = self.coords_to_pos(row, col)
                    if pos:
                        # Can place any captured piece here
                        for piece in self.captured_pieces:
                            moves.append(f"{piece}{pos}")
        
        return moves
    
    def apply_move(self, move_str):
        """Apply a move to the board"""
        if len(move_str) == 3:  # Revival move like "Df8"
            piece = move_str[0]
            pos = move_str[1:3]
            coords = self.pos_to_coords(pos)
            if coords and piece in self.captured_pieces:
                row, col = coords
                self.board[row][col] = piece
                self.captured_pieces.remove(piece)
                
        elif len(move_str) == 4:  # Regular move like "b5d3"
            from_pos = move_str[:2]
            to_pos = move_str[2:4]
            from_coords = self.pos_to_coords(from_pos)
            to_coords = self.pos_to_coords(to_pos)
            
            if from_coords and to_coords:
                from_row, from_col = from_coords
                to_row, to_col = to_coords
                
                # Check if there's a piece to capture
                captured_piece = self.board[to_row][to_col]
                if captured_piece and self.is_enemy_piece(captured_piece):
                    self.captured_pieces.append(captured_piece)
                
                # Move the piece
                self.board[to_row][to_col] = self.board[from_row][from_col]
                self.board[from_row][from_col] = ''
    
    def apply_opponent_move(self, move_str):
        """Apply opponent's move to the board"""
        if len(move_str) == 3:  # Revival move
            piece = move_str[0]
            pos = move_str[1:3]
            coords = self.pos_to_coords(pos)
            if coords:
                row, col = coords
                self.board[row][col] = piece
                
        elif len(move_str) == 4:  # Regular move
            from_pos = move_str[:2]
            to_pos = move_str[2:4]
            from_coords = self.pos_to_coords(from_pos)
            to_coords = self.pos_to_coords(to_pos)
            
            if from_coords and to_coords:
                from_row, from_col = from_coords
                to_row, to_col = to_coords
                
                # Move the piece
                self.board[to_row][to_col] = self.board[from_row][from_col]
                self.board[from_row][from_col] = ''
    
    def find_best_move(self):
        """Find the best move - prioritizing captures, then regular moves"""
        regular_moves = self.generate_regular_moves()
        revival_moves = self.generate_revival_moves()
        
        all_moves = regular_moves + revival_moves
        
        if not all_moves:
            # This should never happen in a proper game
            return "a1a1"  # Fallback
        
        # Simple strategy: prioritize captures
        for move in regular_moves:
            if len(move) == 4:
                to_pos = move[2:4]
                to_coords = self.pos_to_coords(to_pos)
                if to_coords:
                    row, col = to_coords
                    target_piece = self.board[row][col]
                    if target_piece and self.is_enemy_piece(target_piece):
                        # This is a capture - prioritize it
                        return move
        
        # No captures available, return first legal move
        return all_moves[0]
    
    def run(self):
        """Main bot loop"""
        first_line = input().strip()
        
        if first_line == "Start":
            # I am Red player
            self.my_color = 'red'
            # Output my setup
            print("WNFFDDDDAAAAAAAA", flush=True)
            
            # Get Blue's setup
            blue_setup = input().strip()
            self.setup_initial_board("WNFFDDDDAAAAAAAA", blue_setup)
            
        else:
            # I am Blue player, first_line is Red's setup
            self.my_color = 'blue'
            red_setup = first_line
            
            # Output my setup
            print("wnffddddaaaaaaaa", flush=True)
            self.setup_initial_board(red_setup, "wnffddddaaaaaaaa")
        
        # Main game loop
        while True:
            try:
                if self.my_color == 'red' and self.move_count == 0:
                    # Red makes first move
                    pass
                else:
                    # Wait for opponent's move
                    opponent_move = input().strip()
                    if opponent_move == "Quit":
                        break
                    self.apply_opponent_move(opponent_move)
                
                # Find and make my move
                my_move = self.find_best_move()
                print(my_move, flush=True)
                self.apply_move(my_move)
                self.move_count += 1
                
            except EOFError:
                break

if __name__ == "__main__":
    bot = ZeroPointOneBot()
    bot.run()