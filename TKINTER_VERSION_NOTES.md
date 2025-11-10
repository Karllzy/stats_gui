# Tkinter 版本更新说明

## 更新时间
2025-11-10

## 更新原因
Streamlit 版本在实际使用中遇到相对导入问题，且打包分发不便。改用 Tkinter 作为 GUI 框架，具有以下优势：

1. **内置支持** - 无需安装额外依赖
2. **启动快速** - 直接运行，无需启动 Web 服务器
3. **易于打包** - PyInstaller 可轻松打包成 exe
4. **更轻量** - 资源占用少，运行流畅

## 主要变更

### 新增文件
- **`src/app_tk.py`** - Tkinter GUI 应用（替代 `src/app.py`）
- **`README_TKGUI.md`** - Tkinter GUI 详细使用文档

### 修改文件
- **`run_gui.bat`** - 改为启动 Tkinter 版本
- **`run_gui.sh`** - 改为启动 Tkinter 版本
- **`requirements.txt`** - 移除 streamlit 依赖
- **`pyproject.toml`** - 移除 streamlit 依赖
- **`START_HERE.md`** - 更新为 Tkinter 使用说明
- **`QUICKSTART.md`** - 更新为 Tkinter 使用说明

### 保留文件
- **`src/app.py`** - Streamlit 版本（保留，但不推荐使用）
- **`README_GUI.md`** - Streamlit 文档（保留供参考）

## 使用方式

### 启动 Tkinter GUI（推荐）
```bash
# 方式 1: 双击启动脚本
双击 run_gui.bat (Windows) 或 run_gui.sh (Mac/Linux)

# 方式 2: 命令行
python src/app_tk.py
```

### 如果仍想使用 Streamlit 版本
```bash
# 安装 streamlit
pip install streamlit

# 需要修改 src/app.py 的导入方式（见下方说明）

# 启动
streamlit run src/app.py
```

## Streamlit 导入问题修复

如果您想继续使用 Streamlit 版本，需要修改 `src/app.py` 的导入语句：

```python
# 原代码（相对导入）
from .stats_core import (
    auto_detect_columns,
    ...
)

# 改为（添加父目录到路径）
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import stats_core
from stats_core import (
    auto_detect_columns,
    ...
)
```

## 功能对比

| 功能 | Tkinter | Streamlit |
|------|---------|-----------|
| 文件选择 | ✅ | ✅ |
| 自动列识别 | ✅ | ✅ |
| 手动列选择 | ✅ | ✅ |
| 参数调整 | ✅ | ✅ |
| 统计分析 | ✅ | ✅ |
| 结果显示 | ✅ | ✅ |
| 火山图显示 | ✅ 新窗口 | ✅ 嵌入式 |
| Excel 保存 | ✅ | ✅ |
| 图片保存 | ✅ | ✅ |
| 安装依赖 | 无（内置） | 需要 streamlit |
| 启动速度 | 快（秒级） | 慢（需启动服务） |
| 打包难度 | 简单 | 困难 |
| 界面风格 | 传统桌面 | 现代 Web |

## Tkinter GUI 特点

### 优点
1. **无需浏览器** - 原生桌面应用
2. **快速启动** - 1-2 秒即可打开
3. **打包方便** - 可打包成单个 exe 文件
4. **资源占用低** - 内存和 CPU 占用少
5. **稳定可靠** - Tkinter 是 Python 标准库的一部分

### 界面特性
1. **标签页设计** - 分为"数据输入"和"分析结果"两个标签
2. **拖拽列选择** - 可视化的列选择界面
3. **实时参数调整** - 滑块控制参数
4. **后台分析** - 分析时界面不卡顿
5. **独立火山图窗口** - 可以同时查看多个图表

### 使用技巧
1. **批量文件处理** - 可以同时打开多个 GUI 窗口
2. **快速测试** - 用测试数据熟悉界面后再用真实数据
3. **参数实验** - 可以多次运行，尝试不同参数组合

## 打包成可执行文件

Tkinter 版本可以轻松打包成独立的 exe 文件，无需 Python 环境：

```bash
# 安装 PyInstaller
pip install pyinstaller

# 打包（单文件，无控制台）
pyinstaller --clean --onefile --windowed src/app_tk.py --name pqstats_gui

# 输出文件
# Windows: dist/pqstats_gui.exe
# Mac: dist/pqstats_gui
# Linux: dist/pqstats_gui
```

打包后的文件可以直接分发给同事使用，无需安装 Python 或任何依赖。

## 迁移建议

如果您之前使用 Streamlit 版本：

1. ✅ 安装更新后的依赖
   ```bash
   pip install -r requirements.txt
   ```

2. ✅ 使用新的启动方式
   ```bash
   python src/app_tk.py
   ```
   或双击 `run_gui.bat`

3. ✅ 功能完全相同，只是界面不同

4. ✅ 所有数据文件、结果文件完全兼容

## 技术细节

### Tkinter GUI 架构
- **主窗口**: 1200x800 像素
- **布局管理器**: Pack 和 Grid 混合
- **多线程**: 分析过程在后台线程运行
- **matplotlib 集成**: 使用 TkAgg 后端

### 核心组件
- `PQStatsGUI` 类 - 主应用类
- `ttk.Notebook` - 标签页容器
- `Listbox` - 列选择列表
- `ttk.Treeview` - 结果表格
- `FigureCanvasTkAgg` - 图表显示

## 常见问题

### Q: Tkinter 需要单独安装吗？
A: 不需要，Tkinter 是 Python 标准库的一部分。

### Q: 如果提示找不到 tkinter？
A: 
- Windows: 重新安装 Python，勾选 "tcl/tk and IDLE"
- Mac: `brew install python-tk`
- Linux: `sudo apt-get install python3-tk`

### Q: Tkinter 界面不够美观？
A: 使用了 ttk 主题来改善外观。如需更美观的界面，可以考虑 PyQt/PySide，但需要额外依赖。

### Q: 可以自定义界面吗？
A: 可以，修改 `src/app_tk.py` 即可自定义颜色、字体、布局等。

### Q: Tkinter 支持高 DPI 显示吗？
A: 支持，但在某些 Windows 系统上可能需要手动设置 DPI 感知。

## 总结

Tkinter 版本是更实用的选择，特别是对于：
- 需要分发给同事使用
- 希望快速启动
- 不想依赖浏览器
- 需要打包成独立程序

核心统计功能完全相同，只是展现方式不同。建议使用 Tkinter 版本！

---

**推荐**: 使用 Tkinter GUI (`src/app_tk.py`)  
**备选**: 命令行 CLI (`src/analyze_table.py`)  
**不推荐**: Streamlit GUI (需要额外配置)

