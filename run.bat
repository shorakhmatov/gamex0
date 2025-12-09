@echo off
REM Скрипт для запуска приложения на Windows

echo.
echo ========================================
echo   Крестики-Нолики | Запуск приложения
echo ========================================
echo.

REM Проверка Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python не установлен или не добавлен в PATH
    echo Пожалуйста, установите Python с сайта https://www.python.org
    pause
    exit /b 1
)

echo ✅ Python найден

REM Проверка зависимостей
echo.
echo Проверка зависимостей...
pip show flask >nul 2>&1
if errorlevel 1 (
    echo ⚠️ Зависимости не установлены
    echo Установка зависимостей...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ Ошибка при установке зависимостей
        pause
        exit /b 1
    )
)

echo ✅ Зависимости установлены

REM Проверка .env файла
if not exist .env (
    echo.
    echo ⚠️ Файл .env не найден
    echo Создание .env из .env.example...
    copy .env.example .env
    echo.
    echo ⚠️ ВАЖНО: Отредактируйте файл .env и добавьте:
    echo    - TELEGRAM_BOT_TOKEN (получите от @BotFather)
    echo.
    pause
)

REM Запуск приложения
echo.
echo ========================================
echo   Запуск Flask приложения...
echo ========================================
echo.
echo 🌐 Откройте браузер: http://localhost:5000
echo.
echo Для остановки нажмите Ctrl+C
echo.

python app.py

pause
