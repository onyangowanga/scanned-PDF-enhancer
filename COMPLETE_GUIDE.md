# 📚 PDF Enhancer - Complete Setup & Build Guide

Welcome! This guide covers everything from setup to creating a Windows executable.

## 🎯 Quick Start

### For Users (Python Version):
1. Run `START_HERE.bat` - Launches the application
2. That's it!

### For Developers (Building .exe):
1. Run `setup.bat` - Install dependencies
2. Run `build_exe.bat` - Create Windows executable
3. Find your .exe in `dist\PDF_Enhancer.exe`

---

## ✨ Features

### Image Enhancement:
- ✅ **Deskewing** - Straighten tilted pages
- ✅ **Noise Reduction** - Remove scanning artifacts  
- ✅ **Contrast Enhancement** - Improve text clarity
- ✅ **Background Cleaning** - Whiten yellowed pages
- ✅ **Sharpening** - Enhance text edges
- ✅ **Brightness Adjustment** - Optimize lighting

### Advanced Features:
- ✅ **Page Range Selection** - Process specific pages only
- ✅ **OCR Support** - Extract searchable text (requires Tesseract)
- ✅ **Batch Processing** - Handle multi-page documents
- ✅ **Progress Tracking** - Real-time status updates
- ✅ **Custom Output** - Save anywhere you want

---

## 📦 What's Included

### Main Files:
- `pdf_enhancer.py` - Main application
- `START_HERE.bat` - Easy launcher
- `requirements.txt` - Python dependencies

### Setup Scripts:
- `setup.bat` - One-click setup
- `build_exe.bat` - Build Windows executable

### Documentation:
- `README.md` - This file
- `POPPLER_INSTALL.md` - Poppler installation guide
- `TESSERACT_INSTALL.md` - OCR setup guide
- `BUILD_GUIDE.md` - Detailed build instructions

---

## 🚀 Installation & Setup

### Step 1: Install Python Requirements

Run the setup script:
```
setup.bat
```

This installs all required Python packages:
- OpenCV - Image processing
- NumPy - Array operations
- Pillow - Image handling
- pdf2image - PDF conversion
- img2pdf - PDF creation
- pytesseract - OCR support (optional)
- PyInstaller - Executable builder

### Step 2: Install Poppler (Required)

**Option A: Quick Local Setup (Recommended)**
1. Download from: https://github.com/oschwartz10612/poppler-windows/releases/latest
2. Extract the ZIP file
3. Rename folder to `poppler`
4. Copy to: `campus melody\poppler\`

**Option B: System-Wide Install**
See [POPPLER_INSTALL.md](POPPLER_INSTALL.md) for details

### Step 3: Install Tesseract (Optional - for OCR)

Only needed if you want OCR text extraction:

1. Download from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run the installer
3. See [TESSERACT_INSTALL.md](TESSERACT_INSTALL.md) for details

---

## 🎮 Using the Application

### Launch:
Double-click `START_HERE.bat`

### Basic Usage:
1. **Select PDF** - Click Browse, choose your scanned PDF
2. **Choose Options** - Check/uncheck enhancement features
3. **Page Range** (optional) - Select specific pages or leave unchecked for all
4. **OCR** (optional) - Enable to extract text (Tesseract required)
5. **Click** 🚀 **ENHANCE NOW**
6. **Wait** - Progress bar shows status
7. **Done!** - Enhanced PDF saved automatically

### Output:
- `yourfile_enhanced.pdf` - Enhanced document
- `yourfile_enhanced_ocr_text.txt` - Extracted text (if OCR was used)

---

## 🔨 Building Windows Executable

### Why Build an .exe?
- **Portable** - Works without Python installed
- **Shareable** - Give to anyone with Windows
- **Professional** - No command line needed
- **Standalone** - All dependencies included

### How to Build:

1. **Make sure setup is complete:**
   ```
   setup.bat
   ```

2. **Run the build script:**
   ```
   build_exe.bat
   ```

3. **Wait** - Build takes 2-5 minutes

4. **Find your executable:**
   ```
   dist\PDF_Enhancer.exe
   ```

### Distribution:

Your `.exe` file is completely standalone:
- ✅ No Python needed
- ✅ No DLL files needed
- ✅ Poppler included
- ✅ Just copy and run!

**Note:** OCR users still need to install Tesseract separately.

See [BUILD_GUIDE.md](BUILD_GUIDE.md) for advanced options.

---

## 📁 Project Structure

```
campus melody\
  ├── pdf_enhancer.py          # Main application
  ├── START_HERE.bat           # Launch script
  ├── setup.bat                # Setup script
  ├── build_exe.bat            # Build executable
  ├── requirements.txt         # Python dependencies
  ├── pdf_enhancer.spec        # PyInstaller config
  │
  ├── venv\                    # Virtual environment
  ├── poppler\                 # Poppler binaries
  │   └── Library\bin\
  │
  ├── dist\                    # Built executables
  │   └── PDF_Enhancer.exe
  │
  └── Documentation\
      ├── README.md            # This file
      ├── POPPLER_INSTALL.md
      ├── TESSERACT_INSTALL.md
      └── BUILD_GUIDE.md
```

---

## 🎨 Features in Detail

### 1. Image Enhancement Options

All options are enabled by default for best results:

- **Deskew**: Automatically detects and corrects page rotation (±45°)
- **Denoise**: Removes scanner noise and artifacts
- **Contrast**: Uses CLAHE algorithm for optimal text visibility
- **Background**: Whitens yellowed pages, removes aging effects
- **Sharpen**: Enhances text edges for crisper appearance
- **Brightness**: Auto-adjusts for optimal readability

### 2. Page Range

Process only the pages you need:

- **All pages** (default): Unchecked = process entire PDF
- **Custom range**: Check box and enter:
  - Start Page: First page to process
  - End Page: Last page (empty = document end)

Examples:
- Pages 1-10: Start=1, End=10
- Pages 5 to end: Start=5, End=(empty)
- Single page 25: Start=25, End=25

### 3. OCR (Text Extraction)

**Requirements:** Tesseract-OCR installed

**What it does:**
- Extracts text from scanned pages
- Creates searchable text file
- Useful for copying text from scans

**Output:**
- `filename_enhanced_ocr_text.txt`
- Page-by-page extracted text
- UTF-8 encoding

**Performance:**
- Adds 2-5 seconds per page
- CPU-intensive operation
- Better results with "Clean background" enabled

---

## ⚡ Performance Tips

### Processing Speed:

**Fast Processing:**
- Uncheck unnecessary options
- Use page range for large PDFs
- Disable OCR if not needed

**Best Quality:**
- Keep all enhancement options enabled
- Use full page range
- Enable OCR for searchable documents

### Memory Usage:

**Large PDFs (100+ pages):**
- Process in batches using page range
- Close other applications
- Minimum 4GB RAM recommended

**Optimal Settings:**
- Process 20-50 pages at a time for very large documents
- Restart application between batches for best performance

---

## 🐛 Troubleshooting

### "Poppler not found"
**Solution:** Install Poppler following [POPPLER_INSTALL.md](POPPLER_INSTALL.md)

### "Virtual environment not found"
**Solution:** Run `setup.bat`

### OCR checkbox disabled
**Solution:** Install Tesseract following [TESSERACT_INSTALL.md](TESSERACT_INSTALL.md)

### "Unable to get page count"
**Solution:** Poppler not properly installed or PDF is corrupted

### Processing is very slow
- **Normal:** Large PDFs take time (1-2 seconds per page)
- **Tip:** Use page range to process in batches
- **Tip:** Disable OCR for faster processing

### White text on black background
**Fixed:** Latest version corrects color inversion automatically

### Executable won't start
- **Try:** Run as Administrator
- **Check:** Antivirus isn't blocking it
- **Test:** Run from Command Prompt to see errors

---

## 📊 System Requirements

### For Python Version:
- **OS:** Windows 8.1/10/11
- **Python:** 3.7 or higher
- **RAM:** 2GB minimum, 4GB recommended
- **Disk:** 500MB for dependencies + PDF size

### For .exe Version:
- **OS:** Windows 10/11 (64-bit)
- **RAM:** 2GB minimum, 4GB recommended
- **Disk:** 500MB + PDF size
- **Python:** NOT required!

### Optional (OCR):
- **Tesseract-OCR:** For text extraction
- **Additional:** 100-200MB disk space

---

## 🔄 Updates & Maintenance

### Updating the Application:

1. Download new `pdf_enhancer.py`
2. Run application with `START_HERE.bat`
3. OR rebuild .exe with `build_exe.bat`

### Updating Dependencies:

```
pip install -r requirements.txt --upgrade
```

---

## 📝 License & Credits

This application uses:
- **OpenCV** - Image processing
- **Poppler** - PDF rendering
- **Tesseract** - OCR engine
- **Python** - Programming language

All open-source projects maintained by their respective communities.

---

## 💡 Tips & Tricks

### Best Results:
1. Use high-quality scans (300 DPI minimum)
2. Enable all enhancement options
3. Use "Clean background" for old documents
4. Enable OCR for searchable PDFs

### Quick Processing:
1. Use page range for large books
2. Disable unnecessary options
3. Skip OCR if you don't need text

### Batch Processing:
1. Process multiple PDFs by running multiple times
2. Use output folder organization
3. Enable auto-save for convenience

---

## 🆘 Getting Help

1. **Check Documentation:**
   - POPPLER_INSTALL.md
   - TESSERACT_INSTALL.md
   - BUILD_GUIDE.md

2. **Common Issues:**
   - See Troubleshooting section above
   
3. **Error Messages:**
   - Read full error message
   - Check if dependencies are installed
   - Try restarting the application

---

## 🎉 You're Ready!

That's it! You now have:
- ✅ A powerful PDF enhancement tool
- ✅ OCR capability (with Tesseract)
- ✅ Ability to create standalone .exe
- ✅ Complete documentation

**To get started:** Run `START_HERE.bat`

**To build .exe:** Run `build_exe.bat`

**Happy Enhancing! 📚✨**
