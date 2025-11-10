# pqstats - FC / p / q 统计分析工具

> 📊 专为医学生设计的实验数据统计分析工具  
> 🖥️ 图形化界面 + 命令行双模式  
> 📈 专业的统计方法 + 火山图可视化

## 🎯 快速开始

### 1️⃣ 安装依赖
```bash
pip install -r requirements.txt
```

### 2️⃣ 启动图形界面
```bash
# Windows - 双击这个文件
run_gui.bat

# Mac/Linux
bash run_gui.sh

# 或直接运行
python src/app_tk.py
```

### 3️⃣ 开始分析
1. 选择数据文件（Excel/CSV）
2. 点击"自动识别列"
3. 点击"开始分析"
4. 查看结果并保存

## 📖 详细文档

- **[START_HERE.md](START_HERE.md)** ⭐ - 最简单的开始指南
- **[QUICKSTART.md](QUICKSTART.md)** - 5分钟快速教程
- **[README_TKGUI.md](README_TKGUI.md)** - GUI 详细使用说明
- **[src/README.md](src/README.md)** - 统计方法详细说明
- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - 项目总结
- **[TKINTER_VERSION_NOTES.md](TKINTER_VERSION_NOTES.md)** - Tkinter 版本说明

## ✨ 主要功能

### 统计分析
- ✅ 对照组/实验组均值（智能处理缺失值）
- ✅ Fold Change (FC) 和 log₂FC
- ✅ p 值（Welch 双侧 t 检验）
- ✅ q 值（Benjamini-Hochberg FDR 校正）
- ✅ 显著性判断和方向分类（Up/Down/NS）

### 可视化
- ✅ 火山图（Volcano Plot）
- ✅ 阈值线标注
- ✅ 差异基因/蛋白着色

### 用户界面
- ✅ **Tkinter GUI** - 图形界面（推荐）
- ✅ **命令行 CLI** - 批处理分析
- ✅ 自动列识别
- ✅ 手动列选择
- ✅ 实时参数调整

### 数据处理
- ✅ 多格式支持（Excel, CSV, TSV）
- ✅ 多工作表支持
- ✅ 缺失值智能处理
- ✅ 完整参数记录

### 结果输出
- ✅ Excel 多工作表输出（Source/Results/Params）
- ✅ 高清火山图（PNG/PDF）
- ✅ 一键保存
- ✅ 可重复性保证

## 📊 数据格式

您的数据应该类似这样：

| Description | 对照组1 | 对照组2 | 对照组3 | 实验组1 | 实验组2 | 实验组3 |
|-------------|--------|--------|--------|--------|--------|--------|
| Gene_A      | 100.5  | 98.3   | 102.1  | 150.2  | 148.9  | 152.3  |
| Protein_B   | 250.8  | 252.3  | 249.1  | 180.5  | 175.2  | 182.8  |

**要求**：
- 列名可以是 "对照组1", "对照组2"... 和 "实验组1", "实验组2"...（可自动识别）
- 或者任意列名（需手动选择）
- 每组至少 2 个生物学重复
- 可以包含缺失值（会自动处理）

## 💻 命令行使用

```bash
# 自动识别列名
python -m src.analyze_table test_data/工作簿4.xlsx --volcano volcano.png

# 手动指定列名
python -m src.analyze_table data.xlsx \
  --control 对照组1 对照组2 对照组3 \
  --exp 实验组1 实验组2 实验组3 \
  --desc Description \
  --alpha 0.05 --lfc 1.0 \
  --volcano volcano.png \
  -o results.xlsx

# 查看所有选项
python -m src.analyze_table --help
```

## 🧪 测试

### 测试依赖和 GUI
```bash
python test_tk_gui.py
```

### 测试统计分析
```bash
python test_analysis.py
```

## 📦 打包成可执行文件

### 最简单方式（推荐）⭐

#### Windows
```bash
# 双击或运行
build_exe.bat
```

#### Mac/Linux
```bash
bash build_exe.sh
```

### 手动打包

```bash
# 1. 安装 PyInstaller
pip install pyinstaller

# 2. 使用 spec 配置文件打包
pyinstaller pqstats_gui.spec

# 3. 输出在 dist/ 目录
# Windows: dist/pqstats_gui.exe
# Mac/Linux: dist/pqstats_gui
```

详细说明请查看 **[BUILD_INSTRUCTIONS.md](BUILD_INSTRUCTIONS.md)**

## 🎯 适用场景

- 蛋白质组学差异表达分析
- 转录组学差异基因分析
- 代谢组学差异代谢物分析
- 任何对照-实验组比较分析

## 🔬 统计方法

- **Welch's t-test**: 不等方差双侧检验（比 Student's t-test 更稳健）
- **BH-FDR**: 严格的 Benjamini-Hochberg FDR 校正
- **显著性**: 同时满足 `|log₂FC| ≥ threshold` 和 `q < alpha`

## 📁 项目结构

```
stats_gui/
├── src/
│   ├── stats_core.py      # 核心统计函数库
│   ├── analyze_table.py   # 命令行接口
│   └── app_tk.py          # Tkinter GUI 应用
├── test_data/
│   └── 工作簿4.xlsx       # 测试数据
├── run_gui.bat            # GUI 启动脚本（Windows）
├── run_gui.sh             # GUI 启动脚本（Mac/Linux）
├── test_tk_gui.py         # GUI 测试脚本
├── test_analysis.py       # 分析测试脚本
├── requirements.txt       # 依赖列表
└── README.md              # 本文件
```

## ❓ 常见问题

### Q: 提示找不到 tkinter？
A: Tkinter 通常内置在 Python 中。如果提示缺失：
- **Windows**: 重新安装 Python，勾选 "tcl/tk and IDLE"
- **Mac**: `brew install python-tk`
- **Linux**: `sudo apt-get install python3-tk`

### Q: 如何检查 tkinter 是否安装？
A: 运行 `python -m tkinter`，如果弹出窗口说明已安装。

### Q: GUI 无法启动？
A: 
1. 确保安装了所有依赖: `pip install -r requirements.txt`
2. 运行测试: `python test_tk_gui.py`
3. 查看错误信息并按提示解决

### Q: 结果与 Excel 手算不同？
A: 本工具使用 Welch t-test（不等方差），比 Student's t-test 更稳健。确认 Excel 中使用的检验方法。

### Q: 某些行的 p 值或 q 值是 NaN？
A: 可能原因：
- 该行某组有效重复数 < 2
- 数据全为 0 或缺失过多
- 方差为 0（所有重复值完全相同）

## 🤝 分享给同事

将整个项目文件夹发送给同事，他们只需：
1. 安装 Python 3.9+ (https://www.python.org/)
2. 运行 `pip install -r requirements.txt`
3. 双击 `run_gui.bat` 启动
4. 开始使用！

或者打包成 exe 文件直接分发（见"打包成可执行文件"部分）。

## 📜 许可

本项目为开源工具，可自由使用和修改。

## 🙏 致谢

感谢所有使用本工具的医学生和研究人员！

---

**准备好了吗？** 👉 查看 [START_HERE.md](START_HERE.md) 开始您的数据分析之旅！ 🚀

