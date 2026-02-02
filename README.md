# Receipt OCR Scanner

A Python script that automatically scans receipt images, extracts key data using Tesseract OCR, detects the store name, and organizes the data into CSV files grouped by store.

## Features

- **Automatic Store Detection**: Identifies stores from receipt text (CVS, Walgreens, Walmart, Target, and more)
- **Data Extraction**: Extracts store name, date, total amount, subtotal, tax, payment method, and line items
- **CSV Export**: Organizes receipts by store and exports to separate CSV files (e.g., `cvs-receipt-data.csv`)
- **Image Preprocessing**: Enhances image quality for better OCR accuracy
- **Multiple Format Support**: JPG, JPEG, PNG, BMP, TIFF

## Prerequisites

### 1. Install Tesseract OCR

**macOS:**
```bash
brew install tesseract
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

**Windows:**
Download and install from: https://github.com/UB-Mannheim/tesseract/wiki

### 2. Verify Tesseract Installation

```bash
tesseract --version
```

## Installation

1. **Clone or navigate to the project directory:**
```bash
cd receipts-ocr-practice
```

2. **Create a virtual environment (recommended):**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

## Project Structure

```
receipts-ocr-practice/
├── receipt_scanner.py      # Main scanner script
├── store_detector.py       # Store detection logic
├── requirements.txt        # Python dependencies
├── receipts/              # Place receipt images here (auto-created)
├── output/                # CSV files output here (auto-created)
└── README.md
```

## Usage

1. **Add receipt images to the `receipts/` directory:**
   - Supported formats: JPG, JPEG, PNG, BMP, TIFF
   - Example: `receipts/receipt1.jpg`, `receipts/cvs_2024.png`

2. **Run the scanner:**
```bash
python receipt_scanner.py
```

3. **Check the output:**
   - CSV files will be created in the `output/` directory
   - Files are named by store: `cvs-receipt-data.csv`, `walmart-receipt-data.csv`, etc.
   - Unknown receipts are saved to `unknown-receipt-data.csv`

## Output CSV Format

Each CSV file contains the following columns:

| Column | Description |
|--------|-------------|
| `filename` | Original receipt image filename |
| `store_name` | Detected store name |
| `date` | Transaction date (YYYY-MM-DD) |
| `total_amount` | Total amount paid |
| `subtotal` | Subtotal before tax |
| `tax` | Tax amount |
| `payment_method` | Payment method used (e.g., Credit, Cash) |
| `items` | List of purchased items (separated by \|) |
| `raw_text` | First 500 characters of OCR text |

## Supported Stores

Currently detects the following stores:
- CVS
- Walgreens
- Walmart
- Target
- Whole Foods
- Trader Joe's
- Costco
- Safeway
- Kroger
- Publix
- Rite Aid
- Home Depot
- Lowe's
- Best Buy
- Amazon
- Starbucks
- McDonald's
- Dunkin'

## Customization

### Adding New Stores

Edit `store_detector.py` and add patterns to `STORE_PATTERNS`:

```python
STORE_PATTERNS = {
    'your_store': [
        r'store name pattern',
        r'another pattern',
    ],
}
```

### Adjusting OCR Settings

Modify the Tesseract configuration in `receipt_scanner.py`:

```python
text = pytesseract.image_to_string(pil_img, config='--psm 6')
```

PSM modes:
- `--psm 6`: Assume a single uniform block of text (default)
- `--psm 4`: Assume a single column of text of variable sizes
- `--psm 3`: Fully automatic page segmentation

## Troubleshooting

### "TesseractNotFoundError"
- Ensure Tesseract is installed and in your PATH
- On macOS with Homebrew: `brew install tesseract`

### Poor OCR Accuracy
- Use high-quality images (at least 300 DPI)
- Ensure receipts are well-lit and in focus
- Try adjusting preprocessing parameters in `preprocess_image()`

### Store Not Detected
- Check if the store is in the `STORE_PATTERNS` dictionary
- Add custom patterns for your specific stores
- Review the `raw_text` column in the CSV to see what text was extracted

## Dependencies

- `pytesseract`: Python wrapper for Tesseract OCR
- `Pillow`: Image processing
- `opencv-python`: Advanced image preprocessing
- `pandas`: CSV export and data manipulation
- `python-dateutil`: Date parsing

## License

This project is open source and available for personal and educational use.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.

## Personal Notes

Working with OCR software to scan some receipts I've been saving over the years. This is what my kitchen looked like at one point 🙃

![alt text](IMG_9049.heic)
