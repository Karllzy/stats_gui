@echo off
REM Build pqstats GUI executable with PyInstaller
REM This script creates a standalone executable for Windows

echo ========================================
echo pqstats GUI - PyInstaller 打包脚本
echo ========================================
echo.

REM Check if PyInstaller is installed
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo [错误] PyInstaller 未安装
    echo.
    echo 正在安装 PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo [错误] 安装 PyInstaller 失败
        pause
        exit /b 1
    )
)

echo [1/4] 清理旧的构建文件...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

echo [2/4] 开始打包...
echo.
echo 使用 spec 配置文件打包...
pyinstaller --clean pqstats_gui.spec

if errorlevel 1 (
    echo.
    echo [错误] 打包失败！
    pause
    exit /b 1
)

echo.
echo [3/4] 检查输出文件...
if exist dist\pqstats_gui.exe (
    echo ✓ 成功生成: dist\pqstats_gui.exe
    
    REM Get file size
    for %%A in (dist\pqstats_gui.exe) do (
        set size=%%~zA
        set /a sizeMB=%%~zA/1024/1024
    )
    echo ✓ 文件大小: !sizeMB! MB
) else (
    echo [错误] 未找到输出文件
    pause
    exit /b 1
)

echo.
echo [4/4] 清理临时文件...
if exist build rmdir /s /q build

echo.
echo ========================================
echo 打包完成！
echo ========================================
echo.
echo 可执行文件位置: dist\pqstats_gui.exe
echo.
echo 您可以：
echo 1. 直接运行 dist\pqstats_gui.exe 测试
echo 2. 将 dist\pqstats_gui.exe 复制给同事使用
echo 3. 首次运行可能需要几秒钟初始化
echo.
echo 注意：
echo - 文件较大（约 100-200MB）是正常的
echo - 杀毒软件可能会误报，请添加信任
echo - 无需安装 Python，可直接运行
echo.
pause

