# Plagiarism Detection System

A Flask-based plagiarism detection system that supports:
- 📄 PDF files (including scanned PDFs via OCR)
- 📝 Word documents (.docx)
- 🖼️ Images (PNG, JPG — text extracted via OCR)
- 💻 Source code files (Python, JS, C++, Java, C)
- 📃 Plain text files

## Features
- **4 similarity algorithms**: Cosine, Jaccard N-gram, Sequence Matching, Winnowing Fingerprint
- **Weighted overall score** with color-coded verdict
- **Matching passages** highlighted
- **Auto-detection** of code vs text mode
- **Drag & drop** file upload UI

## Setup

### 1. Install Tesseract OCR (system dependency)

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**Windows:** Download from https://github.com/UB-Mannheim/tesseract/wiki

**macOS:**
```bash
brew install tesseract
```

### 2. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the app
```bash
python app.py
```

Open your browser at: **http://localhost:5000**

## Project Structure
```
plagiarism_detector/
├── app.py                  # Flask routes
├── requirements.txt
├── utils/
│   ├── extractor.py        # Text extraction from all file types
│   └── detector.py         # Similarity algorithms & plagiarism logic
└── templates/
    └── index.html          # Frontend UI
```

## API Endpoints

### POST /api/detect
Upload two files for comparison.
- Form data: `file1`, `file2`

### POST /api/detect-text
Compare two raw text strings.
- JSON body: `{ "text1": "...", "text2": "..." }`

## Similarity Algorithms

| Algorithm | Description | Weight |
|-----------|-------------|--------|
| Cosine Similarity | TF-based vector similarity | 25% |
| Jaccard N-gram | 3-gram set overlap | 30% |
| Sequence Match | Longest common subsequence ratio | 20% |
| Fingerprint (Winnowing) | Hash-based robust fingerprinting | 25% |

## Verdict Thresholds

| Score | Verdict |
|-------|---------|
| ≥ 70% | 🚨 HIGH PLAGIARISM |
| 40–69% | ⚠️ MODERATE SIMILARITY |
| 20–39% | 🟡 LOW SIMILARITY |
| < 20% | ✅ ORIGINAL |
