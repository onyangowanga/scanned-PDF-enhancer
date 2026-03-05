# POPPLER INSTALLATION GUIDE

## What is Poppler?
Poppler is required to convert PDF pages to images for processing.

## QUICK INSTALLATION (Easy Method)

### Step 1: Download Poppler
1. Go to: https://github.com/oschwartz10612/poppler-windows/releases/latest
2. Download the file named: `Release-XX.XX.X-0.zip` (e.g., Release-24.08.0-0.zip)

### Step 2: Extract and Place in Project Folder
1. Extract the downloaded ZIP file
2. You'll get a folder named something like `poppler-24.08.0`
3. Rename it to just `poppler`
4. Copy this `poppler` folder into: `C:\Users\User\Desktop\campus melody\`

Your folder structure should look like:
```
campus melody\
  ├── pdf_enhancer.py
  ├── run.bat
  ├── poppler\
  │   ├── Library\
  │   │   ├── bin\
  │   │   │   ├── pdfinfo.exe
  │   │   │   ├── pdftoppm.exe
  │   │   │   └── ...
```

### Step 3: Run the Application
Just double-click `run.bat` - it will automatically detect the local Poppler installation!

---

## ALTERNATIVE: System-Wide Installation

If you want Poppler available for all programs:

1. Extract the poppler ZIP to: `C:\poppler\`
2. Add to System PATH:
   - Right-click "This PC" → Properties
   - Click "Advanced system settings"
   - Click "Environment Variables"
   - Under "System Variables", find "Path"
   - Click "Edit"
   - Click "New"
   - Add: `C:\poppler\Library\bin`
   - Click OK on all dialogs
3. Restart your computer

---

## Verify Installation

Run `install_poppler.bat` to check if Poppler is properly installed.

---

## Troubleshooting

**Error: "Unable to get page count"**
- Poppler is not installed or not found
- Follow the Quick Installation steps above

**Error: "pdfinfo not found"**
- The poppler\Library\bin folder is not in the right location
- Make sure the folder structure matches exactly as shown above

---

## Need Help?

Make sure the poppler folder contains:
- poppler\Library\bin\pdfinfo.exe
- poppler\Library\bin\pdftoppm.exe
- poppler\Library\bin\pdfimages.exe

These files are essential for PDF processing!
