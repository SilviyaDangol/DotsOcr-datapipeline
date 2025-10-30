#!/usr/bin/env python3
"""
Unified Data Pipeline for DoTOCR Training Data Preparation

Automates the workflow:
1. Label Studio JSON → PageXML + Image pairs
2. PageXML + Image pairs → DoTOCR Training JSONL

Usage:
    # Process latest JSON file in json from labelstudio/
    python pipeline.py
    
    # Process specific JSON file
    python pipeline.py --json_file "path/to/file.json"
    
    # Process ALL JSON files and combine them
    python pipeline.py --batch --combine
    
    # Custom configuration
    python pipeline.py --config config.yaml
    
    # Skip PageXML generation (only create training data)
    python pipeline.py --skip-pagexml
"""

import os
import sys
import argparse
import json
import glob
from pathlib import Path
from datetime import datetime
import yaml

# Import existing modules
from jsontopagexml3 import convert_labelstudio_to_pagexml, validate_pagexml_structure
from create_training_data import DotsOCRTrainingDataCreator


class DataPipeline:
    """Orchestrates the entire data preparation pipeline"""
    
    def __init__(self, config_path: str = None):
        """Initialize pipeline with configuration"""
        self.config = self._load_config(config_path)
        self.stats = {
            'pagexml_created': 0,
            'pagexml_failed': 0,
            'training_samples': 0,
            'start_time': datetime.now()
        }
    
    def _load_config(self, config_path: str = None) -> dict:
        """Load configuration from file or use defaults"""
        default_config = {
            'paths': {
                'json_input_dir': 'json from labelstudio',
                'images_dir': 'images',
                'pagexml_output_dir': 'xml-img-pairs',
                'training_data_dir': 'training_data'
            },
            'training': {
                'create_both_versions': False,  # Set true if you want both layout+text and layout-only
                'output_basename': 'training'
            }
        }
        
        if config_path and os.path.exists(config_path):
            print(f"📄 Loading configuration from {config_path}")
            with open(config_path, 'r') as f:
                user_config = yaml.safe_load(f)
                # Merge with defaults
                default_config.update(user_config)
        
        return default_config
    
    def find_latest_json(self) -> str:
        """Find the most recent JSON file in json input directory"""
        json_dir = self.config['paths']['json_input_dir']
        json_files = glob.glob(os.path.join(json_dir, '*.json'))
        
        if not json_files:
            raise FileNotFoundError(f"No JSON files found in {json_dir}")
        
        # Get most recent file
        latest_file = max(json_files, key=os.path.getmtime)
        return latest_file
    
    def find_all_json(self) -> list:
        """Find all JSON files in json input directory"""
        json_dir = self.config['paths']['json_input_dir']
        json_files = glob.glob(os.path.join(json_dir, '*.json'))
        
        if not json_files:
            raise FileNotFoundError(f"No JSON files found in {json_dir}")
        
        # Sort by modification time
        json_files.sort(key=os.path.getmtime)
        return json_files
    
    def step1_json_to_pagexml(self, json_file: str) -> bool:
        """Step 1: Convert Label Studio JSON to PageXML pairs"""
        print("\n" + "="*70)
        print("STEP 1: Converting Label Studio JSON to PageXML pairs")
        print("="*70)
        
        try:
            images_dir = self.config['paths']['images_dir']
            output_dir = self.config['paths']['pagexml_output_dir']
            
            print(f"📥 Input JSON: {json_file}")
            print(f"📁 Images directory: {images_dir}")
            print(f"📤 Output directory: {output_dir}")
            
            # Convert to PageXML
            convert_labelstudio_to_pagexml(json_file, output_dir, images_dir)
            
            # Validate generated files
            print("\n🔍 Validating generated XML files...")
            xml_files = list(Path(output_dir).glob("*.xml"))
            
            for xml_file in xml_files:
                if validate_pagexml_structure(str(xml_file)):
                    self.stats['pagexml_created'] += 1
                else:
                    self.stats['pagexml_failed'] += 1
            
            print(f"\n✅ Step 1 Complete:")
            print(f"   ✓ Created: {self.stats['pagexml_created']} XML-image pairs")
            if self.stats['pagexml_failed'] > 0:
                print(f"   ✗ Failed: {self.stats['pagexml_failed']} files")
            
            return True
            
        except Exception as e:
            print(f"\n❌ Error in Step 1: {e}")
            return False
    
    def step2_pagexml_to_training_data(self) -> bool:
        """Step 2: Convert PageXML pairs to training JSONL"""
        print("STEP 2: Converting PageXML pairs to DoTOCR training data")

        try:
            input_dir = self.config['paths']['pagexml_output_dir']
            training_dir = self.config['paths']['training_data_dir']
            
            # Create training data directory
            os.makedirs(training_dir, exist_ok=True)
            
            # Generate timestamp for output file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_name = self.config['training']['output_basename']
            
            creator = DotsOCRTrainingDataCreator()
            
            if self.config['training']['create_both_versions']:
                print("\n📊 Creating both layout+text and layout-only datasets...")
                
                # Layout + Text
                output_file_text = os.path.join(training_dir, f"{base_name}_{timestamp}_with_text.jsonl")
                print("\n1️⃣ Creating layout + text dataset...")
                creator.process_directory(input_dir, output_file_text, include_text=True)
                
                # Layout Only
                output_file_layout = os.path.join(training_dir, f"{base_name}_{timestamp}_layout_only.jsonl")
                print("\n2️⃣ Creating layout-only dataset...")
                creator.process_directory(input_dir, output_file_layout, include_text=False)
                
            else:
                # Single version (with text)
                output_file = os.path.join(training_dir, f"{base_name}_{timestamp}.jsonl")
                print(f"\n📊 Creating training dataset: {output_file}")
                creator.process_directory(input_dir, output_file, include_text=True)
            
            print(f"\n✅ Step 2 Complete: Training data saved to {training_dir}/")
            return True
            
        except Exception as e:
            print(f"\n❌ Error in Step 2: {e}")
            return False
    
    def run(self, json_file: str = None, skip_pagexml: bool = False, batch: bool = False, combine: bool = False) -> bool:
        """Run the complete pipeline"""
        print("\n" + "🚀 " + "="*66 + " 🚀")
        print("   DoTOCR Data Pipeline - Automated Training Data Preparation")
        print("🚀 " + "="*66 + " 🚀\n")
        
        try:
            # Determine JSON files to process
            json_files = []
            
            if batch:
                print("📦 Batch mode: Processing ALL JSON files...")
                json_files = self.find_all_json()
                print(f"📋 Found {len(json_files)} JSON files to process")
            elif json_file is None:
                print("🔍 Finding latest JSON file...")
                json_files = [self.find_latest_json()]
            else:
                if not os.path.exists(json_file):
                    raise FileNotFoundError(f"JSON file not found: {json_file}")
                json_files = [json_file]
            
            # Process each JSON file
            for idx, jf in enumerate(json_files, 1):
                if batch:
                    print(f"\n{'='*70}")
                    print(f"Processing file {idx}/{len(json_files)}: {os.path.basename(jf)}")
                    print(f"{'='*70}")
                else:
                    print(f"📋 Processing: {os.path.basename(jf)}")
                
                # Step 1: JSON to PageXML (unless skipped)
                if not skip_pagexml:
                    if not self.step1_json_to_pagexml(jf):
                        print(f"⚠️  Failed to process {jf}, continuing...")
                        continue
                else:
                    if idx == 1:  # Only print once
                        print("\n⏭️  Skipping PageXML generation (--skip-pagexml enabled)")
            
            # Step 2: PageXML to Training Data (once for all files)
            if not self.step2_pagexml_to_training_data():
                return False
            
            # Step 3: Combine JSONL files if requested
            if combine and batch:
                self._combine_training_files()
            
            # Print summary
            self._print_summary(batch, combine)
            
            return True
            
        except Exception as e:
            print(f"\n❌ Pipeline failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _combine_training_files(self):
        """Combine multiple JSONL files into one"""
        print("\n" + "="*70)
        print("STEP 3: Combining training files")
        print("="*70)
        
        training_dir = self.config['paths']['training_data_dir']
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Combine with_text files
        text_files = sorted(glob.glob(os.path.join(training_dir, "*_with_text.jsonl")))
        if text_files and len(text_files) > 1:
            combined_text = os.path.join(training_dir, f"combined_{timestamp}_with_text.jsonl")
            self._merge_jsonl_files(text_files, combined_text)
            print(f"✅ Combined {len(text_files)} files → {os.path.basename(combined_text)}")
        
        # Combine layout_only files
        layout_files = sorted(glob.glob(os.path.join(training_dir, "*_layout_only.jsonl")))
        if layout_files and len(layout_files) > 1:
            combined_layout = os.path.join(training_dir, f"combined_{timestamp}_layout_only.jsonl")
            self._merge_jsonl_files(layout_files, combined_layout)
            print(f"✅ Combined {len(layout_files)} files → {os.path.basename(combined_layout)}")
    
    def _merge_jsonl_files(self, input_files: list, output_file: str):
        """Merge multiple JSONL files into one"""
        with open(output_file, 'w', encoding='utf-8') as outf:
            for input_file in input_files:
                with open(input_file, 'r', encoding='utf-8') as inf:
                    for line in inf:
                        outf.write(line)
    
    def _print_summary(self, batch: bool = False, combined: bool = False):
        """Print pipeline execution summary"""
        duration = datetime.now() - self.stats['start_time']
        
        print("\n" + "="*70)
        print("📊 PIPELINE SUMMARY")
        print("="*70)
        print(f"⏱️  Duration: {duration.total_seconds():.2f} seconds")
        print(f"✅ PageXML pairs created: {self.stats['pagexml_created']}")
        print(f"📦 Training data saved to: {self.config['paths']['training_data_dir']}/")
        if batch:
            print(f"📦 Batch mode: Processed multiple JSON files")
        if combined:
            print(f"🔗 Files combined into unified training datasets")
        print("\n🎉 Pipeline completed successfully!")
        print("="*70 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='Automated pipeline for DoTOCR training data preparation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process latest JSON file
  python pipeline.py
  
  # Process specific JSON file
  python pipeline.py --json_file "json from labelstudio/export.json"
  
  # Process ALL JSON files and combine them
  python pipeline.py --batch --combine
  
  # Use custom configuration
  python pipeline.py --config my_config.yaml
  
  # Skip PageXML generation (only create training data from existing XML pairs)
  python pipeline.py --skip-pagexml
        """
    )
    
    parser.add_argument(
        '--json_file',
        type=str,
        help='Path to Label Studio JSON export file (default: latest in json from labelstudio/)'
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    
    parser.add_argument(
        '--skip-pagexml',
        action='store_true',
        help='Skip PageXML generation and only create training data from existing pairs'
    )
    
    parser.add_argument(
        '--batch',
        action='store_true',
        help='Process ALL JSON files in the input directory'
    )
    
    parser.add_argument(
        '--combine',
        action='store_true',
        help='Combine all generated JSONL files into one (use with --batch)'
    )
    
    args = parser.parse_args()
    
    # Initialize and run pipeline
    pipeline = DataPipeline(config_path=args.config if os.path.exists(args.config) else None)
    
    success = pipeline.run(
        json_file=args.json_file,
        skip_pagexml=args.skip_pagexml,
        batch=args.batch,
        combine=args.combine
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
