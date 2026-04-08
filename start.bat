@echo off
chcp 65001 >nul
title English Buddy 启动器

echo.
echo  ╔══════════════════════════════════════╗
echo  ║    🎓 English Buddy 英语小伙伴       ║
echo  ║    正在启动服务，请稍候...           ║
echo  ╚══════════════════════════════════════╝
echo.

:: 获取本机局域网IP（192.168 开头）
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /R "192\.168\.[0-9]*\.[0-9]*"') do (
    set LAN_IP=%%a
    goto :found_ip
)
:found_ip
set LAN_IP=%LAN_IP: =%

echo  📡 局域网地址: http://%LAN_IP%:5173
echo  💻 本机地址:   http://localhost:5173
echo.
echo  ─────────────────────────────────────────
echo  🔧 正在启动后端 API 服务...
echo  ─────────────────────────────────────────

:: 启动后端（新窗口）
start "English Buddy - 后端API" cmd /c "cd /d %~dp0backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload 2>&1"

:: 等待后端启动
timeout /t 3 /nobreak >nul

echo.
echo  ─────────────────────────────────────────
echo  🌐 正在启动前端服务...
echo  ─────────────────────────────────────────

:: 启动前端（新窗口）
start "English Buddy - 前端" cmd /c "cd /d %~dp0frontend && npm run dev 2>&1"

:: 等待前端启动
timeout /t 4 /nobreak >nul

echo.
echo  ╔══════════════════════════════════════════════════════╗
echo  ║  ✅ 服务已启动！                                     ║
echo  ║                                                      ║
echo  ║  📱 手机访问（连同一个 Wi-Fi）:                      ║
echo  ║     http://%LAN_IP%:5173              ║
echo  ║                                                      ║
echo  ║  💻 电脑访问:                                        ║
echo  ║     http://localhost:5173                            ║
echo  ║                                                      ║
echo  ║  提示：手机首次访问后，点浏览器菜单                 ║
echo  ║        选"添加到主屏幕"即可安装为App               ║
echo  ╚══════════════════════════════════════════════════════╝
echo.

:: 自动打开浏览器
timeout /t 2 /nobreak >nul
start http://localhost:5173

echo  按任意键关闭此窗口（服务将在后台继续运行）...
pause >nul
