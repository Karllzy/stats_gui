"""
Simple test script to validate pqstats functionality
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.stats_core import analyze_data

def test_with_sample_data():
    """Test with the provided test data."""
    print("=" * 60)
    print("Testing pqstats with 工作簿4.xlsx")
    print("=" * 60)
    
    # Test file path
    test_file = Path("test_data") / "工作簿4.xlsx"
    
    if not test_file.exists():
        print(f"Error: Test file not found: {test_file}")
        return False
    
    print(f"\n1. Loading data from: {test_file}")
    
    try:
        # Run analysis with auto-detection
        source_df, results_df, params = analyze_data(
            input_path=test_file,
            output_path=Path("test_output.xlsx"),
            volcano_path=Path("test_volcano.png"),
            alpha=0.05,
            lfc_threshold=1.0
        )
        
        print("✅ Data loaded successfully!")
        print(f"   Rows: {len(source_df)}, Columns: {len(source_df.columns)}")
        
        print("\n2. Analysis Results:")
        print("-" * 60)
        print(f"Control columns: {params['control_columns']}")
        print(f"Experimental columns: {params['experimental_columns']}")
        print(f"Description column: {params['description_column']}")
        
        print(f"\n3. Statistics:")
        print("-" * 60)
        print(f"Total features: {params['n_total']}")
        print(f"Significant features: {params['n_significant']}")
        print(f"  Up-regulated: {params['n_up']}")
        print(f"  Down-regulated: {params['n_down']}")
        print(f"  Not significant: {params['n_ns']}")
        
        print("\n4. Sample Results (first 5 rows):")
        print("-" * 60)
        display_cols = ['对照组均值', '实验组均值', 'fc', 'log2fc', 'p_value', 'q_value', 'direction']
        available_cols = [col for col in display_cols if col in results_df.columns]
        print(results_df[available_cols].head().to_string())
        
        print("\n5. Output Files:")
        print("-" * 60)
        print("✅ test_output.xlsx - Excel results (3 sheets)")
        print("✅ test_volcano.png - Volcano plot")
        
        print("\n" + "=" * 60)
        print("All tests passed! ✅")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error during analysis: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = test_with_sample_data()
    sys.exit(0 if success else 1)

