@echo off
REM Скрипт для запуска Telegram-бота на Windows

echo.
echo ========================================
echo   Telegram-бот | Запуск
echo ========================================
echo.

REM Проверка Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python не установлен или не добавлен в PATH
    pause
    exit /b 1
)

REM Проверка .env файла
if not exist .env (
    echo ❌ Файл .env не найден
    echo Пожалуйста, создайте .env файл и добавьте TELEGRAM_BOT_TOKEN
    pause
    exit /b 1
)

echo.
echo ========================================
echo   Запуск Telegram-бота...
echo ========================================
echo.
echo 🤖 Бот запущен и ожидает сообщений
echo.
echo Для остановки нажмите Ctrl+C
echo.

python telegram_bot.py

pause
