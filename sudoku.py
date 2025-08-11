import pygame
import sys
import random
import copy

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 540, 600  # Extra space for buttons
ROWS, COLS = 9, 9
CELL_SIZE = WIDTH // COLS
FONT = pygame.font.SysFont("comicsans", 40)
SMALL_FONT = pygame.font.SysFont("comicsans", 25)
BG_COLOR = (255, 255, 255)
LINE_COLOR = (0, 0, 0)
SELECTED_COLOR = (255, 255, 0)
NUM_COLOR = (0, 0, 0)
FIXED_COLOR = (0, 0, 128)  # Blue for fixed numbers
USER_COLOR = (128, 0, 0)   # Red for user input

# Initial empty board
board = [[0 for _ in range(9)] for _ in range(9)]
fixed = [[False for _ in range(9)] for _ in range(9)]

# Set up screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sudoku Game")

# Selected cell
selected = None

def draw_grid():
    """Drawing the Sudoku grid"""
    for i in range(ROWS + 1):
        line_thickness = 3 if i % 3 == 0 else 1
        pygame.draw.line(screen, LINE_COLOR, (0, i * CELL_SIZE), (WIDTH, i * CELL_SIZE), line_thickness)
        pygame.draw.line(screen, LINE_COLOR, (i * CELL_SIZE, 0), (i * CELL_SIZE, WIDTH), line_thickness)

def draw_numbers():
    """Drawing numbers on the board"""
    for i in range(ROWS):
        for j in range(COLS):
            if board[i][j] != 0:
                # Using different colors for fixed vs user-entered numbers
                color = FIXED_COLOR if fixed[i][j] else USER_COLOR
                num_text = FONT.render(str(board[i][j]), True, color)
                screen.blit(num_text, (j * CELL_SIZE + 20, i * CELL_SIZE + 10))

def draw_selected():
    """Highlight the selected cell"""
    if selected:
        row, col = selected
        pygame.draw.rect(screen, SELECTED_COLOR, (col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE))

def draw_buttons():
    """Draw control buttons"""
    # Solve button
    solve_rect = pygame.Rect(50, 550, 100, 40)
    pygame.draw.rect(screen, (100, 200, 100), solve_rect)
    solve_text = SMALL_FONT.render("Solve", True, (0, 0, 0))
    screen.blit(solve_text, (solve_rect.x + 25, solve_rect.y + 10))
    
    # Reset button
    reset_rect = pygame.Rect(200, 550, 100, 40)
    pygame.draw.rect(screen, (200, 100, 100), reset_rect)
    reset_text = SMALL_FONT.render("Reset", True, (0, 0, 0))
    screen.blit(reset_text, (reset_rect.x + 25, reset_rect.y + 10))
    
    # Clear button
    clear_rect = pygame.Rect(350, 550, 100, 40)
    pygame.draw.rect(screen, (200, 200, 100), clear_rect)
    clear_text = SMALL_FONT.render("Clear", True, (0, 0, 0))
    screen.blit(clear_text, (clear_rect.x + 25, clear_rect.y + 10))
    
    return solve_rect, reset_rect, clear_rect

def is_valid_move(num, row, col):
    """Check if placing num at (row, col) is valid"""
    # Check row
    for i in range(9):
        if board[row][i] == num:
            return False
    
    # Check column
    for i in range(9):
        if board[i][col] == num:
            return False
    
    # Check 3x3 box
    start_row, start_col = 3 * (row // 3), 3 * (col // 3)
    for i in range(3):
        for j in range(3):
            if board[start_row + i][start_col + j] == num:
                return False
    
    return True

def is_full():
    """Check if the board is completely filled"""
    return all(all(cell != 0 for cell in row) for row in board)

def find_empty():
    """Find an empty cell on the board"""
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                return (i, j)
    return None

def generate_complete_board():
    """Generate a complete, valid Sudoku board"""
    # Start with empty board
    temp_board = [[0 for _ in range(9)] for _ in range(9)]
    
    # Fill the board using backtracking with randomization
    def fill_board(board):
        empty = find_empty_in_board(board)
        if not empty:
            return True
        
        row, col = empty
        # Try numbers 1-9 in random order
        numbers = list(range(1, 10))
        random.shuffle(numbers)
        
        for num in numbers:
            if is_valid_in_board(board, num, row, col):
                board[row][col] = num
                if fill_board(board):
                    return True
                board[row][col] = 0
        return False
    
    fill_board(temp_board)
    return temp_board

def find_empty_in_board(board):
    """Find empty cell in any board"""
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                return (i, j)
    return None

def is_valid_in_board(board, num, row, col):
    """Check if placing num at (row, col) is valid in any board"""
    # Check row
    for i in range(9):
        if board[row][i] == num:
            return False
    
    # Check column
    for i in range(9):
        if board[i][col] == num:
            return False
    
    # Check 3x3 box
    start_row, start_col = 3 * (row // 3), 3 * (col // 3)
    for i in range(3):
        for j in range(3):
            if board[start_row + i][start_col + j] == num:
                return False
    
    return True

def create_puzzle(difficulty="medium"):
    """Create a puzzle by removing numbers from a complete board"""
    # Generate a complete board
    complete_board = generate_complete_board()
    
    # Copy the complete board
    puzzle_board = copy.deepcopy(complete_board)
    
    # Determine how many cells to remove based on difficulty
    if difficulty == "easy":
        cells_to_remove = 35  # Keep ~46 numbers
    elif difficulty == "medium":
        cells_to_remove = 45  # Keep ~36 numbers
    elif difficulty == "hard":
        cells_to_remove = 55  # Keep ~26 numbers
    else:
        cells_to_remove = 45
    
    # Get all cell positions
    all_positions = [(i, j) for i in range(9) for j in range(9)]
    random.shuffle(all_positions)
    
    # Remove numbers while ensuring puzzle remains solvable
    removed = 0
    for row, col in all_positions:
        if removed >= cells_to_remove:
            break
            
        # Store the original value
        original_value = puzzle_board[row][col]
        puzzle_board[row][col] = 0
        
        # Check if puzzle is still uniquely solvable
        temp_board = copy.deepcopy(puzzle_board)
        if has_unique_solution(temp_board):
            removed += 1
        else:
            # Restore the value if removing it makes puzzle unsolvable
            puzzle_board[row][col] = original_value
    
    return puzzle_board

def has_unique_solution(board):
    """Check if puzzle has exactly one solution"""
    solutions = []
    
    def solve_count(board, solutions):
        if len(solutions) > 1:  # More than one solution found
            return
            
        empty = find_empty_in_board(board)
        if not empty:
            solutions.append(copy.deepcopy(board))
            return
        
        row, col = empty
        for num in range(1, 10):
            if is_valid_in_board(board, num, row, col):
                board[row][col] = num
                solve_count(board, solutions)
                board[row][col] = 0
    
    temp_board = copy.deepcopy(board)
    solve_count(temp_board, solutions)
    return len(solutions) == 1

def solve_sudoku():
    """Solve the Sudoku puzzle using backtracking"""
    empty = find_empty()
    if not empty:
        return True
    
    row, col = empty
    for num in range(1, 10):
        if is_valid_move(num, row, col):
            board[row][col] = num
            if solve_sudoku():
                return True
            board[row][col] = 0
    
    return False

def reset_board():
    """Generate a new random puzzle"""
    global board, fixed
    print("Generating new puzzle...")
    
    # Generate a new puzzle
    new_puzzle = create_puzzle("medium")  # You can change difficulty here
    board = copy.deepcopy(new_puzzle)
    
    # Update fixed cells (cells that have numbers in the new puzzle)
    fixed = [[bool(num) for num in row] for row in board]
    
    print("New puzzle generated!")

def clear_user_input():
    """Clear all user-entered numbers, keep only fixed numbers"""
    for i in range(9):
        for j in range(9):
            if not fixed[i][j]:
                board[i][j] = 0

def main():
    global selected
    
    # Generate initial puzzle
    print("Generating initial puzzle...")
    reset_board()
    
    running = True
    clock = pygame.time.Clock()
    
    while running:
        screen.fill(BG_COLOR)
        
        # Draw game elements
        draw_selected()
        draw_grid()
        draw_numbers()
        solve_rect, reset_rect, clear_rect = draw_buttons()
        
        # Check win condition
        if is_full():
            win_text = SMALL_FONT.render("Puzzle Solved! 🎉", True, (0, 128, 0))
            screen.blit(win_text, (180, 520))
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                x, y = pygame.mouse.get_pos()
                
                # Check button clicks first
                if solve_rect.collidepoint(x, y):
                    print("Solving puzzle...")  
                    if solve_sudoku():
                        print("Puzzle solved!")
                    else:
                        print("No solution found!")
                elif reset_rect.collidepoint(x, y):
                    print("Resetting puzzle...")  
                    reset_board()
                    selected = None  # Clear selection
                elif clear_rect.collidepoint(x, y):
                    print("Clearing user input...")  
                    clear_user_input()
                # Check cell selection only if not clicking buttons
                elif y < WIDTH:  # Only select cells in the grid area
                    col = x // CELL_SIZE
                    row = y // CELL_SIZE
                    if 0 <= row < 9 and 0 <= col < 9:
                        selected = (row, col)
                        print(f"Selected cell: ({row}, {col})")  
            
            elif event.type == pygame.KEYDOWN and selected:
                row, col = selected
                
                # Only allow input in non-fixed cells
                if not fixed[row][col]:
                    if event.unicode.isdigit():
                        num = int(event.unicode)
                        if 1 <= num <= 9:
                            if is_valid_move(num, row, col):
                                board[row][col] = num
                            else:
                                print(f"Invalid move: {num} at ({row}, {col})")
                    elif event.key == pygame.K_DELETE or event.key == pygame.K_BACKSPACE:
                        board[row][col] = 0
        
        pygame.display.update()
        clock.tick(60)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()