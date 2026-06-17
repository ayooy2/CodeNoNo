@echo off
chcp 65001 >nul
echo ========================================
echo   超能NoNo桌宠 - 打包脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

REM 安装依赖
echo [1/4] 正在安装依赖...
pip install -r requirements.txt
pip install pyinstaller

echo.
echo [2/4] 正在清理旧文件...
if exist "dist" rmdir /s /q "dist"
if exist "build" rmdir /s /q "build"
if exist "*.spec" del /q "*.spec"

echo.
echo [3/4] 正在打包成EXE...

REM 打包成单文件exe
pyinstaller ^
    --onefile ^
    --windowed ^
    --name "超能NoNo桌宠" ^
    --add-data "assets;assets" ^
    --noconfirm ^
    --clean ^
    main.py

echo.
echo [4/4] 正在复制资源文件...

REM 复制资源文件到dist目录
if not exist "dist\assets" mkdir "dist\assets"
if not exist "dist\assets\images" mkdir "dist\assets\images"
if not exist "dist\assets\sounds" mkdir "dist\assets\sounds"
if not exist "dist\assets\skins" mkdir "dist\assets\skins"
if not exist "dist\data" mkdir "dist\data"

REM 复制资源文件
xcopy /E /Y "assets\images" "dist\assets\images\" >nul 2>&1
xcopy /E /Y "assets\sounds" "dist\assets\sounds\" >nul 2>&1
xcopy /E /Y "assets\skins" "dist\assets\skins\" >nul 2>&1

echo.
echo ========================================
echo   打包完成！
echo ========================================
echo.
echo   输出文件：dist\超能NoNo桌宠.exe
echo.
echo   注意：首次运行会在dist目录创建data文件夹
echo         用于保存记忆数据和配置文件
echo.
echo ========================================
echo.

pause
