#!/usr/bin/env python3
"""
Command-line interface for pqstats
Statistical analysis of experimental vs control data
"""

import argparse
import sys
from pathlib import Path

from .stats_core import analyze_data


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='pqstats: FC / p / q 统计小工具 - Calculate statistics for experimental data',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Auto-detect columns (对照组N / 实验组N)
  python -m src.analyze_table 工作簿4.xlsx --sheet Sheet1 --volcano volcano.png
  
  # Specify columns explicitly
  python -m src.analyze_table data.xlsx \\
    --control ctrl_A ctrl_B ctrl_C \\
    --exp treat_A treat_B treat_C \\
    --desc Description \\
    --alpha 0.05 --lfc 1.0 \\
    --volcano volcano.png
        """
    )
    
    # Required arguments
    parser.add_argument(
        'input',
        type=str,
        help='Input file path (.xlsx, .xls, .csv, .tsv)'
    )
    
    # Optional arguments
    parser.add_argument(
        '--sheet',
        type=str,
        default=None,
        help='Excel sheet name (default: first sheet)'
    )
    
    parser.add_argument(
        '--control',
        nargs='+',
        default=None,
        help='Control group column names (space-separated). Auto-detect if not provided.'
    )
    
    parser.add_argument(
        '--exp',
        nargs='+',
        default=None,
        help='Experimental group column names (space-separated). Auto-detect if not provided.'
    )
    
    parser.add_argument(
        '--desc',
        type=str,
        default=None,
        help='Description column name (default: auto-detect or None)'
    )
    
    parser.add_argument(
        '--alpha',
        type=float,
        default=0.05,
        help='Significance threshold for q-value (default: 0.05)'
    )
    
    parser.add_argument(
        '--lfc',
        type=float,
        default=1.0,
        help='Log2 fold change threshold (default: 1.0)'
    )
    
    parser.add_argument(
        '--volcano',
        type=str,
        default=None,
        help='Output path for volcano plot (optional)'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default=None,
        help='Output Excel file path (default: input_stats.xlsx)'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Convert paths
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)
    
    output_path = Path(args.output) if args.output else None
    volcano_path = Path(args.volcano) if args.volcano else None
    
    # Validate alpha
    if not 0 < args.alpha < 1:
        print(f"Error: alpha must be between 0 and 1, got {args.alpha}", file=sys.stderr)
        sys.exit(1)
    
    # Validate lfc
    if args.lfc < 0:
        print(f"Error: lfc threshold must be non-negative, got {args.lfc}", file=sys.stderr)
        sys.exit(1)
    
    # Run analysis
    try:
        print(f"Loading data from: {input_path}")
        if args.sheet:
            print(f"  Sheet: {args.sheet}")
        
        source_df, results_df, params = analyze_data(
            input_path=input_path,
            output_path=output_path,
            sheet_name=args.sheet,
            control_cols=args.control,
            exp_cols=args.exp,
            desc_col=args.desc,
            alpha=args.alpha,
            lfc_threshold=args.lfc,
            volcano_path=volcano_path
        )
        
        print("\n" + "=" * 60)
        print("Analysis completed successfully!")
        print("=" * 60)
        print(f"\nControl columns: {params['control_columns']}")
        print(f"Experimental columns: {params['experimental_columns']}")
        print(f"Description column: {params['description_column']}")
        print(f"\nParameters:")
        print(f"  Alpha (q-value threshold): {params['alpha']}")
        print(f"  Log2FC threshold: {params['lfc_threshold']}")
        print(f"\nResults:")
        print(f"  Total features: {params['n_total']}")
        print(f"  Significant: {params['n_significant']}")
        print(f"    Up-regulated: {params['n_up']}")
        print(f"    Down-regulated: {params['n_down']}")
        print(f"    Not significant: {params['n_ns']}")
        
        # Output file info
        if output_path is None:
            output_path = input_path.parent / f"{input_path.stem}_stats.xlsx"
        print(f"\nOutput saved to: {output_path}")
        
        if volcano_path:
            print(f"Volcano plot saved to: {volcano_path}")
        
        print("\n" + "=" * 60)
        
    except Exception as e:
        print(f"\nError during analysis: {str(e)}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

