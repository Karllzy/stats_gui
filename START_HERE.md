# 🎉 pqstats 统计分析工具 - 立即开始

## ✅ 项目已完成！

您的统计分析工具已经完全构建完成，包含图形界面和命令行两种使用方式。

## 🚀 立即开始 (3 个简单步骤)

### 第 1 步：安装依赖

在命令行中运行：

```bash
pip install -r requirements.txt
```

或使用 uv (更快):

```bash
uv pip install -e .
```

### 第 2 步：启动 GUI

**Windows 用户**:
- 双击 `run_gui.bat` 文件

**Mac/Linux 用户**:
- 在终端运行: `bash run_gui.sh`

**或者任何系统都可以运行**:
```bash
python src/app_tk.py
```

### 第 3 步：使用界面

图形界面会自动打开

1. 📁 点击 **"选择数据文件"** 选择 `test_data/工作簿4.xlsx`
2. 🔍 点击 **"自动识别列"** 按钮
3. 🚀 点击 **"开始分析"** 按钮
4. 📊 查看结果和火山图
5. 💾 保存 Excel 结果和火山图

## 📖 完整文档

- **QUICKSTART.md** - 5分钟快速指南 ⭐ 推荐首次阅读
- **README_GUI.md** - GUI 详细使用说明
- **src/README.md** - 统计方法和完整功能说明
- **PROJECT_SUMMARY.md** - 项目总结和技术细节

## 🧪 快速测试

如果想测试命令行版本：

```bash
python test_analysis.py
```

这将分析测试数据并生成:
- `test_output.xlsx` - 统计结果
- `test_volcano.png` - 火山图

## 💡 功能亮点

✅ **图形化界面** - 无需编程，点击即用  
✅ **自动识别列** - 智能识别"对照组N"和"实验组N"  
✅ **严谨统计** - Welch t-test + BH-FDR 校正  
✅ **火山图** - 专业的可视化效果  
✅ **完整输出** - Excel多工作表 + 高清图片  
✅ **本地运行** - 数据安全，不上传服务器  

## ⚡ 快速命令参考

```bash
# 启动 GUI (Tkinter 版本)
python src/app_tk.py
# 或双击 run_gui.bat (Windows) / run_gui.sh (Mac/Linux)

# 命令行分析
python -m src.analyze_table test_data/工作簿4.xlsx --volcano volcano.png

# 查看所有选项
python -m src.analyze_table --help

# 运行测试
python test_analysis.py
```

## 📂 项目文件说明

```
stats_gui/
├── src/
│   ├── stats_core.py      # 核心统计函数
│   ├── analyze_table.py   # 命令行接口
│   └── app.py             # Streamlit GUI
├── test_data/
│   └── 工作簿4.xlsx       # 测试数据
├── run_gui.bat            # GUI启动脚本 (Windows)
├── run_gui.sh             # GUI启动脚本 (Mac/Linux)
└── test_analysis.py       # 测试脚本
```

## ❓ 遇到问题？

### Python 未安装？
访问 https://www.python.org/downloads/ 下载安装 Python 3.9 或更高版本

### GUI 无法启动？
确保已安装依赖：
```bash
pip install -r requirements.txt
```

然后运行：
```bash
python src/app_tk.py
```

### Tkinter 缺失？
Tkinter 通常内置在 Python 中。如果提示缺失：
- **Windows**: 重新安装 Python 并确保勾选 "tcl/tk and IDLE"
- **Mac**: `brew install python-tk`
- **Linux**: `sudo apt-get install python3-tk`

## 🎯 下一步

1. ✅ 安装依赖
2. ✅ 启动 GUI
3. ✅ 用测试数据试一试
4. ✅ 分析您自己的数据
5. ✅ 调整参数优化结果
6. ✅ 分享给同事使用

## 📧 分享给同事

### 方式 1: 打包成 exe（最简单）⭐

```bash
# 1. 打包
build_exe.bat  # 或 build_exe.sh

# 2. 分发文件
dist/pqstats_gui.exe  # 单个文件，无需安装 Python！
```

同事只需双击 `pqstats_gui.exe` 即可使用！

### 方式 2: 分享源码

将整个 `stats_gui` 文件夹发送给同事，他们需要：
1. 安装 Python 和依赖
2. 双击 `run_gui.bat` (或运行 `run_gui.sh`)
3. 开始使用！

---

**准备好了吗？开始您的数据分析之旅吧！** 🎉

👉 首先运行: `pip install -r requirements.txt`  
👉 然后双击: `run_gui.bat`  
👉 或打包分发: `build_exe.bat`  
👉 查看详情: `QUICKSTART.md`

