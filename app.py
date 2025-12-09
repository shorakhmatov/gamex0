"""
Flask приложение для игры Крестики-нолики
Обрабатывает игровую логику и отправляет сообщения в Telegram
"""
import os
import random
import string
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import requests

load_dotenv()

app = Flask(__name__)
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

# Словарь для хранения активных игроков по кодам активации
# Формат: {'12345': {'chat_id': 123456789, 'active': True}}
active_players = {}


class TicTacToe:
    """Класс для логики игры Крестики-нолики"""
    
    def __init__(self):
        self.board = [' ' for _ in range(9)]
        self.human = 'X'
        self.computer = 'O'
    
    def print_board(self):
        """Вывод доски (для отладки)"""
        print('\n'.join([
            f' {self.board[0]} | {self.board[1]} | {self.board[2]} ',
            '-----------',
            f' {self.board[3]} | {self.board[4]} | {self.board[5]} ',
            '-----------',
            f' {self.board[6]} | {self.board[7]} | {self.board[8]} '
        ]))
    
    def is_winner(self, player):
        """Проверка победы"""
        win_conditions = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Строки
            [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Столбцы
            [0, 4, 8], [2, 4, 6]               # Диагонали
        ]
        return any(all(self.board[i] == player for i in combo) for combo in win_conditions)
    
    def get_win_indices(self, player):
        """Получить индексы выигрышной комбинации"""
        win_conditions = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Строки
            [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Столбцы
            [0, 4, 8], [2, 4, 6]               # Диагонали
        ]
        for combo in win_conditions:
            if all(self.board[i] == player for i in combo):
                return combo
        return None
    
    def is_board_full(self):
        """Проверка заполненности доски"""
        return ' ' not in self.board
    
    def get_available_moves(self):
        """Получить доступные ходы"""
        return [i for i, spot in enumerate(self.board) if spot == ' ']
    
    def minimax(self, depth, is_maximizing):
        """Алгоритм Minimax для оптимального хода компьютера (упрощенная версия)"""
        if self.is_winner(self.computer):
            return 10 - depth
        if self.is_winner(self.human):
            return depth - 10
        if self.is_board_full():
            return 0
        
        if is_maximizing:
            best_score = -float('inf')
            for move in self.get_available_moves():
                self.board[move] = self.computer
                score = self.minimax(depth + 1, False)
                self.board[move] = ' '
                best_score = max(score, best_score)
            return best_score
        else:
            best_score = float('inf')
            for move in self.get_available_moves():
                self.board[move] = self.human
                # Упрощение: компьютер не смотрит глубже 2 уровней
                if depth > 2:
                    score = 0
                else:
                    score = self.minimax(depth + 1, True)
                self.board[move] = ' '
                best_score = min(score, best_score)
            return best_score
    
    def get_best_move(self):
        """Получить лучший ход для компьютера"""
        best_score = -float('inf')
        best_move = None
        
        for move in self.get_available_moves():
            self.board[move] = self.computer
            score = self.minimax(0, False)
            self.board[move] = ' '
            
            if score > best_score:
                best_score = score
                best_move = move
        
        return best_move if best_move is not None else random.choice(self.get_available_moves())
    
    def make_move(self, position, player):
        """Сделать ход"""
        if self.board[position] == ' ':
            self.board[position] = player
            return True
        return False
    
    def get_board_state(self):
        """Получить состояние доски"""
        return self.board.copy()


# Глобальная переменная для текущей игры
current_game = None


def generate_promo_code():
    """Генерация 5-значного промокода"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))


def send_telegram_message(message, activation_code=None):
    """Отправка сообщения в Telegram по коду активации"""
    # Если передан код активации - ищем Chat ID по коду
    if activation_code:
        if activation_code not in active_players:
            print(f"⚠️ Код активации {activation_code} не найден.")
            return False
        chat_id = active_players[activation_code]['chat_id']
    else:
        print("⚠️ Код активации не передан.")
        return False
    
    # Проверяем наличие токена
    if not TELEGRAM_BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN не установлен!")
        return False
    
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        data = {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "HTML"
        }
        response = requests.post(url, data=data, timeout=5)
        
        if response.status_code == 200:
            print(f"✅ Сообщение отправлено в Telegram (Chat ID: {chat_id})")
            return True
        else:
            print(f"❌ Ошибка отправки в Telegram: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Ошибка при отправке сообщения: {e}")
        return False


@app.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')


@app.route('/api/activate-code', methods=['POST'])
def activate_code():
    """Активация кода игрока"""
    data = request.json
    activation_code = data.get('code', '').strip()
    
    if not activation_code:
        return jsonify({'status': 'error', 'message': 'Код не предоставлен'}), 400
    
    # Проверяем что это 5 цифр
    if not activation_code.isdigit() or len(activation_code) != 5:
        return jsonify({'status': 'error', 'message': 'Код должен содержать 5 цифр'}), 400
    
    # Проверяем наличие кода в боте (будет синхронизировано)
    # Пока просто сохраняем код как активный
    if activation_code not in active_players:
        active_players[activation_code] = {'chat_id': None, 'active': True}
    else:
        active_players[activation_code]['active'] = True
    
    print(f"✅ Код активирован: {activation_code}")
    return jsonify({
        'status': 'ok', 
        'message': 'Код активирован успешно',
        'code': activation_code
    })


@app.route('/api/register-code', methods=['POST'])
def register_code():
    """Регистрация кода от Telegram-бота"""
    data = request.json
    code = data.get('code', '').strip()
    chat_id = data.get('chat_id')
    
    if not code or not chat_id:
        return jsonify({'status': 'error', 'message': 'Код и Chat ID обязательны'}), 400
    
    if not code.isdigit() or len(code) != 5:
        return jsonify({'status': 'error', 'message': 'Код должен содержать 5 цифр'}), 400
    
    # Регистрируем код с Chat ID
    active_players[code] = {'chat_id': chat_id, 'active': False}
    
    print(f"✅ Код зарегистрирован: {code} для Chat ID: {chat_id}")
    return jsonify({
        'status': 'ok',
        'message': 'Код зарегистрирован'
    })


@app.route('/api/new-game', methods=['POST'])
def new_game():
    """Начать новую игру"""
    global current_game
    current_game = TicTacToe()
    return jsonify({
        'status': 'ok',
        'board': current_game.get_board_state()
    })


@app.route('/api/make-move', methods=['POST'])
def make_move():
    """Сделать ход игрока и получить ход компьютера"""
    global current_game
    
    if not current_game:
        current_game = TicTacToe()
    
    data = request.json
    position = data.get('position')
    activation_code = data.get('code')  # Получаем код активации
    
    # Ход игрока
    if not current_game.make_move(position, current_game.human):
        return jsonify({'status': 'error', 'message': 'Неверный ход'}), 400
    
    # Проверка победы игрока
    if current_game.is_winner(current_game.human):
        promo_code = generate_promo_code()
        message = f"🎉 <b>Победа!</b> Промокод выдан: <code>{promo_code}</code>"
        if activation_code:
            send_telegram_message(message, activation_code)
        
        win_indices = current_game.get_win_indices(current_game.human)
        return jsonify({
            'status': 'win',
            'board': current_game.get_board_state(),
            'promo_code': promo_code,
            'win_indices': win_indices,
            'message': 'Вы выиграли!'
        })
    
    # Проверка ничьей
    if current_game.is_board_full():
        return jsonify({
            'status': 'draw',
            'board': current_game.get_board_state(),
            'message': 'Ничья!'
        })
    
    # Ход компьютера
    computer_move = current_game.get_best_move()
    current_game.make_move(computer_move, current_game.computer)
    
    # Проверка победы компьютера
    if current_game.is_winner(current_game.computer):
        if activation_code:
            send_telegram_message("❌ <b>Проигрыш</b>", activation_code)
        
        win_indices = current_game.get_win_indices(current_game.computer)
        return jsonify({
            'status': 'lose',
            'board': current_game.get_board_state(),
            'computer_move': computer_move,
            'win_indices': win_indices,
            'message': 'Компьютер выиграл!'
        })
    
    # Проверка ничьей после хода компьютера
    if current_game.is_board_full():
        return jsonify({
            'status': 'draw',
            'board': current_game.get_board_state(),
            'computer_move': computer_move,
            'message': 'Ничья!'
        })
    
    return jsonify({
        'status': 'continue',
        'board': current_game.get_board_state(),
        'computer_move': computer_move
    })


@app.route('/api/get-board', methods=['GET'])
def get_board():
    """Получить текущее состояние доски"""
    if not current_game:
        return jsonify({'status': 'error', 'message': 'Игра не начата'}), 400
    
    return jsonify({
        'status': 'ok',
        'board': current_game.get_board_state()
    })


if __name__ == '__main__':
    # Для локальной разработки используем FLASK_PORT, для хостинга - PORT
    port = int(os.getenv('PORT') or os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=port)
