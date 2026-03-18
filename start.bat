@echo off
cd /d %~dp0
setlocal

set LOG_FILE=%~dp0startup.log

echo [TikTok工具] 启动中... > "%LOG_FILE%"
echo 日志文件: "%LOG_FILE%"
echo.

echo [1/2] 检查 Python...
where python >nul 2>nul
if %errorlevel%==0 (
  set PY_CMD=python
) else (
  where py >nul 2>nul
  if %errorlevel%==0 (
    set PY_CMD=py -3
  ) else (
    echo [错误] 未检测到 Python。>> "%LOG_FILE%"
    echo [错误] 未检测到 Python。
    echo 请先安装 Python 3.10+，并勾选 "Add Python to PATH"。
    echo.
    echo 你可以把这个窗口截图发我，我继续帮你处理。
    pause
    exit /b 1
  )
)

echo [2/2] 启动程序（首次会安装依赖，可能较慢）...
echo 运行命令: %PY_CMD% launcher.py >> "%LOG_FILE%"
%PY_CMD% launcher.py >> "%LOG_FILE%" 2>&1
set EXIT_CODE=%errorlevel%

echo.
if "%EXIT_CODE%"=="0" (
  echo 程序已退出（返回码 0）。
  echo 如果浏览器没自动打开，请手动访问: http://127.0.0.1:8000
) else (
  echo [错误] 启动失败（返回码 %EXIT_CODE%）。
  echo 请打开日志文件查看详情: "%LOG_FILE%"
)

echo.
echo 为了防止“窗口秒关”，本窗口会停留。
echo 你可以把窗口内容或 startup.log 发给我，我帮你继续排查。
pause
exit /b %EXIT_CODE%
