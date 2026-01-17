@echo off
chcp 65001 >nul
title 日区邪修助手

echo.
echo ========================================
echo   🇯🇵 日区邪修半自动化助手
echo ========================================
echo.

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到Python，请先安装Python 3.8+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: 安装依赖
echo 📦 检查依赖...
pip show pyperclip >nul 2>&1
if errorlevel 1 (
    echo 正在安装 pyperclip...
    pip install pyperclip -q
)

:: 运行主程序
echo.
echo 🚀 启动程序...
echo.
python "%~dp0japan_reply_helper.py"

:: 如果程序异常退出，暂停
if errorlevel 1 (
    echo.
    echo ❌ 程序异常退出
    pause
)
