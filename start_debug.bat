@echo off
cd /d %~dp0

echo [DEBUG] 使用调试模式启动（窗口会一直保留）
echo [DEBUG] 执行: python launcher.py
python launcher.py

echo.
echo [DEBUG] 结束。按任意键关闭。
pause
