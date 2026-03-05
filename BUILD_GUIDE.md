# BUILDING WINDOWS EXECUTABLE

This guide explains how to create a standalone Windows executable (.exe) that can be distributed to users who don't have Python installed.

## Prerequisites

1. Python and all dependencies installed (run `setup.bat`)
2. PyInstaller installed (included in requirements.txt)
3. Poppler installed in the project folder

## Quick Build

Simply run:
```
build_exe.bat
```

This will:
- Clean previous builds
- Create a standalone executable
- Include Poppler files
- Output to `dist\PDF_Enhancer.exe`

## Build Process Details

### What Gets Included:

✅ **Included in the .exe:**
- All Python code and libraries
- OpenCV, NumPy, Pillow, etc.
- Poppler binaries (for PDF processing)
- GUI components (Tkinter)

❌ **Not Included (optional):**
- Tesseract OCR (users install separately if they want OCR)

### File Locations After Build:

```
campus melody\
  ├── build\           ← Temporary build files (can delete)
  ├── dist\
  │   └── PDF_Enhancer.exe  ← Your standalone executable!
  └── pdf_enhancer.spec     ← Build configuration
```

## Distributing the Executable

### Option 1: Single File Distribution

The `PDF_Enhancer.exe` in the `dist` folder is fully standalone:
- Copy `PDF_Enhancer.exe` to any folder
- No Python installation needed
- No additional DLLs needed
- Poppler is embedded
- Double-click to run!

### Option 2: Create an Installer (Advanced)

Use a tool like **Inno Setup** to create a professional installer:

1. Download Inno Setup: https://jrsoftware.org/isinfo.php
2. Create an installer script (example below)
3. Build the installer

### Option 3: ZIP Distribution

1. Create a folder: `PDF_Enhancer_v1.0`
2. Copy `dist\PDF_Enhancer.exe` into it
3. Add README.txt with instructions
4. Add TESSERACT_INSTALL.md for OCR users
5. ZIP the folder and distribute

## Customization

### Adding an Icon

1. Create or download a .ico file
2. Place it in the project folder (e.g., `icon.ico`)
3. Edit `pdf_enhancer.spec`:
   ```python
   icon='icon.ico'
   ```
4. Rebuild with `build_exe.bat`

### Reducing File Size

The executable is large (~100-200 MB) because it includes:
- OpenCV libraries
- NumPy
- Poppler binaries

To reduce size:
1. Use external Poppler installation (not recommended for distribution)
2. Remove unused image processing features
3. Use UPX compression (already enabled)

### Build for Different Architectures

**64-bit (default):**
```
pyinstaller pdf_enhancer.spec
```

**32-bit:**
Use 32-bit Python and rebuild

## Testing the Executable

Before distributing:

1. **Test on a clean machine:**
   - Virtual machine without Python
   - Friend's computer
   - Fresh Windows installation

2. **Test all features:**
   - Browse and select PDF
   - All enhancement options
   - Page range selection
   - Output to different folders
   - OCR (if Tesseract is installed)

3. **Test error handling:**
   - Try with corrupted PDFs
   - Try with large PDFs (100+ pages)
   - Try with small PDFs (1-2 pages)

## Troubleshooting Build Issues

### "Module not found" errors
- Make sure all dependencies are in requirements.txt
- Reinstall: `pip install -r requirements.txt`
- Add missing modules to hiddenimports in .spec file

### Poppler not included
- Check that poppler folder exists in project
- Verify the add-data path in .spec file

### Executable won't start
- Run from command line to see errors
- Check if antivirus is blocking it
- Rebuild with `--debug` flag

### Large file size
- Normal for Python executables with many dependencies
- Typical size: 100-200 MB
- Can't significantly reduce without removing features

## Version Information

To add version info to the executable:

1. Create `version.txt`:
```
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    productvers=(1, 0, 0, 0),
    ...
  )
)
```

2. Add to build command:
```
pyinstaller --version-file=version.txt pdf_enhancer.spec
```

## Distribution Checklist

Before sharing your executable:

- [ ] Test on clean Windows machine
- [ ] Test all features work correctly
- [ ] Create user documentation
- [ ] Include Tesseract installation guide
- [ ] Add README with system requirements
- [ ] Test with various PDF sizes
- [ ] Check file size is reasonable
- [ ] Scan with antivirus
- [ ] Create version number/release notes

## System Requirements for Users

Your executable will work on:

**Operating System:**
- Windows 10 (64-bit)
- Windows 11 (64-bit)
- Windows 8.1 (64-bit)

**Hardware:**
- 2 GB RAM minimum (4 GB recommended)
- 500 MB free disk space
- CPU: Any modern processor

**Optional (for OCR):**
- Tesseract-OCR installed separately

## Updates and Maintenance

When you update the code:

1. Update version number in code
2. Run `build_exe.bat` again
3. Test the new executable
4. Distribute with release notes

## Support

For build issues:
- Check PyInstaller documentation: https://pyinstaller.org/
- Common issues: https://github.com/pyinstaller/pyinstaller/wiki

For Python packaging:
- Official guide: https://packaging.python.org/
