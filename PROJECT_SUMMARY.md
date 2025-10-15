## 🚀 Quick Start with Your Data

### Step 1: Normalize Your CSV Files

You have 4 different CSV formats. Use the normalization tool:

```bash
# Place your CSV files in raw_datasets/
cp /path/to/your/*.csv raw_datasets/

# Normalize Arabic datasets
python3 scripts/normalize_datasets.py \
  raw_datasets/your_arabic_file1.csv \
  raw_datasets/your_arabic_file2.csv \
  -o datasets/arabic_names.csv

# Normalize English datasets
python3 scripts/normalize_datasets.py \
  raw_datasets/your_english_file1.csv \
  raw_datasets/your_english_file2.csv \
  -o datasets/english_names.csv

# Validate
python3 scripts/prepare_datasets.py
```

### Step 2: Start the API

```bash
# One-command start (installs deps, validates, starts server)
./quickstart.sh

# Or manually
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Step 3: Test It
