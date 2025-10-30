#!/usr/bin/env python3
"""
File Watcher for Automatic Pipeline Processing

Watches the 'json from labelstudio' folder and automatically triggers
the pipeline when a new JSON file is added.

Usage:
    python watch_and_process.py
    
    # With custom config
    python watch_and_process.py --config config.yaml
    
Requirements:
    pip install watchdog
"""

import os
import sys
import time
import argparse
from pathlib import Path
from datetime import datetime

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
except ImportError:
    print("❌ Error: 'watchdog' package not installed")
    print("Install it with: pip install watchdog")
    sys.exit(1)

from pipeline import DataPipeline


class JSONFileHandler(FileSystemEventHandler):
    """Handles file system events for JSON files"""
    
    def __init__(self, config_path: str = None):
        self.config_path = config_path
        self.processing = False
        self.processed_files = set()
    
    def on_created(self, event):
        """Called when a file is created"""
        if event.is_directory:
            return
        
        file_path = event.src_path
        
        # Only process JSON files
        if not file_path.endswith('.json'):
            return
        
        # Avoid processing the same file multiple times
        if file_path in self.processed_files:
            return
        
        print(f"\n🔔 New JSON file detected: {os.path.basename(file_path)}")
        
        # Wait a bit to ensure file is fully written
        time.sleep(2)
        
        # Process the file
        self._process_file(file_path)
    
    def _process_file(self, json_file: str):
        """Process a JSON file through the pipeline"""
        if self.processing:
            print("⏳ Pipeline already running, skipping...")
            return
        
        try:
            self.processing = True
            self.processed_files.add(json_file)
            
            print(f"\n{'='*70}")
            print(f"🚀 AUTO-PROCESSING: {os.path.basename(json_file)}")
            print(f"{'='*70}\n")
            
            # Run pipeline
            pipeline = DataPipeline(config_path=self.config_path)
            success = pipeline.run(json_file=json_file)
            
            if success:
                print(f"\n✅ Successfully processed: {os.path.basename(json_file)}")
            else:
                print(f"\n❌ Failed to process: {os.path.basename(json_file)}")
            
        except Exception as e:
            print(f"\n❌ Error processing {json_file}: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            self.processing = False


def main():
    parser = argparse.ArgumentParser(
        description='Watch for new JSON files and automatically process them',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    
    parser.add_argument(
        '--watch_dir',
        type=str,
        default='json from labelstudio',
        help='Directory to watch for JSON files'
    )
    
    args = parser.parse_args()
    
    watch_dir = args.watch_dir
    
    # Create watch directory if it doesn't exist
    os.makedirs(watch_dir, exist_ok=True)
    
    print("👁️  " + "="*66)
    print("   File Watcher - Automatic Pipeline Processing")
    print("👁️  " + "="*66)
    print(f"\n📁 Watching directory: {os.path.abspath(watch_dir)}")
    print(f"⚙️  Config file: {args.config}")
    print("\n✅ Watcher is active. Waiting for JSON files...")
    print("   (Press Ctrl+C to stop)\n")
    
    # Set up file watcher
    event_handler = JSONFileHandler(config_path=args.config if os.path.exists(args.config) else None)
    observer = Observer()
    observer.schedule(event_handler, watch_dir, recursive=False)
    observer.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Stopping file watcher...")
        observer.stop()
    
    observer.join()
    print("👋 File watcher stopped.\n")


if __name__ == "__main__":
    main()
