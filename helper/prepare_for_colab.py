"""
Prepare training data for Google Colab by organizing images and updating paths

This script:
1. Copies all training/validation images to a unified structure
2. Updates JSONL files with new paths (configurable for Colab)
3. Creates a package ready to upload to Colab

Usage:
    # Single file mode (default) - looks for training_data.jsonl
    python prepare_for_colab.py
    
    # Single file mode - specify your file
    python prepare_for_colab.py --jsonl my_data.jsonl
    
    # Two-file mode - specify both train and validation
    python prepare_for_colab.py --train_jsonl train.jsonl --val_jsonl val.jsonl

Then in Colab, upload colab_package/ and use:
    base_path = "/content/colab_package"
"""

import os
import json
import shutil
import argparse
from pathlib import Path
from typing import List, Dict


class ColabDataPreparer:
    """Prepares training data for Google Colab"""

    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.images_dir = self.output_dir / "images"
        self.images_dir.mkdir(parents=True, exist_ok=True)

    def copy_and_update_jsonl(
        self, 
        input_jsonl: str, 
        output_jsonl: str, 
        base_path: str = "images",
        copy_images: bool = True
    ):
        """
        Process a JSONL file: copy images and update paths

        Args:
            input_jsonl: Path to input JSONL file
            output_jsonl: Path to output JSONL file
            base_path: Base path to use in the JSONL (relative or absolute)
            copy_images: If True, copy images to output directory
        """
        if not os.path.exists(input_jsonl):
            print(f"❌ Input file not found: {input_jsonl}")
            return

        print(f"\n📝 Processing {input_jsonl}...")
        
        updated_samples = []
        images_copied = 0
        errors = 0

        with open(input_jsonl, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                try:
                    sample = json.loads(line.strip())
                    
                    # Find the image path in the sample
                    user_content = sample["messages"][0]["content"]
                    for item in user_content:
                        if item.get("type") == "image":
                            old_image_path = item["image"]
                            
                            if copy_images:
                                # Copy image to output directory
                                if os.path.exists(old_image_path):
                                    image_filename = os.path.basename(old_image_path)
                                    new_image_path = self.images_dir / image_filename
                                    
                                    # Copy if not already there
                                    if not new_image_path.exists():
                                        shutil.copy2(old_image_path, new_image_path)
                                        images_copied += 1
                                    
                                    # Update path in JSONL
                                    item["image"] = f"{base_path}/{image_filename}"
                                else:
                                    print(f"⚠️  Image not found: {old_image_path}")
                                    errors += 1
                                    continue
                            else:
                                # Just update the path without copying
                                image_filename = os.path.basename(old_image_path)
                                item["image"] = f"{base_path}/{image_filename}"
                    
                    updated_samples.append(sample)
                    
                except Exception as e:
                    print(f"⚠️  Error on line {line_num}: {e}")
                    errors += 1

        # Write updated JSONL
        output_path = self.output_dir / output_jsonl
        with open(output_path, 'w', encoding='utf-8') as f:
            for sample in updated_samples:
                f.write(json.dumps(sample, ensure_ascii=False) + '\n')

        print(f"✅ Processed {len(updated_samples)} samples")
        if copy_images:
            print(f"   📸 Copied {images_copied} images")
        if errors > 0:
            print(f"   ⚠️  {errors} errors")

    def create_colab_readme(self):
        """Create a README with Colab usage instructions"""
        readme_content = """# Training Data for Google Colab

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
"""
        
        readme_path = self.output_dir / "README.md"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        print(f"📄 Created README.md with Colab instructions")


def main():
    parser = argparse.ArgumentParser(
        description='Prepare training data for Google Colab',
        epilog='Examples:\n'
               '  Single file:  python prepare_for_colab.py --jsonl data.jsonl\n'
               '  Two files:    python prepare_for_colab.py --train_jsonl train.jsonl --val_jsonl val.jsonl',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        '--jsonl',
        default='training_data.jsonl',
        help='Path to JSONL file (default: training_data.jsonl). Use this for single file mode.'
    )
    parser.add_argument(
        '--train_jsonl',
        help='Path to training JSONL file (use with --val_jsonl for two-file mode)'
    )
    parser.add_argument(
        '--val_jsonl',
        help='Path to validation JSONL file (use with --train_jsonl for two-file mode)'
    )
    parser.add_argument(
        '--output_name',
        default='data.jsonl',
        help='Output filename for single file mode (default: data.jsonl)'
    )
    parser.add_argument(
        '--output_dir',
        default='colab_package',
        help='Output directory for Colab package (default: colab_package)'
    )
    parser.add_argument(
        '--base_path',
        default='images',
        help='Base path to use in JSONL files (default: images)'
    )
    parser.add_argument(
        '--no_copy',
        action='store_true',
        help='Only update paths without copying images (if images already organized)'
    )

    args = parser.parse_args()

    print("🚀 Preparing data for Google Colab...")
    print(f"   📁 Output directory: {args.output_dir}")
    print(f"   🔗 Base path in JSONL: {args.base_path}")
    
    preparer = ColabDataPreparer(args.output_dir)

    # Determine mode: two-file mode if both train_jsonl and val_jsonl are specified
    if args.train_jsonl and args.val_jsonl:
        # Two-file mode
        print(f"   📝 Two-file mode")
        preparer.copy_and_update_jsonl(
            args.train_jsonl,
            "train.jsonl",
            args.base_path,
            copy_images=not args.no_copy
        )
        preparer.copy_and_update_jsonl(
            args.val_jsonl,
            "val.jsonl",
            args.base_path,
            copy_images=not args.no_copy
        )
    else:
        # Single file mode (default)
        print(f"   📝 Single file mode: {args.jsonl}")
        preparer.copy_and_update_jsonl(
            args.jsonl,
            args.output_name,
            args.base_path,
            copy_images=not args.no_copy
        )

    # Create README
    preparer.create_colab_readme()

    print("\n✨ Done! Package ready for Colab:")
    print(f"   📦 Directory: {args.output_dir}/")
    print(f"   📸 Images: {args.output_dir}/images/")
    
    if args.train_jsonl and args.val_jsonl:
        print(f"   📄 Training: {args.output_dir}/train.jsonl")
        print(f"   📄 Validation: {args.output_dir}/val.jsonl")
    else:
        print(f"   📄 Data file: {args.output_dir}/{args.output_name}")
    
    print(f"\n💡 Next steps:")
    print(f"   1. Zip the folder: zip -r {args.output_dir}.zip {args.output_dir}/")
    print(f"   2. Upload to Google Colab or Google Drive")
    print(f"   3. See README.md for usage instructions")


if __name__ == "__main__":
    main()
