import os
import datetime
import random

LOG_DIRECTORY_PATH = 'C:/Users/ajtab/Desktop/practicheskiepy/Example'
LOG_FILE_NAME = 'tictac.txt'

def log_game_result(result):
    log_file_full_path = os.path.join(LOG_DIRECTORY_PATH, LOG_FILE_NAME)

    try:
        os.makedirs(LOG_DIRECTORY_PATH, exist_ok=True)
        print(f"Директория для статистики '{LOG_DIRECTORY_PATH}' готова.")
    except OSError as e:
        print(f"Ошибка при создании директории {LOG_DIRECTORY_PATH}: {e}")
        return

    try:
        with open(log_file_full_path, 'a', encoding='utf-8') as file:
            file.write(f"{datetime.datetime.now()}: {result}\n")
        print(f"Результат игры залогирован в файл: {log_file_full_path}")
    except IOError as e:
        print(f"Ошибка при логировании результата в файл {log_file_full_path}: {e}")

def find_winning_move(board, symbol):
    n = len(board)
    anti_diag_elements = []
    empty_r, empty_c = -1, -1
    
    for i in range(n):
        cell_val = board[i][n - 1 - i]
        if cell_val == symbol:
            anti_diag_elements.append(symbol)
        elif cell_val == '.':
            anti_diag_elements.append('.')
            empty_r, empty_c = i, n - 1 - i
        else: 
            return (-1, -1)

    if anti_diag_elements.count(symbol) == n - 1 and empty_r != -1:
        return (empty_r, empty_c)
    
    return (-1, -1)


def get_bot_move(board, bot_symbol):
    n = len(board)
    opponent_symbol = 'X' if bot_symbol == 'O' else 'O'

    win_move = find_winning_move(board, bot_symbol)
    if win_move != (-1, -1): return win_move

    block_move = find_winning_move(board, opponent_symbol)
    if block_move != (-1, -1): return block_move

    if n % 2 != 0:
        center = n // 2
        if board[center][center] == '.':
            return (center, center)

    corners = [(0, 0), (0, n - 1), (n - 1, 0), (n - 1, n - 1)]
    random.shuffle(corners)
    for r, c in corners:
        if board[r][c] == '.':
            return (r, c)

    empty_cells = [(r, c) for r in range(n) for c in range(n) if board[r][c] == '.']
    return random.choice(empty_cells) if empty_cells else (-1, -1)

class TicTacToeGame:
    def __init__(self, size, starting_player, game_mode):
        self.board_size = size
        self.board = [['.' for _ in range(size)] for _ in range(size)]
        self.current_player = starting_player
        self.moves_made = 0
        self.game_ended = False
        self.winner = None
        self.game_mode = game_mode
        self.player_symbols = {'X': 'X', 'O': 'O'}

    def display_board(self):
        print("\n  " + " ".join(str(i + 1) for i in range(self.board_size)))
        for r_idx, row in enumerate(self.board):
            print(f"{r_idx + 1} " + " ".join(row))
        print()

    def get_board_size_input():
        while True:
            try:
                size = int(input("Введите размер поля (3-9): "))
                if 3 <= size <= 9: return size
                print("Неверный размер, пожалуйста введите снова (3-9).")
            except ValueError:
                print("Неверный размер, пожалуйста введите целое число (3-9).")

    def get_player_move_input(self):
        while True:
            try:
                move_str = input(f"Ход игрока {self.current_player}. Введите строку и столбец (например 1 2): ").split()
                if len(move_str) != 2:
                    print("Неверный формат ввода. Пожалуйста введите строку и столбец через пробел (например 1 2).")
                    continue

                row, col = int(move_str[0]) - 1, int(move_str[1]) - 1

                if not (0 <= row < self.board_size and 0 <= col < self.board_size):
                    print(f"Ход за границами поля. Пожалуйста введите числа от 1 до {self.board_size}.")
                elif self.board[row][col] != '.':
                    print("Эта ячейка уже занята. Пожалуйста выберите свободную ячейку.")
                else:
                    return (row, col)
            except ValueError:
                print("Неверный ввод. Строка и столбец должны быть целыми числами.")

    def make_move(self, row, col):
        self.board[row][col] = self.current_player
        self.moves_made += 1

    def check_win(self):
        symbol, n = self.current_player, self.board_size
        
        lines_to_check = []
        lines_to_check.extend([self.board[i] for i in range(n)])
        lines_to_check.extend([[self.board[j][i] for j in range(n)] for i in range(n)])
        lines_to_check.append([self.board[i][i] for i in range(n)])
        lines_to_check.append([self.board[i][n - 1 - i] for i in range(n)])
        
        return any(all(cell == symbol for cell in line) for line in lines_to_check)

    def check_draw(self):
        return self.moves_made == self.board_size * self.board_size and not self.check_win()

    def switch_player(self):
        self.current_player = 'O' if self.current_player == 'X' else 'X'

    def play_game(self):
        while not self.game_ended:
            self.display_board()

            row, col = -1, -1

            if self.game_mode == 2 and self.current_player == self.player_symbols['O']:
                print("Бот делает ход...")
                row, col = get_bot_move(self.board, self.player_symbols['O'])
                if row == -1: 
                    self.game_ended, self.winner = True, "НИЧЬЯ"
                    print("Бот не смог найти ход, игра завершается ничьей.")
                    log_game_result("НИЧЬЯ")
                    break 
                print(f"Бот выбрал {row + 1} {col + 1}")
            else:
                row, col = self.get_player_move_input()

            self.make_move(row, col)

            if self.check_win():
                self.game_ended, self.winner = True, self.current_player
                self.display_board()
                print(f"{self.winner} выиграл!")
                log_game_result(f"{self.winner}_ВЫИГРАЛ")
            elif self.check_draw():
                self.game_ended, self.winner = True, "НИЧЬЯ"
                self.display_board()
                print("Ничья!")
                log_game_result("НИЧЬЯ")
            else:
                self.switch_player()

def get_game_mode_input():
    while True:
        try:
            mode = int(input("Выберите режим игры (1 - Человек против Человека, 2 - Человек против Бота): "))
            if mode in [1, 2]: return mode
            print("Неверный ввод. Пожалуйста, введите 1 или 2.")
        except ValueError:
            print("Неверный ввод. Пожалуйста, введите число 1 или 2.")

def main():
    print("Добро пожаловать в игру Крестики-нолики!")

    while True: 
        game_mode = get_game_mode_input()
        board_size = TicTacToeGame.get_board_size_input()

        starting_player = random.choice(['X', 'O'])
        print(f"Начинает игрок '{starting_player}'")

        game = TicTacToeGame(board_size, starting_player, game_mode)
        game.play_game()

        if input("\nИгра завершена. Хотите сыграть еще? (да/нет): ").lower() not in ("да", "yes"):
            break
            
    print("Спасибо за игру! До свидания.")

if __name__ == "__main__":
    main()