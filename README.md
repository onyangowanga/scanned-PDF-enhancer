# PDF Enhancer

A Python application to enhance scanned book PDFs by improving image quality, removing background noise, straightening pages, and more.

## Features

✨ **Image Enhancement Features:**
- **Deskewing**: Automatically straightens tilted/rotated pages
- **Noise Reduction**: Removes scanning artifacts and noise
- **Contrast Enhancement**: Improves text clarity using CLAHE algorithm
- **Background Cleaning**: Whitens and cleans background for better readability
- **Sharpening**: Enhances text sharpness
- **Brightness Adjustment**: Optimizes brightness levels

� **OCR (Optical Character Recognition):**
- Extract searchable text from scanned pages
- Creates companion text file with extracted content
- Requires Tesseract installation (optional)

📖 **Booklet & Facing Pages Support:**
- **Split Facing Pages**: Separates left/right pages from scanned sheets
- **Booklet Mode**: Reorders pages from booklet format to sequential order
- Perfect for digitizing booklets and bound documents

🎨 **Modern Tabbed Interface:**
- **Scalable Design**: Organized tabs prevent UI clutter
- **Enhancement Options Tab**: Core image processing features
- **Advanced Features Tab**: OCR, booklet processing, page ranges
- **Output Settings Tab**: File saving options and information
- Scrollable content areas and mouse wheel support
- See [UI_GUIDE.md](UI_GUIDE.md) for detailed interface documentation

🖥️ **User-Friendly Operation:**
- Simple file browser for PDF selection
- Checkboxes to enable/disable specific enhancements
- Real-time progress tracking with cancel button
- Automatic output file naming (adds "_enhanced" suffix)
- Export to custom locations

## Requirements

- Python 3.7 or higher
- Windows OS (scripts provided for Windows, but the Python code works on other OS too)
- Poppler (for PDF processing)

## Installation

### Step 1: Install Python
If you don't have Python installed:
1. Download from https://www.python.org/downloads/
2. During installation, check "Add Python to PATH"

### Step 2: Install Poppler
Poppler is required for PDF to image conversion:

1. Download Poppler for Windows from:
   https://github.com/oschwartz10612/poppler-windows/releases/

2. Extract the downloaded archive

3. **Option A** (Recommended): Add to system PATH
   - Copy the extracted folder to `C:\Program Files\poppler`
   - Add `C:\Program Files\poppler\Library\bin` to your system PATH

4. **Option B**: Use local installation
   - Extract to any folder and remember the path
   - You may need to modify the code to point to this location

### Step 3: Run Setup
1. Double-click `setup.bat`
2. Wait for the installation to complete
3. The script will create a virtual environment and install all dependencies

## Usage

### Starting the Application
**Option 1 - Run from source:**
1. Double-click `START_HERE.bat` to start the application
2. The GUI window will open with the modern tabbed interface

**Option 2 - Run standalone executable:**
- Double-click `dist\PDF_Enhancer.exe` (if you've built it)

### Enhancing a PDF
1. Click **"📁 Browse"** to select your scanned PDF file
2. Configure options in the tabs:
   - **Tab 1**: Choose enhancement options (all enabled by default)
   - **Tab 2**: Configure OCR, booklet mode, or page ranges
   - **Tab 3**: Set output location preferences
3. Click **"🚀 ENHANCE NOW"**
4. Monitor progress in the status bar at the bottom
5. Click **"⛔ CANCEL"** if you need to stop processing
6. The enhanced PDF will be saved (default: same folder with "_enhanced" suffix)

### Using Advanced Features

**OCR Text Extraction:**
1. Go to **Tab 2: Advanced Features**
2. Enable **"📝 Extract searchable text"**
3. Process your PDF
4. A companion `_ocr_text.txt` file will be created

**Booklet/Facing Pages:**
1. Go to **Tab 2: Advanced Features**
2. Enable **"📖 Split facing pages"**
3. Optionally enable **"📚 Booklet mode"** for automatic reordering
4. Process your PDF
5. Pages will be split and reordered as needed

**Page Range Selection:**
1. Go to **Tab 2: Advanced Features**
2. Enable **"📄 Specify custom page range"**
3. Enter start and end page numbers
4. Only selected pages will be processed

### Enhancement Options

**All options are recommended for best results, but you can customize in Tab 1:**

- ✅ **Straighten pages (Deskew)**: Fixes rotated or tilted scans
- ✅ **Remove noise**: Cleans up scanning artifacts
- ✅ **Enhance contrast**: Makes text more readable
- ✅ **Clean background (whitening)**: Removes yellowing and improves background
- ✅ **Sharpen text**: Makes text edges crisper
- ✅ **Adjust brightness**: Optimizes overall brightness

**Quick Actions:**
- **✓ Select All**: Enable all enhancement options
- **✗ Deselect All**: Disable all enhancement options

## Tips for Best Results

1. **Use high DPI scans**: The script processes at 300 DPI (configurable in code)
2. **Try different combinations**: Some books benefit from different enhancement settings
3. **Large files take time**: Processing time depends on the number of pages and file size
4. **Keep originals**: The script creates a new file, your original is safe

## Troubleshooting

### "Poppler not found" error
- Make sure Poppler is installed and in your system PATH
- Try restarting your computer after adding to PATH

### "Virtual environment not found"
- Run `setup.bat` to create the virtual environment

### Processing is slow
- This is normal for large PDFs with many pages
- Image enhancement is CPU-intensive
- Progress bar shows current status

### Out of memory errors
- Processing very large PDFs may require significant RAM
- Try processing smaller PDFs or upgrading your RAM

## Advanced Usage

### Modifying DPI
Edit `pdf_enhancer.py` and change the DPI value on this line:
```python
images = pdf2image.convert_from_path(input_path, dpi=300)
```

### Adjusting Enhancement Parameters
You can fine-tune enhancement parameters in the `PDFEnhancer` class methods:
- Contrast strength in `enhance_contrast()`
- Denoising strength in `remove_noise()`
- Sharpening kernel in `sharpen_image()`

## Technical Details

**Libraries Used:**
- **OpenCV**: Image processing operations
- **NumPy**: Array operations and image manipulation
- **Pillow (PIL)**: Image format conversion
- **pdf2image**: PDF to image conversion
- **img2pdf**: Image to PDF conversion
- **tkinter**: GUI framework with modern tabbed interface
- **pytesseract**: OCR text extraction (optional)
- **reportlab/PyPDF2**: PDF text overlay for OCR (optional)
- **pyinstaller**: Windows executable builder

**Processing Pipeline:**
1. PDF → Images (300 DPI)
2. Optional: Split facing pages
3. Image Enhancement (selected operations)
4. Optional: OCR text extraction
5. Images → PDF
6. Optional: Booklet page reordering

**UI Architecture:**
- Tabbed interface (ttk.Notebook) for organized feature access
- Scrollable canvas for extensible content
- Threaded processing for responsive UI
- Real-time progress tracking with cancellation support

## Documentation

📖 **Complete Documentation Set:**
- `UI_GUIDE.md` - Detailed interface guide with navigation tips
- `COMPLETE_GUIDE.md` - Comprehensive usage and feature guide
- `POPPLER_INSTALL.md` - Poppler installation instructions
- `TESSERACT_INSTALL.md` - OCR setup guide
- `README.md` - This file (quick start guide)

## License

This is a free tool for personal and educational use.

## Support

For issues, feature requests, or questions, please check:
- **Documentation**: See guides listed above
- Python documentation: https://docs.python.org/
- OpenCV documentation: https://docs.opencv.org/
- Tesseract OCR: https://github.com/tesseract-ocr/tesseract

## Version

**Version 2.0** - Modern UI Update (March 2026)
- ✨ New tabbed interface for better scalability
- 📖 Booklet and facing pages support
- 📝 OCR text extraction capability
- ⛔ Cancel button for long operations
- 📄 Page range selection
- 💾 Improved export options
- 🎨 Modern, responsive design

**Version 1.0** - Initial Release
- Core enhancement features
- Basic GUI with single-page layout
