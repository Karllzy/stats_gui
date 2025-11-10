# pqstats：FC / p / q 统计小工具

> 🎯 **快速开始**: 查看 [QUICKSTART.md](../QUICKSTART.md) 5分钟上手指南

## 1) 任务描述（做什么 & 适用场景）

给定一张包含"对照组多列 + 实验组多列"的表达/蛋白质定量数据表，本工具提供 **图形化界面 (GUI)** 和 **命令行 (CLI)** 两种方式批量计算：

* 两组均值（control mean / experimental mean）
* Fold Change（FC）与 log₂FC
* p 值（Welch 双侧 t 检验）
* q 值（Benjamini–Hochberg 严格 FDR 校正）
  并可输出火山图用于快速筛选差异显著分子。目标是替代在 Excel 中手动写公式的繁琐步骤，保证可重复性与一致性，便于医学生同学们快速完成数据分析。

---

## 2) 功能概览

* 自动识别列名模式：`对照组1..N`、`实验组1..N`（也可手动指定列名）
* 允许缺失值（NaN），均值按列内有效数计算
* Welch t-test（不等方差，双侧）计算 p 值
* 严格 BH-FDR（对有限 p 值排序后做单调校正）输出 q 值
* 依据阈值生成显著性标记与方向标签（Up/Down/NS）
* 可选生成火山图（`log2FC` vs `-log10(q)`）
* 结果与原表、参数一并写入一个 Excel（便于审计与复现）

---

## 3) 数学与统计方法

* 对照组均值：`mean(control_rep1..repK)`
* 实验组均值：`mean(treated_rep1..repM)`
* FC：`experimental_mean / control_mean`；`log2FC = log2(FC)`
* p 值：Welch’s t-test（`scipy.stats.ttest_ind(equal_var=False)`，双尾）
* q 值：Benjamini–Hochberg FDR，先对有限 p 值排序，再单调校正，缺失 p 值不参与 FDR

注意：每组有效重复数 < 2 时该行 p 值输出 NaN；相应 q 值也为 NaN。

---

## 4) 安装

```bash
pip install -r requirements.txt
```

---

## 5) 快速开始

### GUI 图形界面 (推荐医学生使用)

```bash
# 启动 GUI
streamlit run src/app.py

# 或者双击 run_gui.bat (Windows) / run_gui.sh (Mac/Linux)
```

浏览器自动打开后：
1. 上传数据文件
2. 点击"自动识别"或手动选择列
3. 调整参数
4. 点击"开始分析"
5. 下载结果

详细使用说明：[README_GUI.md](../README_GUI.md)

### 命令行 (适合批处理)

```bash
# 自动识别"对照组N / 实验组N"列名
python -m src.analyze_table 工作簿4.xlsx --sheet Sheet1 --volcano volcano.png

# 若列名自定义，显式指定（示例）
python -m src.analyze_table data.xlsx \
  --control ctrl_A ctrl_B ctrl_C \
  --exp treat_A treat_B treat_C \
  --desc Description \
  --alpha 0.05 --lfc 1.0 \
  --volcano volcano.png
```

运行后会在与输入同目录下生成：

* `*_stats.xlsx`：包含 `Source`（原始表）、`Results`（统计结果）、`Params`（运行参数）
* 可选 `volcano.png`：火山图

---

## 6) 参数说明

### GUI 界面参数
- **显著性阈值 (α)**: 0.01-0.10，默认 0.05
- **log₂FC 阈值**: 0.5-2.0，默认 1.0
- 列选择：自动识别或手动选择
- 火山图：可选生成

### 命令行参数

* `input`：输入表（`.xlsx/.xls/.csv/.tsv`）
* `--sheet`：Excel 工作表名（默认第一个）
* `--control`：对照组列名列表，空格分隔（未提供则自动匹配"对照组N"）
* `--exp`：实验组列名列表，空格分隔（未提供则自动匹配"实验组N"）
* `--desc`：描述列名（默认 `Description`，可为空）
* `--alpha`：显著性阈值（默认 `0.05`）
* `--lfc`：|log2FC| 阈值（默认 `1.0`）
* `--volcano`：火山图输出路径（可选）
* `-o/--output`：结果 Excel 输出路径（默认 `*_stats.xlsx`）

---

## 7) 输出列说明（Results）

* `对照组均值`、`实验组均值`：两组均值（忽略 NaN）
* `fc`、`log2fc`：倍数变化及其对数
* `p_value`：Welch 双侧 t 检验 p 值
* `q_value`：严格 BH-FDR 校正后 q 值（仅对有限 p 值计算）
* `significant`：布尔值，满足 `|log2fc| ≥ lfc` 且 `q < alpha`
* `direction`：`Up` / `Down` / `NS`

---

## 8) 火山图

横轴 `log2FC`，纵轴 `-log10(q)`；建议配合阈值（例如 `|log2FC|≥1` 且 `q<0.05`）进行显著点标注或着色。如需图上标注/阈值线，可在脚本内追加对应代码或提出需求扩展。

---

## 9) 分享给同事使用

### 方式一：分享整个项目 (推荐)
将整个项目文件夹打包发送，同事只需：
1. 安装 Python 和依赖: `pip install -r requirements.txt`
2. 双击 `run_gui.bat` 启动 GUI
3. 或查看 `QUICKSTART.md` 快速开始

### 方式二：打包命令行版本
```bash
pip install pyinstaller
pyinstaller --clean --onefile src/analyze_table.py --name pqstats
# 生成 dist/pqstats.exe (Windows) 或 dist/pqstats (Mac/Linux)
```

运行示例：
```bash
./pqstats 工作簿4.xlsx --sheet Sheet1 --volcano volcano.png
```

**注意**: Streamlit GUI 不适合打包为单文件，建议使用方式一分享。

---

## 10) 常见问题

* 结果与 Excel 中的手算不同？
  请确认 Excel 中是否使用了等方差 t 检验或不等方差 Welch 检验；本工具固定为 Welch（更稳健）。
* p 或 q 为 NaN？
  通常是某行某组有效重复数 < 2 或该行为 0/空列过多。请检查该行原始数据。
* 列名无法识别？
  使用 `--control/--exp` 明确指定列名，或调整输入表头为“对照组1..N / 实验组1..N”。

---
