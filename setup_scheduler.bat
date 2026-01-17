@echo off
chcp 65001 >nul
title 日区邪修助手 - 定时任务配置

echo.
echo ========================================
echo   🇯🇵 日区邪修助手 - 定时任务配置
echo ========================================
echo.

:: 检查管理员权限
net session >nul 2>&1
if errorlevel 1 (
    echo ❌ 请以管理员身份运行此脚本！
    echo.
    echo 方法：右键点击此文件 → 以管理员身份运行
    echo.
    pause
    exit /b 1
)

:: 获取脚本目录
set "SCRIPT_DIR=%~dp0"
set "RUN_HELPER=%SCRIPT_DIR%run_helper.bat"

:: 检查run_helper.bat是否存在
if not exist "%RUN_HELPER%" (
    echo ❌ 找不到 run_helper.bat
    pause
    exit /b 1
)

:MENU
echo.
echo 请选择操作:
echo   [1] 创建/更新定时任务
echo   [2] 删除所有定时任务
echo   [3] 查看当前任务状态
echo   [4] 立即测试运行
echo   [0] 退出
echo.
set /p choice=请输入选项: 

if "%choice%"=="1" goto CREATE
if "%choice%"=="2" goto DELETE
if "%choice%"=="3" goto STATUS
if "%choice%"=="4" goto TEST
if "%choice%"=="0" goto EXIT
echo ❌ 无效选项
goto MENU

:CREATE
echo.
echo 📅 正在创建定时任务...
echo.

:: 删除旧任务（如果存在）
schtasks /delete /tn "JapanReplyHelper_Morning" /f >nul 2>&1
schtasks /delete /tn "JapanReplyHelper_Noon" /f >nul 2>&1
schtasks /delete /tn "JapanReplyHelper_Evening1" /f >nul 2>&1
schtasks /delete /tn "JapanReplyHelper_Evening2" /f >nul 2>&1

:: 创建4个定时任务
echo   ➕ 创建任务: 早高峰 (07:00)
schtasks /create /tn "JapanReplyHelper_Morning" /tr "\"%RUN_HELPER%\"" /sc daily /st 07:00 /f >nul
if errorlevel 1 (echo   ❌ 创建失败) else (echo   ✅ 已创建)

echo   ➕ 创建任务: 午休 (12:00)
schtasks /create /tn "JapanReplyHelper_Noon" /tr "\"%RUN_HELPER%\"" /sc daily /st 12:00 /f >nul
if errorlevel 1 (echo   ❌ 创建失败) else (echo   ✅ 已创建)

echo   ➕ 创建任务: 下班 (18:00)
schtasks /create /tn "JapanReplyHelper_Evening1" /tr "\"%RUN_HELPER%\"" /sc daily /st 18:00 /f >nul
if errorlevel 1 (echo   ❌ 创建失败) else (echo   ✅ 已创建)

echo   ➕ 创建任务: 黄金时段 (21:00)
schtasks /create /tn "JapanReplyHelper_Evening2" /tr "\"%RUN_HELPER%\"" /sc daily /st 21:00 /f >nul
if errorlevel 1 (echo   ❌ 创建失败) else (echo   ✅ 已创建)

echo.
echo 🎉 定时任务配置完成！
echo.
echo 任务将在以下时间自动启动:
echo   • 07:00 - 早高峰
echo   • 12:00 - 午休
echo   • 18:00 - 下班
echo   • 21:00 - 黄金时段
goto MENU

:DELETE
echo.
echo 🗑️ 正在删除定时任务...
echo.

schtasks /delete /tn "JapanReplyHelper_Morning" /f >nul 2>&1
if errorlevel 1 (echo   ⚪ 早高峰任务不存在) else (echo   ✅ 已删除: 早高峰)

schtasks /delete /tn "JapanReplyHelper_Noon" /f >nul 2>&1
if errorlevel 1 (echo   ⚪ 午休任务不存在) else (echo   ✅ 已删除: 午休)

schtasks /delete /tn "JapanReplyHelper_Evening1" /f >nul 2>&1
if errorlevel 1 (echo   ⚪ 下班任务不存在) else (echo   ✅ 已删除: 下班)

schtasks /delete /tn "JapanReplyHelper_Evening2" /f >nul 2>&1
if errorlevel 1 (echo   ⚪ 黄金时段任务不存在) else (echo   ✅ 已删除: 黄金时段)

echo.
echo 🎉 清理完成！
goto MENU

:STATUS
echo.
echo 📊 当前任务状态:
echo.
echo --- 早高峰 (07:00) ---
schtasks /query /tn "JapanReplyHelper_Morning" /fo list 2>nul | findstr /i "Status Next"
if errorlevel 1 echo   未配置
echo.
echo --- 午休 (12:00) ---
schtasks /query /tn "JapanReplyHelper_Noon" /fo list 2>nul | findstr /i "Status Next"
if errorlevel 1 echo   未配置
echo.
echo --- 下班 (18:00) ---
schtasks /query /tn "JapanReplyHelper_Evening1" /fo list 2>nul | findstr /i "Status Next"
if errorlevel 1 echo   未配置
echo.
echo --- 黄金时段 (21:00) ---
schtasks /query /tn "JapanReplyHelper_Evening2" /fo list 2>nul | findstr /i "Status Next"
if errorlevel 1 echo   未配置
echo.
goto MENU

:TEST
echo.
echo 🚀 正在启动程序测试...
start "" "%RUN_HELPER%"
goto MENU

:EXIT
echo.
echo 👋 再见！
exit /b 0
