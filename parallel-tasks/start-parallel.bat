@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   CodeNoNo 并行开发启动脚本
echo ========================================
echo.

echo [1/4] 检查目录结构...
if not exist "parallel-tasks" (
    echo 错误: parallel-tasks 目录不存在
    pause
    exit /b 1
)
echo ✓ parallel-tasks 目录存在

echo.
echo [2/4] 检查任务文档...
if not exist "parallel-tasks\task-A-质感升级.md" (
    echo 错误: task-A 文档不存在
    pause
    exit /b 1
)
if not exist "parallel-tasks\task-B-功能集成.md" (
    echo 错误: task-B 文档不存在
    pause
    exit /b 1
)
if not exist "parallel-tasks\task-C-AI对话.md" (
    echo 错误: task-C 文档不存在
    pause
    exit /b 1
)
if not exist "parallel-tasks\task-D-设置集成.md" (
    echo 错误: task-D 文档不存在
    pause
    exit /b 1
)
echo ✓ 所有任务文档存在

echo.
echo [3/4] 检查 Git 状态...
git status >nul 2>&1
if errorlevel 1 (
    echo 警告: 未初始化 Git 仓库
    echo 是否初始化 Git? (Y/N)
    set /p init_git=
    if /i "%init_git%"=="Y" (
        git init
        git add .
        git commit -m "Initial commit: CodeNoNo v2.0"
        echo ✓ Git 仓库已初始化
    )
) else (
    echo ✓ Git 仓库已存在
)

echo.
echo [4/4] 显示任务分配...
echo.
echo ========================================
echo   任务分配
echo ========================================
echo.
echo   终端A → 质感升级
echo     文档: parallel-tasks/task-A-质感升级.md
echo     文件: main.py (视觉部分) + assets/images/
echo.
echo   终端B → 功能集成
echo     文档: parallel-tasks/task-B-功能集成.md
echo     文件: main.py (集成部分) + sound_manager.py + skin_manager.py
echo.
echo   终端C → AI对话
echo     文档: parallel-tasks/task-C-AI对话.md
echo     文件: ai_chat.py (新建)
echo.
echo   终端D → 设置集成
echo     文档: parallel-tasks/task-D-设置集成.md
echo     文件: main.py (菜单部分) + settings_dialog.py + project.html
echo.
echo ========================================
echo   合并顺序: C → B → D → A
echo ========================================
echo.
echo   详细说明请阅读:
echo     parallel-tasks/README.md
echo     parallel-tasks/01-merge-guide.md
echo.
echo ========================================
echo.

echo 按任意键退出...
pause >nul
