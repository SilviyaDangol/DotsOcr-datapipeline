#!/usr/bin/env python3
"""
Utility to combine multiple JSONL training files

JSONL (JSON Lines) files can be safely combined by concatenating them
since each line is an independent JSON object.

Usage:
    # Combine all training files with text
    python combine_jsonl.py training_data/*_with_text.jsonl -o combined_training.jsonl
    
    # Combine specific files
    python combine_jsonl.py file1.jsonl file2.jsonl file3.jsonl -o output.jsonl
    
    # Preview what would be combined (dry run)
    python combine_jsonl.py training_data/*.jsonl --dry-run
"""

import argparse
import os
import json
from pathlib import Path


def count_samples(jsonl_file: str) -> int:
    """Count number of training samples in a JSONL file"""
    try:
        with open(jsonl_file, 'r', encoding='utf-8') as f:
            return sum(1 for _ in f)
    except Exception as e:
        print(f"⚠️  Error reading {jsonl_file}: {e}")
        return 0


def combine_jsonl_files(input_files: list, output_file: str, dry_run: bool = False):
    """Combine multiple JSONL files into one"""
    
    # Filter existing files
    existing_files = [f for f in input_files if os.path.exists(f)]
    
    if not existing_files:
        print("❌ No valid input files found")
        return False
    
    print(f"\n📋 Files to combine ({len(existing_files)}):")
    print("="*70)
    
    total_samples = 0
    for f in existing_files:
        sample_count = count_samples(f)
        total_samples += sample_count
        print(f"  📄 {os.path.basename(f):50s} ({sample_count:4d} samples)")
    
    print("="*70)
    print(f"📊 Total samples: {total_samples}")
    
    if dry_run:
        print("\n🔍 DRY RUN: No files will be written")
        print(f"Would create: {output_file}")
        return True
    
    # Create output directory if needed
    output_dir = os.path.dirname(output_file)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
    
    # Combine files
    print(f"\n🔗 Combining files → {output_file}")
    
    try:
        with open(output_file, 'w', encoding='utf-8') as outf:
            for input_file in existing_files:
                with open(input_file, 'r', encoding='utf-8') as inf:
                    for line in inf:
                        # Validate it's valid JSON (optional but recommended)
                        try:
                            json.loads(line)
                            outf.write(line)
                        except json.JSONDecodeError:
                            print(f"⚠️  Skipping invalid JSON line in {input_file}")
        
        # Verify output
        output_samples = count_samples(output_file)
        print(f"\n✅ Successfully combined {len(existing_files)} files")
        print(f"📦 Output: {output_file}")
        print(f"📊 Total samples: {output_samples}")
        
        if output_samples != total_samples:
            print(f"⚠️  Warning: Output has {output_samples} samples, expected {total_samples}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error combining files: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Combine multiple JSONL training files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Combine all files with text
  python combine_jsonl.py training_data/*_with_text.jsonl -o combined.jsonl
  
  # Combine specific files
  python combine_jsonl.py file1.jsonl file2.jsonl -o output.jsonl
  
  # Preview (dry run)
  python combine_jsonl.py training_data/*.jsonl --dry-run
  
  # Use shell expansion
  cat training_data/*_with_text.jsonl > combined.jsonl  # Simple alternative
        """
    )
    
    parser.add_argument(
        'input_files',
        nargs='+',
        help='JSONL files to combine (supports wildcards)'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default='combined_training.jsonl',
        help='Output file path (default: combined_training.jsonl)'
    )
    
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be done without actually combining files'
    )
    
    args = parser.parse_args()
    
    print("\n🔗 JSONL Combiner")
    print("="*70)
    
    success = combine_jsonl_files(
        args.input_files,
        args.output,
        dry_run=args.dry_run
    )
    
    print("\n" + "="*70 + "\n")
    
    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
