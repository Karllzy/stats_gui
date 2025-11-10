# pqstats 快速开始指南

## 🚀 5 分钟上手

### 第一步：安装依赖

打开命令行 (终端/PowerShell)，进入项目目录，运行：

**使用 uv (推荐)**:
```bash
uv pip install -e .
```

**或使用 pip**:
```bash
pip install -r requirements.txt
```

### 第二步：启动 GUI

**Windows 用户**:
双击 `run_gui.bat` 文件

或在命令行运行：
```bash
python src\app_tk.py
```

**Mac/Linux 用户**:
```bash
bash run_gui.sh
```

或：
```bash
python src/app_tk.py
```

### 第三步：使用界面

图形界面窗口会自动打开

1. **选择文件** - 点击"选择数据文件"按钮，选择 Excel/CSV 文件
2. **自动识别列** - 点击"自动识别列"按钮，或手动从列表中选择
3. **调整参数** - 拖动滑块设置显著性阈值 (α) 和 log₂FC 阈值
4. **开始分析** - 点击"开始分析"按钮
5. **查看结果** - 在"分析结果"标签页查看统计表格
6. **保存结果** - 保存 Excel 文件和火山图

## 📊 命令行快速测试

使用测试数据进行测试：

```bash
python test_analysis.py
```

这将分析 `test_data/工作簿4.xlsx` 并生成：
- `test_output.xlsx` - 统计结果
- `test_volcano.png` - 火山图

## 📋 数据格式示例

您的 Excel/CSV 文件应该包含：

| Description | 对照组1 | 对照组2 | 对照组3 | 实验组1 | 实验组2 | 实验组3 |
|-------------|--------|--------|--------|--------|--------|--------|
| Gene_A      | 100.5  | 98.3   | 102.1  | 150.2  | 148.9  | 152.3  |
| Protein_B   | 250.8  | 252.3  | 249.1  | 180.5  | 175.2  | 182.8  |

**要求**:
- 列名可以是"对照组1", "对照组2"... 和 "实验组1", "实验组2"... (自动识别)
- 或者任意列名 (需手动选择)
- 每组至少 2 个重复样本
- 可以包含缺失值 (会自动处理)

## ❓ 常见问题

### Q: 如何安装 Python?
A: 访问 https://www.python.org/downloads/ 下载安装 Python 3.9 或更高版本

### Q: 如何安装 uv?
A: 
```bash
pip install uv
```

### Q: GUI 无法启动?
A: 确保已安装依赖并使用正确命令：
```bash
pip install -r requirements.txt
python src/app_tk.py
```

### Q: 提示找不到 tkinter?
A: Tkinter 通常内置在 Python 中。如果提示缺失：
- **Windows**: 重新安装 Python 并勾选 "tcl/tk and IDLE"
- **Mac**: `brew install python-tk`
- **Linux**: `sudo apt-get install python3-tk`

### Q: 检查 tkinter 是否安装?
A: 运行以下命令，如果弹出窗口说明已安装：
```bash
python -m tkinter
```

## 📚 更多文档

- **GUI 详细使用**: 查看 `README_TKGUI.md`
- **统计方法说明**: 查看 `src/README.md`
- **命令行用法**: 运行 `python -m src.analyze_table --help`
- **项目总结**: 查看 `PROJECT_SUMMARY.md`

## 🎯 下一步

1. 尝试分析您自己的数据
2. 调整参数查看不同结果
3. 导出 Excel 和图片用于报告
4. 如有问题，查看详细文档或联系支持

---

**祝您分析顺利！** 🎉

