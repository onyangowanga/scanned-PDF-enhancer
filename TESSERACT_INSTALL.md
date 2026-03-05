# TESSERACT OCR INSTALLATION GUIDE

## What is Tesseract?
Tesseract is an open-source OCR (Optical Character Recognition) engine that can extract text from images.
With Tesseract, the PDF Enhancer can create searchable PDFs and extract text from scanned documents.

## Installation Steps

### For Development (Python Script)

1. **Download Tesseract for Windows:**
   - Go to: https://github.com/UB-Mannheim/tesseract/wiki
   - Download the latest Windows installer (e.g., `tesseract-ocr-w64-setup-5.3.3.exe`)

2. **Install Tesseract:**
   - Run the installer
   - **Important:** During installation, note the installation path (usually `C:\Program Files\Tesseract-OCR`)
   - Make sure to check "Add to PATH" option during installation
   - Complete the installation

3. **Verify Installation:**
   - Open Command Prompt
   - Type: `tesseract --version`
   - You should see version information

### For Executable Version

Users of the .exe version need to:

1. Download and install Tesseract as above
2. The PDF Enhancer will automatically find Tesseract if installed in standard locations:
   - `C:\Program Files\Tesseract-OCR`
   - `C:\Program Files (x86)\Tesseract-OCR`

## Using OCR in PDF Enhancer

1. After installing Tesseract, restart the PDF Enhancer
2. The OCR checkbox should now be enabled
3. Check "📝 Perform OCR (extract searchable text)" when processing
4. The app will:
   - Extract text from each page
   - Save text to a companion file (filename_ocr_text.txt)
   - Future updates will embed text directly in the PDF

## Troubleshooting

**OCR checkbox is disabled:**
- Tesseract is not installed or not found
- Install Tesseract following the steps above
- Restart the PDF Enhancer application

**OCR is slow:**
- OCR processing is CPU-intensive
- Processing time depends on:
  - Number of pages
  - Image resolution (300 DPI by default)
  - Amount of text on each page

**OCR text is inaccurate:**
- Make sure "Clean background" option is enabled for better OCR accuracy
- Higher quality scans produce better OCR results
- The "Enhance contrast" option also helps OCR accuracy

## Supported Languages

By default, Tesseract supports English. To add other languages:

1. During Tesseract installation, select additional language packs
2. Or download language data files from: https://github.com/tesseract-ocr/tessdata
3. Place them in: `C:\Program Files\Tesseract-OCR\tessdata`

## Where is the OCR Text?

After processing with OCR enabled:
- Enhanced PDF: `yourfile_enhanced.pdf` (the enhanced images)
- OCR Text: `yourfile_enhanced_ocr_text.txt` (extracted searchable text)

Future updates will embed the text layer directly into the PDF for fully searchable PDFs!
