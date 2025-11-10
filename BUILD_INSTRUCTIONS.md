# pqstats GUI - 打包说明

## 📦 使用 PyInstaller 打包成可执行文件

### 方法 1: 使用打包脚本（推荐）⭐

这是最简单的方式！

#### Windows
```bash
# 双击运行
build_exe.bat

# 或在命令行运行
build_exe.bat
```

#### Mac/Linux
```bash
# 在终端运行
bash build_exe.sh

# 或给脚本添加执行权限后运行
chmod +x build_exe.sh
./build_exe.sh
```

### 方法 2: 使用 spec 配置文件

```bash
# 使用预配置的 spec 文件
pyinstaller pqstats_gui.spec
```

### 方法 3: 手动命令

#### Windows
```bash
pyinstaller --clean --onefile --windowed ^
    --name pqstats_gui ^
    --add-data "src;src" ^
    --hidden-import=scipy.special.cython_special ^
    --hidden-import=scipy.linalg.cython_blas ^
    --hidden-import=scipy.linalg.cython_lapack ^
    --collect-data matplotlib ^
    --collect-data seaborn ^
    src\app_tk.py
```

#### Mac/Linux
```bash
pyinstaller --clean --onefile --windowed \
    --name pqstats_gui \
    --add-data "src:src" \
    --hidden-import=scipy.special.cython_special \
    --hidden-import=scipy.linalg.cython_blas \
    --hidden-import=scipy.linalg.cython_lapack \
    --collect-data matplotlib \
    --collect-data seaborn \
    src/app_tk.py
```

## 📋 打包前准备

### 1. 安装 PyInstaller
```bash
pip install pyinstaller
```

### 2. 确保所有依赖已安装
```bash
pip install -r requirements.txt
```

### 3. 测试应用是否正常运行
```bash
python src/app_tk.py
```

## 🎯 打包参数说明

- `--clean`: 清理之前的构建缓存
- `--onefile`: 打包成单个可执行文件
- `--windowed`: 不显示控制台窗口（GUI 应用）
- `--name`: 指定输出文件名
- `--add-data`: 添加数据文件（源码模块）
- `--hidden-import`: 显式导入隐藏的依赖
- `--collect-data`: 收集包的数据文件
- `--icon`: 设置应用图标（可选）

## 📁 输出文件

打包完成后，文件结构：

```
stats_gui/
├── dist/
│   └── pqstats_gui.exe      # Windows 可执行文件
│   └── pqstats_gui           # Mac/Linux 可执行文件
├── build/                    # 临时构建文件（可删除）
└── pqstats_gui.spec         # PyInstaller 配置文件
```

## 📊 文件大小

预期文件大小：
- **Windows**: ~100-150 MB
- **Mac**: ~100-150 MB
- **Linux**: ~80-120 MB

**为什么这么大？**
- 包含了完整的 Python 解释器
- 包含了所有依赖库（numpy, pandas, scipy, matplotlib 等）
- 包含了 tkinter 运行时

## ⚡ 运行打包后的文件

### Windows
```bash
# 直接双击
dist\pqstats_gui.exe

# 或命令行运行
dist\pqstats_gui.exe
```

### Mac
```bash
# 给可执行文件添加权限
chmod +x dist/pqstats_gui

# 运行
./dist/pqstats_gui
```

### Linux
```bash
# 给可执行文件添加权限
chmod +x dist/pqstats_gui

# 运行
./dist/pqstats_gui
```

## 🚀 首次运行

**重要提示**：
1. 首次运行可能需要 5-10 秒初始化
2. 解压临时文件到系统临时目录
3. 后续运行会快很多（2-3 秒）

## 🔒 杀毒软件警告

打包的 exe 文件可能被杀毒软件误报为病毒，这是正常现象：

### 原因
- PyInstaller 打包的文件包含 Python 解释器
- 动态加载代码的行为可能触发启发式检测
- 没有数字签名

### 解决方法
1. **添加信任白名单**（推荐）
   - 将 pqstats_gui.exe 添加到杀毒软件白名单
   
2. **申请数字签名**（企业使用）
   - 购买代码签名证书
   - 使用 signtool 签名
   
3. **提交误报申报**
   - 向杀毒软件厂商提交样本
   - 说明这是正常的科学计算工具

## 📋 分发清单

分发给同事时，建议包含：

### 最小分发（仅可执行文件）
```
pqstats_gui.exe  # 或 pqstats_gui (Mac/Linux)
```

### 完整分发（推荐）
```
pqstats_gui.exe              # 可执行文件
START_HERE.md                # 快速开始指南
README_TKGUI.md              # 详细使用说明
test_data/
  └── 工作簿4.xlsx           # 测试数据
```

## 🐛 打包常见问题

### Q1: 打包失败，提示找不到模块
**解决**：添加 `--hidden-import` 参数
```bash
--hidden-import=缺失的模块名
```

### Q2: 打包的文件太大
**解决**：
- 使用虚拟环境打包（只包含必要的库）
- 排除不需要的模块（如 streamlit）
- 考虑使用 `--onedir` 模式

### Q3: 运行时提示找不到文件
**解决**：确保使用 `--add-data` 添加了所有需要的数据文件

### Q4: Mac 上提示"无法验证开发者"
**解决**：
```bash
# 方法 1: 右键点击 -> 打开
# 方法 2: 移除隔离属性
xattr -cr dist/pqstats_gui
```

### Q5: Linux 上提示权限不足
**解决**：
```bash
chmod +x dist/pqstats_gui
```

### Q6: 打包后运行很慢
**原因**：首次运行需要解压，正常现象
**优化**：
- 使用 `--onedir` 模式（目录模式，启动更快）
- 但文件会更多

## 🎨 添加自定义图标（可选）

### 1. 准备图标文件
- Windows: `.ico` 格式（推荐 256x256）
- Mac: `.icns` 格式
- Linux: `.png` 格式

### 2. 修改打包命令
```bash
pyinstaller ... --icon=path/to/icon.ico ...
```

### 3. 或修改 spec 文件
```python
exe = EXE(
    ...
    icon='path/to/icon.ico'
)
```

## 📦 高级打包选项

### 选项 1: 单目录模式（启动更快）
```bash
pyinstaller --onedir --windowed src/app_tk.py
```
优点：启动快
缺点：文件多（一个文件夹）

### 选项 2: 单文件模式（当前使用）
```bash
pyinstaller --onefile --windowed src/app_tk.py
```
优点：只有一个文件
缺点：首次启动慢

### 选项 3: 使用 UPX 压缩
```bash
pip install pyinstaller[encryption]
pyinstaller --onefile --windowed --upx-dir=/path/to/upx src/app_tk.py
```
优点：文件更小
缺点：可能触发更多杀毒软件警报

## 🔧 调试打包问题

### 1. 生成调试版本
```bash
pyinstaller --onefile --console src/app_tk.py
```
注意：使用 `--console` 而不是 `--windowed`，可以看到错误信息

### 2. 查看依赖分析
```bash
pyi-archive_viewer dist/pqstats_gui.exe
```

### 3. 测试导入
```python
# 在打包前测试
python -c "import src.app_tk; print('OK')"
```

## 📊 性能对比

| 模式 | 文件数量 | 文件大小 | 启动时间 | 分发便利 |
|------|---------|---------|---------|---------|
| --onefile | 1 个 | 100-150MB | 5-10 秒 | ⭐⭐⭐⭐⭐ |
| --onedir | 多个 | 150-200MB | 2-3 秒 | ⭐⭐⭐ |
| 源码运行 | 多个 | 10MB | 1-2 秒 | ⭐ |

## ✅ 验证打包结果

### 1. 测试基本功能
- [ ] 可以启动应用
- [ ] 可以选择文件
- [ ] 可以自动识别列
- [ ] 可以运行分析
- [ ] 可以保存结果
- [ ] 可以显示火山图

### 2. 测试不同环境
- [ ] 在没有 Python 的电脑上运行
- [ ] 在不同版本的 Windows 上运行
- [ ] 测试文件大小是否合理

### 3. 压力测试
- [ ] 大数据文件（>10MB）
- [ ] 多列数据（>100 列）
- [ ] 多次运行不崩溃

## 🎯 推荐工作流

```bash
# 1. 开发和测试
python src/app_tk.py

# 2. 确保所有功能正常
python test_tk_gui.py
python test_analysis.py

# 3. 打包
build_exe.bat  # 或 build_exe.sh

# 4. 测试打包后的程序
dist/pqstats_gui.exe

# 5. 分发
# 将 dist/pqstats_gui.exe 和文档一起打包发送
```

## 📮 分发建议

### 方式 1: 邮件分发（小团队）
- 压缩 dist 文件夹
- 附上 START_HERE.md
- 提醒添加杀毒软件白名单

### 方式 2: 网盘分发（大团队）
- 上传到公司网盘
- 创建使用文档链接
- 提供技术支持联系方式

### 方式 3: USB 分发（现场）
- 准备 USB 驱动器
- 包含 exe 和示例数据
- 现场演示使用方法

## 🆘 获取帮助

如果打包过程中遇到问题：

1. 检查 PyInstaller 日志
2. 查看 `build/pqstats_gui/warn-pqstats_gui.txt`
3. 尝试使用 `--debug=all` 选项
4. 搜索 PyInstaller 文档和社区

---

**祝打包顺利！** 🎉

如有问题，请查看日志文件或联系技术支持。

