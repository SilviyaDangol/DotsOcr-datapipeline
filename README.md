# DoTOCR Training Data Pipeline

Automated pipeline for preparing DoTOCR training data from Label Studio annotations.

##  Workflow Overview

```
Images → Label Studio → JSON Export
                          ↓
                    [Copy to json from labelstudio/]
                          ↓
                    pipeline.py 
                          ↓
                    ├─→ PageXML + Image pairs
                    └─→ Training JSONL files
```


### Option 1: Manual Execution (Recommended)

After downloading JSON from Label Studio, copy it to `json from labelstudio/` folder, then:

```bash
# Process the latest JSON file automatically
python pipeline.py

# Or specify a specific file
python pipeline.py --json_file "json from labelstudio/project-2-at-2025-10-08-06-25-f5be30a2.json"

# Process ALL JSON files and combine them (for multiple annotation batches)
python pipeline.py --batch --combine
```

### Option 2: Automatic File Watching

Start the watcher once, then it auto-processes any JSON file you copy to the folder:

```bash
# Requires: pip install watchdog
python watch_and_process.py
```

Leave it running in a terminal. When you copy a JSON file to `json from labelstudio/`, it will automatically process it

## Project Structure

```
datapipeline/
├── images/                          # Your source images
├── json from labelstudio/           # Label Studio JSON exports (copy it here)
├── xml-img-pairs/                   # Generated PageXML + image pairs
├── training_data/                   # Final training JSONL files
├── helper/                          # utility functions 
    ├──combine_jsonl.py              # Utility to combine JSONL files
    ├──prepare_for_collab.py         # Utility to export training data to collab properly
├── pipeline.py                      # Main unified pipeline
├── config.yaml                      # Configuration file
├── watch_and_process.py            # Optional file watcher
├── combine_jsonl.py                # Utility to combine JSONL files
│
├── jsontopagexml3.py               # (Used internally by pipeline)
├── create_training_data.py         # (Used internally by pipeline)
└── README.md                        
```

## Configuration

Edit `config.yaml` to customize paths:

```yaml
paths:
  json_input_dir: 'json from labelstudio'
  images_dir: 'images'
  pagexml_output_dir: 'xml-img-pairs'
  training_data_dir: 'training_data'

training:
  create_both_versions: true  # Creates both layout+text and layout-only
  output_basename: 'training'
```

## Installation

```bash
# Required dependencies
pip install Pillow

# Optional (for file watcher)
pip install watchdog

# Optional (for config file support)
pip install pyyaml
```

## Advanced Usage

### Process Multiple JSON Files (Batch Mode)

If you have multiple JSON exports from different annotation sessions:

```bash
# Process all JSON files and combine them into one training dataset
python pipeline.py --batch --combine

# Just process all (don't combine)
python pipeline.py --batch
```

### Manually Combine JSONL Files

```bash
# Using the utility script (validates JSON)
python combine_jsonl.py training_data/*_with_text.jsonl -o combined.jsonl

# Or simple concatenation
cat training_data/*_with_text.jsonl > combined_training.jsonl
```

### Skip PageXML Generation

If you already have XML-image pairs and only want to regenerate training data:

```bash
python pipeline.py --skip-pagexml
```

### Custom Configuration

```bash
python pipeline.py --config custom_config.yaml
```

### Process Old Scripts Individually 

You can still run the original scripts separately:

```bash
# Step 1: JSON to PageXML
python jsontopagexml3.py

# Step 2: PageXML to Training Data
python create_training_data.py --input_dir xml-img-pairs --output_file training_data/training.jsonl
```

## Output Files

The pipeline creates timestamped training files:

```
training_data/
├── training_20251009_130600_with_text.jsonl      # Layout detection + text
└── training_20251009_130600_layout_only.jsonl    # Layout detection only
```

##  What's Automated 
- One command: `python pipeline.py`
- Automatic file discovery
- Progress tracking
- Validation
- Timestamped outputs

##  Troubleshooting

### "No JSON files found"
- Make sure your JSON file is in `json from labelstudio/` folder
- Check the path in `config.yaml`

### "No corresponding JPEG found"
- Ensure images are in the `images/` directory
- Check that filenames match between Label Studio and your image files

### "ImportError: No module named 'watchdog'"
- The file watcher requires: `pip install watchdog`
- Or just use manual execution with `pipeline.py`

##  

1. **Use the file watcher** if you process batches frequently
3. **Timestamped outputs** prevent accidental overwrites
4. **Check validation messages** after PageXML generation






## Check the inline help:
```bash
python pipeline.py --help
python watch_and_process.py --help
```
