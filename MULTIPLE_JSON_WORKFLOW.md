#  Multiple JSON Files Workflow

## Workflow for Multiple Annotation Batches

## Option A: Process & Combine Automatically (Recommended)

```bash
# 1. Copy all JSON files to the folder
cp ~/Downloads/export*.json "json from labelstudio/"

# 2. Process ALL and combine into one dataset
python pipeline.py --batch --combine
```

**Result:**
```
training_data/
├── training_20251009_130000_with_text.jsonl       ( samples from export1.json)
├── training_20251009_130000_layout_only.jsonl
├── training_20251009_130030_with_text.jsonl       ( samples from export2.json)
├── training_20251009_130030_layout_only.jsonl
├── training_20251009_130050_with_text.jsonl       ( samples from export3.json)
├── training_20251009_130050_layout_only.jsonl
├── combined_20251009_130100_with_text.jsonl       ⭐ 100 samples total 
└── combined_20251009_130100_layout_only.jsonl     ⭐ 100 samples total 
```


### Option B: Process Individually, Combine Later

```bash
# Process each JSON separately as you get them
python pipeline.py --json_file "json from labelstudio/export1.json"
python pipeline.py --json_file "json from labelstudio/export2.json"
python pipeline.py --json_file "json from labelstudio/export3.json"

# Later, combine all training files
python combine_jsonl.py training_data/*_with_text.jsonl -o final_training.jsonl
```


### Option C: Manual Shell Combination 

```bash
# Process files individually first
python pipeline.py --json_file export1.json
python pipeline.py --json_file export2.json

# Combine with simple concatenation
cat training_data/*_with_text.jsonl > combined_training.jsonl
```

## Utility Scripts

### Preview Before Combining
```bash
# Dry run - see what would be combined
python combine_jsonl.py training_data/*.jsonl --dry-run
```

### Count Samples in Each File
```bash
# Quick count
wc -l training_data/*.jsonl

# Detailed info with the utility
python combine_jsonl.py training_data/*_with_text.jsonl -o output.jsonl --dry-run
```

### Remove Duplicates (If Needed)
```bash
# Sort and remove duplicate lines
sort -u combined_training.jsonl > deduplicated_training.jsonl
```

---

## 📊 Real Example

**Input Files:**
- `export1.json` - 10 check images from batch 1
- `export2.json` - 15 check images from batch 2

**Command:**
```bash
python pipeline.py --batch --combine
```

**Output:**
```
 ================================================================== 
   DoTOCR Data Pipeline - Automated Training Data Preparation
 ================================================================== 

Batch mode: Processing ALL JSON files...
Found 2 JSON files to process

======================================================================
Processing file 1/2: export1.json
======================================================================
STEP 1: Converting Label Studio JSON to PageXML pairs
...
Step 1 Complete: Created 10 XML-image pairs

======================================================================
Processing file 2/2: export2.json
======================================================================
STEP 1: Converting Label Studio JSON to PageXML pairs
...
Step 1 Complete: Created 15 XML-image pairs

======================================================================
STEP 2: Converting PageXML pairs to DoTOCR training data
======================================================================
...
Processed: 25 samples

======================================================================
STEP 3: Combining training files
======================================================================
Combined 2 files → combined_20251009_130600_with_text.jsonl

PIPELINE SUMMARY
======================================================================
Duration: 45.23 seconds
PageXML pairs created: 25
Training data saved to: training_data/
Batch mode: Processed multiple JSON files
Files combined into unified training datasets

Pipeline completed successfully!
```

**Final output:** One file with 25 training samples ready for DoTOCR

---

## Best Practices

1. **Use batch mode for multiple files**: `python pipeline.py --batch --combine`
2. **Keep individual files**: Don't delete the individual JSONL files (useful for tracking)
3. **Name your exports descriptively**: Use meaningful names in Label Studio exports
4. **Verify sample counts**: Check that combined count = sum of individual counts
5. **Version your datasets**: Keep timestamps for reproducibility

---

## ❓ Common Questions

**Q: Can I mix different image types?**  
A: Yes! As long as they're all check images with the same label categories.

**Q: Can I add more data later?**  
A: Absolutely! Just process the new JSON and combine with existing JSONL files.

**Q: Do I need to re-process everything when adding new data?**  
A: No! Only process the new JSON, then combine with existing training files.

**Q: What if I have duplicate images across JSONs?**  
A: The pipeline will create separate samples. Use `sort -u` to deduplicate if needed.

---

## Summary

**For multiple JSON files, you have 3 options:**

| Method         | Command                                        | When to Use                              |
|----------------|------------------------------------------------|------------------------------------------|
| Automatic      | `python pipeline.py --batch --combine`         | You have all JSONs ready at once         |
| Manual Utility | `python combine_jsonl.py *.jsonl -o out.jsonl` | Fine control over which files to combine |
| hell Command   | `cat *.jsonl > combined.jsonl`                 | Quick and simple                         |


