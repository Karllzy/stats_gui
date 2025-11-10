"""
Simple test to verify Tkinter GUI can be imported and initialized
"""

import sys
from pathlib import Path

def test_tkinter_available():
    """Test if tkinter is available."""
    try:
        import tkinter as tk
        print("✅ Tkinter is available")
        
        # Test creating a window (but don't show it)
        root = tk.Tk()
        root.withdraw()  # Hide the window
        print("✅ Tkinter window can be created")
        root.destroy()
        return True
    except ImportError as e:
        print(f"❌ Tkinter is not available: {e}")
        print("\n解决方法:")
        print("- Windows: 重新安装 Python，勾选 'tcl/tk and IDLE'")
        print("- Mac: brew install python-tk")
        print("- Linux: sudo apt-get install python3-tk")
        return False
    except Exception as e:
        print(f"❌ Error testing Tkinter: {e}")
        return False


def test_dependencies():
    """Test if all required dependencies are available."""
    required = ['pandas', 'numpy', 'scipy', 'matplotlib', 'seaborn', 'openpyxl']
    all_ok = True
    
    print("\n检查依赖库:")
    for lib in required:
        try:
            __import__(lib)
            print(f"  ✅ {lib}")
        except ImportError:
            print(f"  ❌ {lib} - 未安装")
            all_ok = False
    
    if not all_ok:
        print("\n请运行: pip install -r requirements.txt")
    
    return all_ok


def test_import_app():
    """Test if app_tk.py can be imported."""
    try:
        # Add src to path
        src_path = Path(__file__).parent / "src"
        if str(src_path) not in sys.path:
            sys.path.insert(0, str(src_path))
        
        # Try to import
        import app_tk
        print("✅ app_tk.py 可以成功导入")
        
        # Check if main class exists
        if hasattr(app_tk, 'PQStatsGUI'):
            print("✅ PQStatsGUI 类存在")
        else:
            print("⚠️ 警告: 找不到 PQStatsGUI 类")
            return False
        
        return True
        
    except ImportError as e:
        print(f"❌ 无法导入 app_tk.py: {e}")
        return False
    except Exception as e:
        print(f"❌ 导入时出错: {e}")
        return False


def test_stats_core():
    """Test if stats_core.py can be imported."""
    try:
        # Add src to path
        src_path = Path(__file__).parent / "src"
        if str(src_path) not in sys.path:
            sys.path.insert(0, str(src_path))
        
        import stats_core
        print("✅ stats_core.py 可以成功导入")
        
        # Check key functions
        required_functions = [
            'auto_detect_columns',
            'calculate_statistics',
            'save_results_to_excel',
            'create_volcano_plot',
            'load_data',
            'analyze_data'
        ]
        
        missing = []
        for func in required_functions:
            if not hasattr(stats_core, func):
                missing.append(func)
        
        if missing:
            print(f"⚠️ 警告: 缺少函数: {', '.join(missing)}")
            return False
        else:
            print(f"✅ 所有核心函数都存在 ({len(required_functions)} 个)")
        
        return True
        
    except ImportError as e:
        print(f"❌ 无法导入 stats_core.py: {e}")
        return False
    except Exception as e:
        print(f"❌ 导入时出错: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("pqstats Tkinter GUI 测试")
    print("=" * 60)
    print()
    
    tests = [
        ("Tkinter 可用性", test_tkinter_available),
        ("依赖库检查", test_dependencies),
        ("stats_core 导入", test_stats_core),
        ("app_tk 导入", test_import_app),
    ]
    
    results = []
    for name, test_func in tests:
        print(f"\n测试: {name}")
        print("-" * 40)
        result = test_func()
        results.append((name, result))
    
    # Summary
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {status} - {name}")
    
    print()
    print(f"总计: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！可以运行 GUI 了!")
        print("\n运行方式:")
        print("  python src/app_tk.py")
        print("  或双击 run_gui.bat (Windows)")
        return True
    else:
        print("\n⚠️ 部分测试失败，请解决上述问题后再运行 GUI")
        return False


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

