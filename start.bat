@echo off
chcp 65001 >nul
echo ========================================
echo   超能NoNo桌宠 - 启动脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.8+
    echo.
    echo 下载地址：https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

REM 检查依赖是否安装
echo [信息] 正在检查依赖...
pip show PyQt5 >nul 2>&1
if errorlevel 1 (
    echo [信息] 正在安装依赖，请稍候...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败，请手动运行：pip install -r requirements.txt
        pause
        exit /b 1
    )
    echo [信息] 依赖安装完成！
)

echo.
echo [信息] 正在启动超能NoNo桌宠...
echo.
echo 提示：
echo   - 左键点击：摸摸头
echo   - 左键拖拽：移动位置
echo   - 右键点击：打开菜单
echo   - 双击：一起玩
echo.

REM 启动程序
python main.py

REM 如果程序异常退出
if errorlevel 1 (
    echo.
    echo [错误] 程序异常退出
    echo.
    pause
)
