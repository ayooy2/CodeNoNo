@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   Git 分支初始化脚本
echo ========================================
echo.

cd /d "%~dp0\.."
echo 当前目录: %CD%
echo.

echo [1/5] 检查 Git 状态...
git status >nul 2>&1
if errorlevel 1 (
    echo 错误: 未初始化 Git 仓库
    echo 请先运行: git init
    pause
    exit /b 1
)
echo ✓ Git 仓库已存在

echo.
echo [2/5] 确保在 main 分支...
git checkout main 2>nul || git checkout -b main
echo ✓ 当前分支: main

echo.
echo [3/5] 提交当前状态...
git add .
git commit -m "Initial commit: CodeNoNo v2.0 (before parallel development)" 2>nul
echo ✓ 初始提交完成

echo.
echo [4/5] 创建任务分支...
echo.

echo 创建 task-A-质感升级...
git checkout -b task-A-质感升级
git checkout main
echo ✓ task-A-质感升级 已创建

echo.
echo 创建 task-B-功能集成...
git checkout -b task-B-功能集成
git checkout main
echo ✓ task-B-功能集成 已创建

echo.
echo 创建 task-C-AI对话...
git checkout -b task-C-AI对话
git checkout main
echo ✓ task-C-AI对话 已创建

echo.
echo 创建 task-D-设置集成...
git checkout -b task-D-设置集成
git checkout main
echo ✓ task-D-设置集成 已创建

echo.
echo [5/5] 显示分支列表...
echo.
echo ========================================
echo   已创建的分支
echo ========================================
echo.
git branch -v
echo.
echo ========================================
echo.
echo ✓ 所有分支已创建完成！
echo.
echo 下一步:
echo   1. 终端A: git checkout task-A-质感升级
echo   2. 终端B: git checkout task-B-功能集成
echo   3. 终端C: git checkout task-C-AI对话
echo   4. 终端D: git checkout task-D-设置集成
echo.
echo 合并顺序: C → B → D → A
echo.
echo 详细说明请阅读:
echo   parallel-tasks/git-branch-strategy.md
echo.
echo ========================================
echo.

pause
