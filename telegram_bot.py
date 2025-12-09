"""
Telegram-бот для игры Крестики-нолики
Система кодов активации для игроков
"""
import os
import sys
import random
import string
import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.error import TelegramError

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
FLASK_SERVER_URL = os.getenv('FLASK_SERVER_URL', 'http://localhost:5000')

# Словарь для хранения кодов активации и Chat ID
# Формат: {'12345': {'chat_id': 123456789, 'active': True}}
activation_codes = {}


def generate_activation_code():
    """Генерирует 5-значный код активации"""
    return ''.join(random.choices(string.digits, k=5))


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start - генерирует код активации"""
    chat_id = update.effective_chat.id
    user_name = update.effective_user.first_name or "Игрок"
    
    # Генерируем уникальный код
    code = generate_activation_code()
    while code in activation_codes:
        code = generate_activation_code()
    
    # Сохраняем код и Chat ID локально
    activation_codes[code] = {'chat_id': chat_id, 'active': False}
    
    # Регистрируем код на Flask сервере
    try:
        response = requests.post(
            f"{FLASK_SERVER_URL}/api/register-code",
            json={'code': code, 'chat_id': chat_id},
            timeout=5
        )
        if response.status_code == 200:
            print(f"✅ Код зарегистрирован на сервере: {code}")
        else:
            print(f"⚠️ Ошибка регистрации кода на сервере: {response.text}")
    except Exception as e:
        print(f"⚠️ Не удалось подключиться к серверу: {e}")
    
    await update.message.reply_text(
        f"🎮 Привет, {user_name}!\n\n"
        f"Твой код активации: <code>{code}</code>\n\n"
        f"Введи этот код на сайте игры, чтобы начать играть.\n\n"
        f"Я буду отправлять тебе уведомления о:\n"
        f"✅ Победах и промокодах\n"
        f"❌ Проигрышах\n\n"
        f"Удачи в игре! 🍀",
        parse_mode="HTML"
    )
    print(f"✅ Код активации создан: {code} для Chat ID: {chat_id}")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help"""
    await update.message.reply_text(
        "Команды:\n"
        "/start - начать\n"
        "/help - помощь\n"
        "/status - статус бота"
    )


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /status"""
    await update.message.reply_text(
        "✅ Бот работает и готов к приему сообщений!\n\n"
        "Статус: Активен\n"
        "Версия: 1.0"
    )


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик ошибок"""
    print(f"❌ Ошибка: {context.error}")


def run_bot():
    """Запуск Telegram-бота"""
    if not TELEGRAM_BOT_TOKEN:
        print("❌ TELEGRAM_BOT_TOKEN не установлен в .env файле!")
        print("📝 Пожалуйста, следуйте инструкциям в CREATE_BOT.md")
        sys.exit(1)
    
    try:
        application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
        
        # Добавляем обработчики команд
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("status", status_command))
        
        # Обработчик ошибок
        application.add_error_handler(error_handler)
        
        print("=" * 50)
        print("🤖 Telegram-бот запущен успешно!")
        print("=" * 50)
        print("Отправьте /start боту, чтобы активировать его")
        print("Нажмите Ctrl+C для остановки")
        print("=" * 50)
        
        application.run_polling()
    
    except TelegramError as e:
        print(f"❌ Ошибка Telegram: {e}")
        print("Проверьте токен в файле .env")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Неожиданная ошибка: {e}")
        sys.exit(1)


if __name__ == '__main__':
    run_bot()
