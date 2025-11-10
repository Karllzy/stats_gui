#!/bin/bash
# Build pqstats GUI executable with PyInstaller
# This script creates a standalone executable for Mac/Linux

echo "========================================"
echo "pqstats GUI - PyInstaller 打包脚本"
echo "========================================"
echo ""

# Check if PyInstaller is installed
if ! python -c "import PyInstaller" 2>/dev/null; then
    echo "[错误] PyInstaller 未安装"
    echo ""
    echo "正在安装 PyInstaller..."
    pip install pyinstaller
    if [ $? -ne 0 ]; then
        echo "[错误] 安装 PyInstaller 失败"
        exit 1
    fi
fi

echo "[1/4] 清理旧的构建文件..."
rm -rf build dist

echo "[2/4] 开始打包..."
echo ""
echo "使用 spec 配置文件打包..."
pyinstaller --clean pqstats_gui.spec

if [ $? -ne 0 ]; then
    echo ""
    echo "[错误] 打包失败！"
    exit 1
fi

echo ""
echo "[3/4] 检查输出文件..."
if [ -f "dist/pqstats_gui" ]; then
    echo "✓ 成功生成: dist/pqstats_gui"
    
    # Get file size
    size=$(du -h dist/pqstats_gui | cut -f1)
    echo "✓ 文件大小: $size"
    
    # Make executable
    chmod +x dist/pqstats_gui
    echo "✓ 已设置可执行权限"
else
    echo "[错误] 未找到输出文件"
    exit 1
fi

echo ""
echo "[4/4] 清理临时文件..."
rm -rf build

echo ""
echo "========================================"
echo "打包完成！"
echo "========================================"
echo ""
echo "可执行文件位置: dist/pqstats_gui"
echo ""
echo "您可以："
echo "1. 运行 ./dist/pqstats_gui 测试"
echo "2. 将 dist/pqstats_gui 复制给同事使用"
echo "3. 首次运行可能需要几秒钟初始化"
echo ""
echo "注意："
echo "- 文件较大（约 100-200MB）是正常的"
echo "- 无需安装 Python，可直接运行"
echo ""

