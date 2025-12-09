"""
Telegram-бот для игры Крестики-нолики
Получает сообщения о победах и проигрышах
"""
import os
import sys
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.error import TelegramError

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
CHAT_ID = None  # Будет установлено при первой команде /start


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start"""
    global CHAT_ID
    CHAT_ID = update.effective_chat.id
    
    await update.message.reply_text(
        "🎮 Привет! Я бот для игры Крестики-нолики!\n\n"
        "Я буду отправлять тебе уведомления о:\n"
        "✅ Победах и промокодах\n"
        "❌ Проигрышах\n\n"
        "Начни играть на сайте!"
    )
    print(f"✅ Бот подключен. Chat ID: {CHAT_ID}")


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
