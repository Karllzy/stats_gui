"""
Tkinter GUI for pqstats
User-friendly interface for statistical analysis
"""

import sys
import threading
from pathlib import Path
from tkinter import (
    Tk, Frame, Label, Button, Entry, Listbox, Scrollbar, Canvas,
    StringVar, BooleanVar, DoubleVar, IntVar,
    filedialog, messagebox, ttk
)
from tkinter import LEFT, RIGHT, TOP, BOTTOM, BOTH, X, Y, VERTICAL, HORIZONTAL, END, W, E, N, S
import webbrowser

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

# Handle module import for both development and packaged environments
if getattr(sys, 'frozen', False):
    # Running as packaged executable
    if hasattr(sys, '_MEIPASS'):
        sys.path.insert(0, sys._MEIPASS)
else:
    # Running as script - add src directory to path
    sys.path.insert(0, str(Path(__file__).parent))

# Import stats_core
import stats_core
from stats_core import (
    auto_detect_columns,
    calculate_statistics,
    save_results_to_excel,
    create_volcano_plot,
    create_heatmap,
    load_data
)


class PQStatsGUI:
    """Main GUI application for pqstats."""
    
    def __init__(self, root):
        """Initialize the GUI."""
        self.root = root
        self.root.title("pqstats - FC / p / q 统计分析工具")
        
        # Set minimum window size and make it resizable
        self.root.minsize(900, 600)
        
        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Set window size to 80% of screen size
        window_width = int(screen_width * 0.8)
        window_height = int(screen_height * 0.8)
        
        # Calculate position to center window
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        
        # Handle window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Data variables
        self.df = None
        self.results_df = None
        self.params = {}
        self.input_file = None
        self.sheet_name = None
        
        # GUI variables
        self.alpha_var = DoubleVar(value=0.05)
        self.lfc_var = DoubleVar(value=1.0)
        self.generate_volcano_var = BooleanVar(value=True)
        self.status_var = StringVar(value="就绪")
        
        # Volcano plot labeling options - Group 1
        self.label_group1_criterion_var = StringVar(value="综合得分")
        self.label_group1_order_var = StringVar(value="最小")
        self.label_group1_count_var = IntVar(value=0)
        
        # Volcano plot labeling options - Group 2
        self.label_group2_criterion_var = StringVar(value="q值")
        self.label_group2_order_var = StringVar(value="最小")
        self.label_group2_count_var = IntVar(value=0)
        
        # Label style choice
        self.label_style_var = StringVar(value="数字图例")
        
        # Font size and manual labels
        self.label_font_size_var = IntVar(value=8)
        self.manual_labels_var = StringVar(value="")
        
        # Column selections
        self.control_cols = []
        self.exp_cols = []
        self.desc_col = None
        
        # Setup GUI
        self.setup_gui()
        
    def setup_gui(self):
        """Setup the GUI layout."""
        # Menu bar
        menubar = ttk.Frame(self.root)
        menubar.pack(side=TOP, fill=X, padx=5, pady=5)
        
        # Title
        title_frame = Frame(self.root, bg="#2E86AB")
        title_frame.pack(side=TOP, fill=X)
        
        title_label = Label(
            title_frame, 
            text="📊 pqstats: FC / p / q 统计分析工具",
            font=("Arial", 16, "bold"),
            bg="#2E86AB",
            fg="white",
            pady=10
        )
        title_label.pack()
        
        # Main container with notebook (tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=BOTH, expand=True, padx=5, pady=5)
        
        # Tab 1: Data Input
        self.setup_input_tab()
        
        # Tab 2: Results
        self.setup_results_tab()
        
        # Status bar
        status_frame = Frame(self.root, relief="sunken", bd=1)
        status_frame.pack(side=BOTTOM, fill=X)
        
        status_label = Label(
            status_frame,
            textvariable=self.status_var,
            anchor=W,
            padx=10,
            pady=5
        )
        status_label.pack(fill=X)
        
    def setup_input_tab(self):
        """Setup the data input tab."""
        input_frame = Frame(self.notebook)
        self.notebook.add(input_frame, text="1. 数据输入和设置")
        
        # Create a canvas with scrollbar for scrolling support
        canvas_widget = Canvas(input_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(input_frame, orient=VERTICAL, command=canvas_widget.yview)
        scrollable_frame = Frame(canvas_widget)
        
        # Store canvas widget and scrollable frame for later use
        self.input_canvas = canvas_widget
        self.input_scrollable_frame = scrollable_frame
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas_widget.configure(scrollregion=canvas_widget.bbox("all"))
        )
        
        # Create window and configure it to expand with canvas width
        canvas_window = canvas_widget.create_window((0, 0), window=scrollable_frame, anchor="nw")
        
        # Make scrollable_frame expand to canvas width
        def on_canvas_configure(event):
            # Set the width of the scrollable_frame to match canvas width
            canvas_width = event.width
            canvas_widget.itemconfig(canvas_window, width=canvas_width)
        
        canvas_widget.bind("<Configure>", on_canvas_configure)
        canvas_widget.configure(yscrollcommand=scrollbar.set)
        
        # Pack scrollbar and canvas
        scrollbar.pack(side=RIGHT, fill=Y)
        canvas_widget.pack(side=LEFT, fill=BOTH, expand=True)
        
        # Enable mouse wheel scrolling
        def on_mousewheel(event):
            canvas_widget.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        # Bind mousewheel only when mouse is over the canvas
        def bind_mousewheel(event):
            canvas_widget.bind_all("<MouseWheel>", on_mousewheel)
        
        def unbind_mousewheel(event):
            canvas_widget.unbind_all("<MouseWheel>")
        
        canvas_widget.bind("<Enter>", bind_mousewheel)
        canvas_widget.bind("<Leave>", unbind_mousewheel)
        
        # Use scrollable_frame as the main container
        canvas = scrollable_frame
        
        # File selection section
        file_section = ttk.LabelFrame(canvas, text="文件选择", padding=10)
        file_section.pack(fill=X, padx=10, pady=5)
        
        self.file_label = Label(file_section, text="未选择文件", fg="gray", anchor=W)
        self.file_label.pack(fill=X, pady=5)
        
        btn_frame = Frame(file_section)
        btn_frame.pack(fill=X)
        
        Button(
            btn_frame,
            text="📁 选择数据文件",
            command=self.select_file,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        ).pack(side=LEFT, padx=5)
        
        # Sheet selection (will be shown when Excel file is loaded)
        self.sheet_frame = Frame(file_section)
        self.sheet_label = Label(self.sheet_frame, text="工作表:")
        self.sheet_var = StringVar()
        self.sheet_combo = ttk.Combobox(self.sheet_frame, textvariable=self.sheet_var, state="readonly")
        
        # Column selection section
        col_section = ttk.LabelFrame(canvas, text="列选择", padding=10)
        col_section.pack(fill=BOTH, expand=True, padx=10, pady=5)
        
        # Auto-detect button
        Button(
            col_section,
            text="🔍 自动识别列",
            command=self.auto_detect,
            bg="#2196F3",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        ).pack(pady=5)
        
        # Column selection lists
        list_frame = Frame(col_section)
        list_frame.pack(fill=BOTH, expand=True, pady=5)
        
        # Available columns
        avail_frame = Frame(list_frame)
        avail_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        Label(avail_frame, text="可用列:", font=("Arial", 10, "bold")).pack()
        
        avail_scroll = Scrollbar(avail_frame)
        avail_scroll.pack(side=RIGHT, fill=Y)
        
        self.avail_listbox = Listbox(avail_frame, selectmode="multiple", yscrollcommand=avail_scroll.set)
        self.avail_listbox.pack(fill=BOTH, expand=True)
        avail_scroll.config(command=self.avail_listbox.yview)
        
        # Middle buttons
        btn_middle = Frame(list_frame)
        btn_middle.pack(side=LEFT, padx=5)
        
        Button(btn_middle, text="→ 对照组", command=self.add_to_control, width=10).pack(pady=5)
        Button(btn_middle, text="→ 实验组", command=self.add_to_exp, width=10).pack(pady=5)
        Button(btn_middle, text="← 移除", command=self.remove_from_groups, width=10).pack(pady=5)
        
        # Selected columns frame
        selected_frame = Frame(list_frame)
        selected_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        # Control group
        ctrl_frame = Frame(selected_frame)
        ctrl_frame.pack(fill=BOTH, expand=True, pady=2)
        
        Label(ctrl_frame, text="对照组:", font=("Arial", 10, "bold"), fg="#D32F2F").pack()
        
        ctrl_scroll = Scrollbar(ctrl_frame)
        ctrl_scroll.pack(side=RIGHT, fill=Y)
        
        self.control_listbox = Listbox(ctrl_frame, selectmode="multiple", yscrollcommand=ctrl_scroll.set)
        self.control_listbox.pack(fill=BOTH, expand=True)
        ctrl_scroll.config(command=self.control_listbox.yview)
        
        # Experimental group
        exp_frame = Frame(selected_frame)
        exp_frame.pack(fill=BOTH, expand=True, pady=2)
        
        Label(exp_frame, text="实验组:", font=("Arial", 10, "bold"), fg="#1976D2").pack()
        
        exp_scroll = Scrollbar(exp_frame)
        exp_scroll.pack(side=RIGHT, fill=Y)
        
        self.exp_listbox = Listbox(exp_frame, selectmode="multiple", yscrollcommand=exp_scroll.set)
        self.exp_listbox.pack(fill=BOTH, expand=True)
        exp_scroll.config(command=self.exp_listbox.yview)
        
        # Description column
        desc_frame = Frame(col_section)
        desc_frame.pack(fill=X, pady=5)
        
        Label(desc_frame, text="描述列 (可选):").pack(side=LEFT, padx=5)
        self.desc_var = StringVar(value="None")
        self.desc_combo = ttk.Combobox(desc_frame, textvariable=self.desc_var, state="readonly")
        self.desc_combo.pack(side=LEFT, fill=X, expand=True, padx=5)
        
        # Parameters section
        param_section = ttk.LabelFrame(canvas, text="统计参数", padding=10)
        param_section.pack(fill=X, padx=10, pady=5)
        
        # Alpha
        alpha_frame = Frame(param_section)
        alpha_frame.pack(fill=X, pady=5)
        
        Label(alpha_frame, text="显著性阈值 (α):").pack(side=LEFT, padx=5)
        alpha_scale = ttk.Scale(
            alpha_frame,
            from_=0.01,
            to=0.10,
            orient=HORIZONTAL,
            variable=self.alpha_var,
            command=lambda v: self.alpha_label.config(text=f"{float(v):.3f}")
        )
        alpha_scale.pack(side=LEFT, fill=X, expand=True, padx=5)
        self.alpha_label = Label(alpha_frame, text=f"{self.alpha_var.get():.3f}", width=6)
        self.alpha_label.pack(side=LEFT)
        
        # LFC
        lfc_frame = Frame(param_section)
        lfc_frame.pack(fill=X, pady=5)
        
        Label(lfc_frame, text="log₂FC 阈值:").pack(side=LEFT, padx=5)
        lfc_scale = ttk.Scale(
            lfc_frame,
            from_=0.5,
            to=2.0,
            orient=HORIZONTAL,
            variable=self.lfc_var,
            command=lambda v: self.lfc_label.config(text=f"{float(v):.2f}")
        )
        lfc_scale.pack(side=LEFT, fill=X, expand=True, padx=5)
        self.lfc_label = Label(lfc_frame, text=f"{self.lfc_var.get():.2f}", width=6)
        self.lfc_label.pack(side=LEFT)
        
        # Volcano plot option
        ttk.Checkbutton(
            param_section,
            text="生成火山图",
            variable=self.generate_volcano_var
        ).pack(anchor=W, pady=5)
        
        # Volcano plot labeling options (in a sub-frame)
        label_section = ttk.LabelFrame(param_section, text="火山图标注选项", padding=10)
        label_section.pack(fill=X, pady=5)
        
        # Label style selection
        style_frame = Frame(label_section)
        style_frame.pack(fill=X, pady=5)
        Label(style_frame, text="标注方式:", font=("Arial", 9, "bold")).pack(side=LEFT, padx=5)
        style_combo = ttk.Combobox(
            style_frame,
            textvariable=self.label_style_var,
            values=["数字图例", "直线引出"],
            state="readonly",
            width=12
        )
        style_combo.pack(side=LEFT, padx=5)
        Label(style_frame, text="(数字图例：无重叠；直线引出：直接标注)", fg="gray", font=("Arial", 8)).pack(side=LEFT, padx=5)
        
        # Label Group 1
        group1_frame = Frame(label_section)
        group1_frame.pack(fill=X, pady=3)
        Label(group1_frame, text="标注组1:", font=("Arial", 9, "bold")).pack(side=LEFT, padx=5)
        Label(group1_frame, text="标准:").pack(side=LEFT, padx=2)
        criterion1_combo = ttk.Combobox(
            group1_frame, 
            textvariable=self.label_group1_criterion_var,
            values=["综合得分", "q值", "p值"],
            state="readonly",
            width=10
        )
        criterion1_combo.pack(side=LEFT, padx=2)
        Label(group1_frame, text="排序:").pack(side=LEFT, padx=2)
        order1_combo = ttk.Combobox(
            group1_frame,
            textvariable=self.label_group1_order_var,
            values=["最小", "最大"],
            state="readonly",
            width=8
        )
        order1_combo.pack(side=LEFT, padx=2)
        Label(group1_frame, text="数量:").pack(side=LEFT, padx=2)
        count1_spinbox = ttk.Spinbox(group1_frame, from_=0, to=50, textvariable=self.label_group1_count_var, width=6)
        count1_spinbox.pack(side=LEFT, padx=2)
        
        # Label Group 2
        group2_frame = Frame(label_section)
        group2_frame.pack(fill=X, pady=3)
        Label(group2_frame, text="标注组2:", font=("Arial", 9, "bold")).pack(side=LEFT, padx=5)
        Label(group2_frame, text="标准:").pack(side=LEFT, padx=2)
        criterion2_combo = ttk.Combobox(
            group2_frame, 
            textvariable=self.label_group2_criterion_var,
            values=["综合得分", "q值", "p值"],
            state="readonly",
            width=10
        )
        criterion2_combo.pack(side=LEFT, padx=2)
        Label(group2_frame, text="排序:").pack(side=LEFT, padx=2)
        order2_combo = ttk.Combobox(
            group2_frame,
            textvariable=self.label_group2_order_var,
            values=["最小", "最大"],
            state="readonly",
            width=8
        )
        order2_combo.pack(side=LEFT, padx=2)
        Label(group2_frame, text="数量:").pack(side=LEFT, padx=2)
        count2_spinbox = ttk.Spinbox(group2_frame, from_=0, to=50, textvariable=self.label_group2_count_var, width=6)
        count2_spinbox.pack(side=LEFT, padx=2)
        
        # Font size
        fontsize_frame = Frame(label_section)
        fontsize_frame.pack(fill=X, pady=3)
        Label(fontsize_frame, text="标注字体大小:").pack(side=LEFT, padx=5)
        fontsize_scale = ttk.Scale(
            fontsize_frame,
            from_=6,
            to=16,
            orient=HORIZONTAL,
            variable=self.label_font_size_var,
            command=lambda v: self.fontsize_label.config(text=f"{int(float(v))}")
        )
        fontsize_scale.pack(side=LEFT, fill=X, expand=True, padx=5)
        self.fontsize_label = Label(fontsize_frame, text=f"{self.label_font_size_var.get()}", width=4)
        self.fontsize_label.pack(side=LEFT)
        
        # Manual labels (text area)
        Label(label_section, text="手动标注蛋白名称（每行一个）:").pack(anchor=W, pady=(5, 2))
        manual_text_frame = Frame(label_section)
        manual_text_frame.pack(fill=BOTH, expand=True, pady=2)
        
        manual_scroll = Scrollbar(manual_text_frame)
        manual_scroll.pack(side=RIGHT, fill=Y)
        
        from tkinter import Text
        self.manual_labels_text = Text(manual_text_frame, height=3, yscrollcommand=manual_scroll.set)
        self.manual_labels_text.pack(fill=BOTH, expand=True)
        manual_scroll.config(command=self.manual_labels_text.yview)
        
        # Analyze button
        Button(
            canvas,
            text="🚀 开始分析",
            command=self.run_analysis,
            bg="#FF5722",
            fg="white",
            font=("Arial", 12, "bold"),
            padx=40,
            pady=10
        ).pack(pady=10)
        
    def setup_results_tab(self):
        """Setup the results display tab."""
        results_frame = Frame(self.notebook)
        self.notebook.add(results_frame, text="2. 分析结果")
        
        # Summary section
        summary_section = ttk.LabelFrame(results_frame, text="统计摘要", padding=10)
        summary_section.pack(fill=X, padx=10, pady=5)
        
        self.summary_text = Label(
            summary_section,
            text="等待分析...",
            justify=LEFT,
            font=("Courier", 10)
        )
        self.summary_text.pack(fill=X)
        
        # Results table section with sub-tabs
        table_section = ttk.LabelFrame(results_frame, text="结果表", padding=10)
        table_section.pack(fill=BOTH, expand=True, padx=10, pady=5)
        
        # Create sub-notebook for different views
        self.results_notebook = ttk.Notebook(table_section)
        self.results_notebook.pack(fill=BOTH, expand=True)
        
        # Tab 1: All Results
        all_results_frame = Frame(self.results_notebook)
        self.results_notebook.add(all_results_frame, text="全部结果")
        
        tree_frame_all = Frame(all_results_frame)
        tree_frame_all.pack(fill=BOTH, expand=True)
        
        tree_scroll_y_all = Scrollbar(tree_frame_all)
        tree_scroll_y_all.pack(side=RIGHT, fill=Y)
        
        tree_scroll_x_all = Scrollbar(tree_frame_all, orient=HORIZONTAL)
        tree_scroll_x_all.pack(side=BOTTOM, fill=X)
        
        self.results_tree = ttk.Treeview(
            tree_frame_all,
            yscrollcommand=tree_scroll_y_all.set,
            xscrollcommand=tree_scroll_x_all.set
        )
        self.results_tree.pack(fill=BOTH, expand=True)
        
        tree_scroll_y_all.config(command=self.results_tree.yview)
        tree_scroll_x_all.config(command=self.results_tree.xview)
        
        # Tab 2: Up-regulated
        up_frame = Frame(self.results_notebook)
        self.results_notebook.add(up_frame, text="上调蛋白 (Up)")
        
        tree_frame_up = Frame(up_frame)
        tree_frame_up.pack(fill=BOTH, expand=True)
        
        tree_scroll_y_up = Scrollbar(tree_frame_up)
        tree_scroll_y_up.pack(side=RIGHT, fill=Y)
        
        tree_scroll_x_up = Scrollbar(tree_frame_up, orient=HORIZONTAL)
        tree_scroll_x_up.pack(side=BOTTOM, fill=X)
        
        self.up_tree = ttk.Treeview(
            tree_frame_up,
            yscrollcommand=tree_scroll_y_up.set,
            xscrollcommand=tree_scroll_x_up.set
        )
        self.up_tree.pack(fill=BOTH, expand=True)
        
        tree_scroll_y_up.config(command=self.up_tree.yview)
        tree_scroll_x_up.config(command=self.up_tree.xview)
        
        # Tab 3: Down-regulated
        down_frame = Frame(self.results_notebook)
        self.results_notebook.add(down_frame, text="下调蛋白 (Down)")
        
        tree_frame_down = Frame(down_frame)
        tree_frame_down.pack(fill=BOTH, expand=True)
        
        tree_scroll_y_down = Scrollbar(tree_frame_down)
        tree_scroll_y_down.pack(side=RIGHT, fill=Y)
        
        tree_scroll_x_down = Scrollbar(tree_frame_down, orient=HORIZONTAL)
        tree_scroll_x_down.pack(side=BOTTOM, fill=X)
        
        self.down_tree = ttk.Treeview(
            tree_frame_down,
            yscrollcommand=tree_scroll_y_down.set,
            xscrollcommand=tree_scroll_x_down.set
        )
        self.down_tree.pack(fill=BOTH, expand=True)
        
        tree_scroll_y_down.config(command=self.down_tree.yview)
        tree_scroll_x_down.config(command=self.down_tree.xview)
        
        # Download buttons
        btn_frame = Frame(results_frame)
        btn_frame.pack(fill=X, padx=10, pady=10)
        
        Button(
            btn_frame,
            text="💾 保存 Excel 结果",
            command=self.save_excel,
            bg="#4CAF50",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        ).pack(side=LEFT, padx=5)
        
        Button(
            btn_frame,
            text="💾 保存火山图",
            command=self.save_volcano,
            bg="#2196F3",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        ).pack(side=LEFT, padx=5)
        
        Button(
            btn_frame,
            text="📊 显示火山图",
            command=self.show_volcano,
            bg="#FF9800",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        ).pack(side=LEFT, padx=5)
        
        Button(
            btn_frame,
            text="🔥 显示聚类热图",
            command=self.show_heatmap,
            bg="#9C27B0",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        ).pack(side=LEFT, padx=5)
        
        Button(
            btn_frame,
            text="💾 保存热图",
            command=self.save_heatmap,
            bg="#673AB7",
            fg="white",
            font=("Arial", 10, "bold"),
            padx=20,
            pady=5
        ).pack(side=LEFT, padx=5)
        
    def select_file(self):
        """Open file dialog to select data file."""
        filename = filedialog.askopenfilename(
            title="选择数据文件",
            filetypes=[
                ("Excel files", "*.xlsx *.xls"),
                ("CSV files", "*.csv"),
                ("TSV files", "*.tsv *.txt"),
                ("All files", "*.*")
            ]
        )
        
        if filename:
            self.input_file = Path(filename)
            self.file_label.config(text=f"文件: {self.input_file.name}", fg="black")
            self.status_var.set(f"已选择文件: {self.input_file.name}")
            
            # Try to load the file
            try:
                # Check if Excel file
                if self.input_file.suffix.lower() in ['.xlsx', '.xls']:
                    xl_file = pd.ExcelFile(self.input_file)
                    sheet_names = xl_file.sheet_names
                    
                    if len(sheet_names) > 1:
                        # Show sheet selector
                        self.sheet_combo['values'] = sheet_names
                        self.sheet_combo.current(0)
                        self.sheet_label.pack(side=LEFT, padx=5)
                        self.sheet_combo.pack(side=LEFT, fill=X, expand=True, padx=5)
                        self.sheet_frame.pack(fill=X, pady=5)
                        self.sheet_name = sheet_names[0]
                    else:
                        self.sheet_name = sheet_names[0]
                        self.sheet_frame.pack_forget()
                    
                    # Load data
                    self.df = load_data(self.input_file, self.sheet_name)
                else:
                    # Load non-Excel file
                    self.df = load_data(self.input_file)
                    self.sheet_frame.pack_forget()
                
                # Update column lists
                self.update_column_lists()
                self.status_var.set(f"成功加载: {len(self.df)} 行, {len(self.df.columns)} 列")
                
            except Exception as e:
                messagebox.showerror("错误", f"加载文件失败:\n{str(e)}")
                self.status_var.set("加载文件失败")
                
    def update_column_lists(self):
        """Update the available columns list."""
        if self.df is None:
            return
        
        # Clear existing
        self.avail_listbox.delete(0, END)
        self.control_listbox.delete(0, END)
        self.exp_listbox.delete(0, END)
        
        # Add columns to available list
        for col in self.df.columns:
            self.avail_listbox.insert(END, col)
        
        # Update description combo
        desc_options = ["None"] + list(self.df.columns)
        self.desc_combo['values'] = desc_options
        self.desc_combo.current(0)
        
    def auto_detect(self):
        """Auto-detect control and experimental columns."""
        if self.df is None:
            messagebox.showwarning("警告", "请先选择数据文件")
            return
        
        try:
            detected_ctrl, detected_exp, detected_desc = auto_detect_columns(self.df)
            
            if not detected_ctrl or not detected_exp:
                messagebox.showinfo("提示", "未能自动识别列名，请手动选择")
                return
            
            # Clear current selections
            self.control_listbox.delete(0, END)
            self.exp_listbox.delete(0, END)
            
            # Add detected columns
            for col in detected_ctrl:
                self.control_listbox.insert(END, col)
                # Remove from available
                for i in range(self.avail_listbox.size()):
                    if self.avail_listbox.get(i) == col:
                        self.avail_listbox.delete(i)
                        break
            
            for col in detected_exp:
                self.exp_listbox.insert(END, col)
                # Remove from available
                for i in range(self.avail_listbox.size()):
                    if self.avail_listbox.get(i) == col:
                        self.avail_listbox.delete(i)
                        break
            
            # Set description column if detected
            if detected_desc:
                desc_options = list(self.desc_combo['values'])
                if detected_desc in desc_options:
                    self.desc_combo.current(desc_options.index(detected_desc))
            
            self.status_var.set("成功自动识别列名")
            messagebox.showinfo("成功", f"成功识别:\n对照组: {len(detected_ctrl)} 列\n实验组: {len(detected_exp)} 列")
            
        except Exception as e:
            messagebox.showerror("错误", f"自动识别失败:\n{str(e)}")
            
    def add_to_control(self):
        """Add selected columns to control group."""
        selected = self.avail_listbox.curselection()
        for idx in reversed(selected):
            col = self.avail_listbox.get(idx)
            self.control_listbox.insert(END, col)
            self.avail_listbox.delete(idx)
            
    def add_to_exp(self):
        """Add selected columns to experimental group."""
        selected = self.avail_listbox.curselection()
        for idx in reversed(selected):
            col = self.avail_listbox.get(idx)
            self.exp_listbox.insert(END, col)
            self.avail_listbox.delete(idx)
            
    def remove_from_groups(self):
        """Remove selected columns from groups back to available."""
        # From control
        selected = self.control_listbox.curselection()
        for idx in reversed(selected):
            col = self.control_listbox.get(idx)
            self.avail_listbox.insert(END, col)
            self.control_listbox.delete(idx)
        
        # From experimental
        selected = self.exp_listbox.curselection()
        for idx in reversed(selected):
            col = self.exp_listbox.get(idx)
            self.avail_listbox.insert(END, col)
            self.exp_listbox.delete(idx)
            
    def run_analysis(self):
        """Run the statistical analysis."""
        # Validate inputs
        if self.df is None:
            messagebox.showwarning("警告", "请先选择数据文件")
            return
        
        # Get column selections
        control_cols = [self.control_listbox.get(i) for i in range(self.control_listbox.size())]
        exp_cols = [self.exp_listbox.get(i) for i in range(self.exp_listbox.size())]
        
        if not control_cols or not exp_cols:
            messagebox.showwarning("警告", "请选择对照组和实验组列")
            return
        
        if len(control_cols) < 2 or len(exp_cols) < 2:
            messagebox.showwarning("警告", "每组至少需要 2 个重复样本")
            return
        
        # Get description column
        desc_col = self.desc_var.get()
        if desc_col == "None":
            desc_col = None
        
        # Get parameters
        alpha = self.alpha_var.get()
        lfc_threshold = self.lfc_var.get()
        
        # Run analysis in separate thread to avoid freezing GUI
        def analyze():
            try:
                self.status_var.set("正在计算统计量...")
                
                # Calculate statistics
                self.results_df = calculate_statistics(
                    self.df,
                    control_cols,
                    exp_cols,
                    desc_col,
                    alpha,
                    lfc_threshold
                )
                
                # Store parameters
                self.params = {
                    'input_file': str(self.input_file),
                    'sheet_name': self.sheet_name or 'default',
                    'control_columns': ', '.join(control_cols),
                    'experimental_columns': ', '.join(exp_cols),
                    'description_column': desc_col or 'None',
                    'alpha': alpha,
                    'lfc_threshold': lfc_threshold,
                    'n_total': len(self.results_df),
                    'n_significant': self.results_df['significant'].sum(),
                    'n_up': (self.results_df['direction'] == 'Up').sum(),
                    'n_down': (self.results_df['direction'] == 'Down').sum(),
                    'n_ns': (self.results_df['direction'] == 'NS').sum()
                }
                
                # Update GUI
                self.root.after(0, self.display_results)
                
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("错误", f"分析失败:\n{str(e)}"))
                self.root.after(0, lambda: self.status_var.set("分析失败"))
        
        # Start analysis thread
        threading.Thread(target=analyze, daemon=True).start()
        
    def display_results(self):
        """Display analysis results."""
        # Switch to results tab
        self.notebook.select(1)
        
        # Update summary
        summary = f"""
总数: {self.params['n_total']}
显著: {self.params['n_significant']}
  上调: {self.params['n_up']}
  下调: {self.params['n_down']}
  不显著: {self.params['n_ns']}

参数:
  α = {self.params['alpha']}
  log₂FC 阈值 = {self.params['lfc_threshold']}
        """
        self.summary_text.config(text=summary.strip())
        
        # Update results table
        self.update_results_tree()
        
        self.status_var.set("分析完成！")
        messagebox.showinfo("成功", "分析完成！\n请查看结果标签页")
        
    def update_results_tree(self):
        """Update the results treeview."""
        # Get the first column from source data (protein name)
        first_col_name = self.df.columns[0] if len(self.df.columns) > 0 else None
        
        # Prepare merged dataframe with protein names
        merged_df = self.results_df.copy()
        if first_col_name and first_col_name not in merged_df.columns:
            merged_df.insert(0, first_col_name, self.df[first_col_name])
        
        # Setup columns for display
        display_cols = ['对照组均值', '实验组均值', 'fc', 'log2fc', 'p_value', 'q_value', 'significant', 'direction']
        available_cols = [col for col in display_cols if col in merged_df.columns]
        
        # Add first column (protein name) if available
        if first_col_name and first_col_name in merged_df.columns:
            available_cols = [first_col_name] + available_cols
        # Add description column if different from first column
        elif self.params['description_column'] != 'None' and self.params['description_column'] in merged_df.columns:
            available_cols = [self.params['description_column']] + available_cols
        
        # Update All Results view
        self._populate_tree(self.results_tree, merged_df, available_cols, max_rows=1000)
        
        # Update Up-regulated view
        up_df = merged_df[merged_df['direction'] == 'Up'].copy()
        up_df = up_df.sort_values(by=['q_value', 'log2fc'], ascending=[True, False])
        self._populate_tree(self.up_tree, up_df, available_cols, max_rows=None)
        
        # Update Down-regulated view
        down_df = merged_df[merged_df['direction'] == 'Down'].copy()
        down_df = down_df.sort_values(by=['q_value', 'log2fc'], ascending=[True, True])
        self._populate_tree(self.down_tree, down_df, available_cols, max_rows=None)
        
        # Update status
        if len(self.results_df) > 1000:
            self.status_var.set(f"全部结果显示前 1000 行 / 共 {len(self.results_df)} 行 | 上调: {len(up_df)} | 下调: {len(down_df)}")
        else:
            self.status_var.set(f"全部结果: {len(self.results_df)} 行 | 上调: {len(up_df)} | 下调: {len(down_df)}")
    
    def _populate_tree(self, tree, df, columns, max_rows=None):
        """Helper function to populate a treeview with data."""
        # Clear existing
        tree.delete(*tree.get_children())
        
        # Setup columns
        tree['columns'] = columns
        tree['show'] = 'headings'
        
        # Configure columns
        for col in columns:
            tree.heading(col, text=col)
            if col in ['p_value', 'q_value']:
                tree.column(col, width=100)
            elif col in ['对照组均值', '实验组均值', 'fc', 'log2fc']:
                tree.column(col, width=100)
            else:
                tree.column(col, width=150)
        
        # Add data
        display_df = df.head(max_rows) if max_rows else df
        for idx, row in display_df.iterrows():
            values = []
            for col in columns:
                val = row[col]
                if pd.isna(val):
                    values.append('NaN')
                elif col in ['p_value', 'q_value']:
                    values.append(f'{val:.4e}')
                elif col in ['对照组均值', '实验组均值', 'fc', 'log2fc']:
                    values.append(f'{val:.4f}')
                else:
                    values.append(str(val))
            tree.insert('', END, values=values)
            
    def save_excel(self):
        """Save results to Excel file."""
        if self.results_df is None:
            messagebox.showwarning("警告", "没有可保存的结果")
            return
        
        filename = filedialog.asksaveasfilename(
            title="保存 Excel 结果",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")]
        )
        
        if filename:
            try:
                output_path = Path(filename)
                save_results_to_excel(self.df, self.results_df, self.params, output_path)
                messagebox.showinfo("成功", f"结果已保存到:\n{output_path}")
                self.status_var.set(f"结果已保存: {output_path.name}")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败:\n{str(e)}")
                
    def _get_label_config(self):
        """Get label configuration for volcano plot."""
        # Get manual labels from text widget
        manual_labels_text = self.manual_labels_text.get("1.0", END).strip()
        manual_labels = [line.strip() for line in manual_labels_text.split('\n') if line.strip()]
        
        # Get description column
        desc_col = self.params.get('description_column')
        if desc_col == 'None':
            desc_col = None
        
        # Build label groups configuration
        label_groups = []
        
        # Group 1
        if self.label_group1_count_var.get() > 0:
            label_groups.append({
                'criterion': self.label_group1_criterion_var.get(),
                'order': self.label_group1_order_var.get(),
                'count': self.label_group1_count_var.get()
            })
        
        # Group 2
        if self.label_group2_count_var.get() > 0:
            label_groups.append({
                'criterion': self.label_group2_criterion_var.get(),
                'order': self.label_group2_order_var.get(),
                'count': self.label_group2_count_var.get()
            })
        
        return {
            'label_groups': label_groups,
            'manual_labels': manual_labels if manual_labels else None,
            'label_font_size': self.label_font_size_var.get(),
            'label_style': self.label_style_var.get(),
            'desc_col': desc_col
        }
    
    def save_volcano(self):
        """Save volcano plot to file."""
        if self.results_df is None:
            messagebox.showwarning("警告", "没有可保存的图表")
            return
        
        filename = filedialog.asksaveasfilename(
            title="保存火山图",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("PDF files", "*.pdf")]
        )
        
        if filename:
            try:
                output_path = Path(filename)
                label_config = self._get_label_config()
                
                create_volcano_plot(
                    self.results_df,
                    self.params['alpha'],
                    self.params['lfc_threshold'],
                    output_path,
                    title="Volcano Plot",
                    label_groups=label_config['label_groups'],
                    manual_labels=label_config['manual_labels'],
                    label_font_size=label_config['label_font_size'],
                    label_style=label_config['label_style'],
                    desc_col=label_config['desc_col']
                )
                messagebox.showinfo("成功", f"火山图已保存到:\n{output_path}")
                self.status_var.set(f"火山图已保存: {output_path.name}")
            except Exception as e:
                messagebox.showerror("错误", f"保存失败:\n{str(e)}")
                
    def show_volcano(self):
        """Show volcano plot in new window."""
        if self.results_df is None:
            messagebox.showwarning("警告", "没有可显示的图表")
            return
        
        try:
            # Create new window
            plot_window = Tk()
            plot_window.title("火山图 - Volcano Plot")
            plot_window.geometry("900x700")
            
            label_config = self._get_label_config()
            
            # Create figure
            fig = create_volcano_plot(
                self.results_df,
                self.params['alpha'],
                self.params['lfc_threshold'],
                title="Volcano Plot: Differential Expression Analysis",
                label_groups=label_config['label_groups'],
                manual_labels=label_config['manual_labels'],
                label_font_size=label_config['label_font_size'],
                label_style=label_config['label_style'],
                desc_col=label_config['desc_col']
            )
            
            # Embed in tkinter window
            canvas = FigureCanvasTkAgg(fig, master=plot_window)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=BOTH, expand=True)
            
            # Add close button
            Button(
                plot_window,
                text="关闭",
                command=plot_window.destroy,
                padx=20,
                pady=5
            ).pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("错误", f"显示图表失败:\n{str(e)}")
    
    def show_heatmap(self):
        """Show clustering heatmap in new window."""
        if self.results_df is None or self.df is None:
            messagebox.showwarning("警告", "没有可显示的数据")
            return
        
        # Get column selections
        control_cols = [self.control_listbox.get(i) for i in range(self.control_listbox.size())]
        exp_cols = [self.exp_listbox.get(i) for i in range(self.exp_listbox.size())]
        
        if not control_cols or not exp_cols:
            messagebox.showwarning("警告", "需要对照组和实验组列信息")
            return
        
        try:
            # Create new window for heatmap options
            options_window = Tk()
            options_window.title("热图设置")
            options_window.geometry("400x250")
            
            # Options frame
            options_frame = Frame(options_window, padx=20, pady=20)
            options_frame.pack(fill=BOTH, expand=True)
            
            Label(options_frame, text="热图显示设置", font=("Arial", 12, "bold")).pack(pady=10)
            
            # Top N proteins
            topn_frame = Frame(options_frame)
            topn_frame.pack(fill=X, pady=5)
            Label(topn_frame, text="显示蛋白质数量:").pack(side=LEFT)
            topn_var = IntVar(value=50)
            topn_spinbox = ttk.Spinbox(topn_frame, from_=10, to=200, textvariable=topn_var, width=10)
            topn_spinbox.pack(side=LEFT, padx=5)
            
            # Filter significant
            filter_var = BooleanVar(value=True)
            ttk.Checkbutton(
                options_frame,
                text="仅显示差异显著的蛋白质",
                variable=filter_var
            ).pack(pady=5)
            
            # Generate button
            def generate_heatmap():
                try:
                    options_window.destroy()
                    self.status_var.set("正在生成热图...")
                    
                    # Create heatmap
                    fig = create_heatmap(
                        self.df,
                        control_cols,
                        exp_cols,
                        self.results_df,
                        top_n=topn_var.get(),
                        filter_significant=filter_var.get(),
                        title="Hierarchical Clustering Heatmap: Protein Expression"
                    )
                    
                    # Create new window to display heatmap
                    plot_window = Tk()
                    plot_window.title("聚类热图 - Clustering Heatmap")
                    plot_window.geometry("1000x800")
                    
                    # Embed in tkinter window
                    canvas = FigureCanvasTkAgg(fig, master=plot_window)
                    canvas.draw()
                    canvas.get_tk_widget().pack(fill=BOTH, expand=True)
                    
                    # Add close button
                    Button(
                        plot_window,
                        text="关闭",
                        command=plot_window.destroy,
                        padx=20,
                        pady=5
                    ).pack(pady=10)
                    
                    self.status_var.set("热图生成完成")
                    
                except Exception as e:
                    messagebox.showerror("错误", f"生成热图失败:\n{str(e)}")
                    self.status_var.set("热图生成失败")
            
            Button(
                options_frame,
                text="生成热图",
                command=generate_heatmap,
                bg="#9C27B0",
                fg="white",
                font=("Arial", 10, "bold"),
                padx=30,
                pady=8
            ).pack(pady=20)
            
        except Exception as e:
            messagebox.showerror("错误", f"显示热图失败:\n{str(e)}")
    
    def save_heatmap(self):
        """Save clustering heatmap to file."""
        if self.results_df is None or self.df is None:
            messagebox.showwarning("警告", "没有可保存的数据")
            return
        
        # Get column selections
        control_cols = [self.control_listbox.get(i) for i in range(self.control_listbox.size())]
        exp_cols = [self.exp_listbox.get(i) for i in range(self.exp_listbox.size())]
        
        if not control_cols or not exp_cols:
            messagebox.showwarning("警告", "需要对照组和实验组列信息")
            return
        
        # Ask for save location
        filename = filedialog.asksaveasfilename(
            title="保存热图",
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("PDF files", "*.pdf"), ("SVG files", "*.svg")]
        )
        
        if filename:
            try:
                # Create options dialog
                options_window = Tk()
                options_window.title("热图设置")
                options_window.geometry("400x250")
                
                # Options frame
                options_frame = Frame(options_window, padx=20, pady=20)
                options_frame.pack(fill=BOTH, expand=True)
                
                Label(options_frame, text="热图保存设置", font=("Arial", 12, "bold")).pack(pady=10)
                
                # Top N proteins
                topn_frame = Frame(options_frame)
                topn_frame.pack(fill=X, pady=5)
                Label(topn_frame, text="显示蛋白质数量:").pack(side=LEFT)
                topn_var = IntVar(value=50)
                topn_spinbox = ttk.Spinbox(topn_frame, from_=10, to=200, textvariable=topn_var, width=10)
                topn_spinbox.pack(side=LEFT, padx=5)
                
                # Filter significant
                filter_var = BooleanVar(value=True)
                ttk.Checkbutton(
                    options_frame,
                    text="仅显示差异显著的蛋白质",
                    variable=filter_var
                ).pack(pady=5)
                
                # Save button
                def save_heatmap_file():
                    try:
                        options_window.destroy()
                        self.status_var.set("正在保存热图...")
                        
                        output_path = Path(filename)
                        create_heatmap(
                            self.df,
                            control_cols,
                            exp_cols,
                            self.results_df,
                            top_n=topn_var.get(),
                            filter_significant=filter_var.get(),
                            output_path=output_path,
                            title="Hierarchical Clustering Heatmap: Protein Expression"
                        )
                        
                        messagebox.showinfo("成功", f"热图已保存到:\n{output_path}")
                        self.status_var.set(f"热图已保存: {output_path.name}")
                        
                    except Exception as e:
                        messagebox.showerror("错误", f"保存热图失败:\n{str(e)}")
                        self.status_var.set("保存热图失败")
                
                Button(
                    options_frame,
                    text="保存",
                    command=save_heatmap_file,
                    bg="#673AB7",
                    fg="white",
                    font=("Arial", 10, "bold"),
                    padx=30,
                    pady=8
                ).pack(pady=20)
                
            except Exception as e:
                messagebox.showerror("错误", f"保存热图失败:\n{str(e)}")
    
    def on_closing(self):
        """Handle window close event to ensure clean exit."""
        try:
            # Close any matplotlib figures
            plt.close('all')
            
            # Destroy the root window
            self.root.destroy()
            
            # Force exit the program
            sys.exit(0)
        except Exception:
            # If anything fails, force exit anyway
            sys.exit(0)


def main():
    """Main entry point for the GUI application."""
    root = Tk()
    app = PQStatsGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()

