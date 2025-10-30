# Training Data for Google Colab

## Directory Structure
```
colab_package/
├── images/           # All training and validation images
├── train.jsonl       # Training data
├── val.jsonl         # Validation data
└── README.md         # This file
```

## Usage in Google Colab

### Option 1: Upload to Colab Session (Temporary)
```python
from google.colab import files
import zipfile

# Upload the zip file
uploaded = files.upload()

# Extract
!unzip colab_package.zip
```

### Option 2: Upload to Google Drive (Persistent)
1. Upload `colab_package` folder to your Google Drive
2. In Colab:
```python
from google.colab import drive
drive.mount('/content/drive')

# Your data will be at:
# /content/drive/MyDrive/colab_package/
```

## Load and Verify Data

```python
import json

# Adjust base path based on where you uploaded
base_path = "/content/colab_package"  # or "/content/drive/MyDrive/colab_package"

# Load training data
with open(f"{base_path}/train.jsonl", 'r') as f:
    train_data = [json.loads(line) for line in f]

# Load validation data
with open(f"{base_path}/val.jsonl", 'r') as f:
    val_data = [json.loads(line) for line in f]

print(f"Training samples: {len(train_data)}")
print(f"Validation samples: {len(val_data)}")

# Verify image paths are correct
sample = train_data[0]
image_path = sample["messages"][0]["content"][0]["image"]
print(f"Image path format: {image_path}")

# The image path will be: images/filename.jpg
# Full path will be: {base_path}/images/filename.jpg
full_image_path = f"{base_path}/{image_path}"
print(f"Full image path: {full_image_path}")

# Check if image exists
import os
print(f"Image exists: {os.path.exists(full_image_path)}")
```

## For Finetuning

When running your finetuning script, you may need to prepend the base path:

```python
def load_training_data(jsonl_path, base_path):
    data = []
    with open(jsonl_path, 'r') as f:
        for line in f:
            sample = json.loads(line)
            # Update image path to full path
            for item in sample["messages"][0]["content"]:
                if item.get("type") == "image":
                    item["image"] = f"{base_path}/{item['image']}"
            data.append(sample)
    return data

base_path = "/content/colab_package"
train_data = load_training_data(f"{base_path}/train.jsonl", base_path)
val_data = load_training_data(f"{base_path}/val.jsonl", base_path)
```

## Notes
- All images are in the `images/` directory
- JSONL files use relative paths: `images/filename.jpg`
- Adjust base_path based on your upload location in Colab
