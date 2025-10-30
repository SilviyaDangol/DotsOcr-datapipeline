# Quick Start Guide

## One-Time Setup

```bash
# Install dependencies
pip install -r requirements.txt
```

## Daily Workflow

### 1️ Annotate in Label Studio
- Start Label Studio: `label-studio`
- Annotate your images
- Export as JSON

### 2️ Process Data (Automated!)

**Copy** the exported JSON to `json from labelstudio/` folder, then:

```bash
# Process latest JSON file
python pipeline.py

# OR: Process ALL JSON files and combine them
python pipeline.py --batch --combine
```

## Output

### Single JSON:
```
training_data/
├── training_20251009_130600_with_text.jsonl      
└── training_20251009_130600_layout_only.jsonl   
```

### Multiple JSONs (with --batch --combine):
```
training_data/
├── training_20251009_130600_with_text.jsonl      
├── training_20251009_134500_with_text.jsonl
├── combined_20251009_140000_with_text.jsonl      ← All combined! Use this!
└── (same for layout_only versions)
```

## Optional: Auto-Processing

Want to skip manual execution? Use the file watcher:

```bash
# Terminal 1: Start watcher
python watch_and_process.py

# Terminal 2: Just copy JSON files!
cp ~/Downloads/export.json "json from labelstudio/"
# ↑ Automatically processed!
```

## Troubleshooting

**"No JSON files found"**
→ Make sure JSON is in `json from labelstudio/`

**"No corresponding JPEG found"**  
→ Check images are in `images/` folder

**"ImportError: watchdog"**  
→ For file watcher: `pip install watchdog`

## Combining JSONL Files

JSONL files are **always combinable**! Each line is independent.

### Automatic :
```bash
python pipeline.py --batch --combine
```

### Manual methods:
```bash
# Method 1: Using utility script
python combine_jsonl.py training_data/*_with_text.jsonl -o combined.jsonl

# Method 2: Simple shell command
cat training_data/*_with_text.jsonl > combined_training.jsonl
```

---

**More details:** See [README.md](README.md)
