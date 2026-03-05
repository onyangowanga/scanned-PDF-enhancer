"""
PDF Enhancer - Enhance scanned book PDFs
Improves image quality, removes background noise, straightens pages, and more.
Now with OCR capability!
"""

import os
import sys
import shutil
import cv2
import numpy as np
from PIL import Image
import pdf2image
import img2pdf
from tkinter import Tk, Label, Button, filedialog, StringVar, ttk, messagebox, IntVar, Checkbutton, Canvas
from tkinter.ttk import Progressbar
import threading

# OCR imports
try:
    import pytesseract
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    from PyPDF2 import PdfReader, PdfWriter
    import io
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False


class PDFEnhancer:
    """Main class for PDF enhancement operations"""
    
    def __init__(self):
        self.progress_callback = None
        self.tesseract_path = None
        self.cancel_flag = False  # Flag for cancellation
        self._find_tesseract()
    
    def cancel_processing(self):
        """Signal to cancel current processing"""
        self.cancel_flag = True
    
    def reset_cancel_flag(self):
        """Reset the cancel flag for new processing"""
        self.cancel_flag = False
    
    def split_facing_pages(self, image):
        """Split a page with 2 facing pages into left and right pages"""
        h, w = image.shape[:2]
        mid = w // 2
        
        # Split into left and right halves
        left_page = image[:, :mid]
        right_page = image[:, mid:]
        
        return left_page, right_page
    
    def reorder_booklet_pages(self, pages):
        """
        Reorder pages from booklet format to sequential format
        
        Booklet format (for n sheets = 2n pages):
        Sheet 1: page n*2, page 1
        Sheet 2: page 2, page n*2-1
        Sheet 3: page n*2-2, page 3
        ...
        
        Args:
            pages: List of tuples (left_page, right_page) from each sheet
        
        Returns:
            List of pages in sequential order
        """
        total_sheets = len(pages)
        total_pages = total_sheets * 2
        sequential_pages = [None] * total_pages
        
        for sheet_idx, (left_page, right_page) in enumerate(pages):
            # For booklet: outer sheets have extreme page numbers
            # Sheet 1 (idx 0): left=page_n*2, right=page_1
            # Sheet 2 (idx 1): left=page_2, right=page_n*2-1
            
            if sheet_idx % 2 == 0:
                # Even sheets (0, 2, 4...): left is back page, right is front page
                back_page_num = total_pages - sheet_idx - 1  # 0-indexed
                front_page_num = sheet_idx
                
                sequential_pages[front_page_num] = right_page
                sequential_pages[back_page_num] = left_page
            else:
                # Odd sheets (1, 3, 5...): left is front page, right is back page
                front_page_num = sheet_idx
                back_page_num = total_pages - sheet_idx - 1
                
                sequential_pages[front_page_num] = left_page
                sequential_pages[back_page_num] = right_page
        
        # Filter out any None values
        return [p for p in sequential_pages if p is not None]
    
    def _find_tesseract(self):
        """Find Tesseract OCR installation"""
        # Common Tesseract installation paths
        common_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "tesseract", "tesseract.exe"),
        ]
        
        for path in common_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                self.tesseract_path = path
                return
        
    def perform_ocr(self, image):
        """Perform OCR on an image"""
        if not OCR_AVAILABLE:
            return None
        
        try:
            # Convert to PIL Image if it's a numpy array
            if isinstance(image, np.ndarray):
                pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            else:
                pil_image = image
            
            # Perform OCR
            text = pytesseract.image_to_string(pil_image, lang='eng')
            return text
        except Exception as e:
            print(f"OCR error: {e}")
            return None
        
    def deskew_image(self, image):
        """Straighten tilted images"""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply binary threshold
        thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
        
        # Find all non-zero points
        coords = np.column_stack(np.where(thresh > 0))
        
        # Get the minimum area rectangle
        if len(coords) > 0:
            angle = cv2.minAreaRect(coords)[-1]
            
            # Adjust angle
            if angle < -45:
                angle = -(90 + angle)
            else:
                angle = -angle
            
            # Rotate the image
            if abs(angle) > 0.5:  # Only rotate if angle is significant
                (h, w) = image.shape[:2]
                center = (w // 2, h // 2)
                M = cv2.getRotationMatrix2D(center, angle, 1.0)
                rotated = cv2.warpAffine(image, M, (w, h), 
                                        flags=cv2.INTER_CUBIC, 
                                        borderMode=cv2.BORDER_REPLICATE)
                return rotated
        
        return image
    
    def remove_noise(self, image):
        """Remove noise from the image"""
        # Apply Non-local Means Denoising
        denoised = cv2.fastNlMeansDenoisingColored(image, None, 10, 10, 7, 21)
        return denoised
    
    def enhance_contrast(self, image):
        """Enhance image contrast"""
        # Convert to LAB color space
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        cl = clahe.apply(l)
        
        # Merge channels
        enhanced_lab = cv2.merge((cl, a, b))
        enhanced = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)
        
        return enhanced
    
    def remove_background(self, image):
        """Remove or whiten background - improves readability"""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Use Otsu's thresholding to find optimal threshold
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Ensure background is white and text is black
        # Count pixels - if more than half are black, we need to invert
        black_pixels = np.sum(thresh == 0)
        white_pixels = np.sum(thresh == 255)
        
        if black_pixels > white_pixels:
            # More black than white means inverted, so flip it
            thresh = cv2.bitwise_not(thresh)
        
        # Convert back to BGR for consistency
        result = cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)
        
        return result
    
    def sharpen_image(self, image):
        """Sharpen the image"""
        # Create sharpening kernel
        kernel = np.array([[-1, -1, -1],
                          [-1,  9, -1],
                          [-1, -1, -1]])
        
        # Apply kernel
        sharpened = cv2.filter2D(image, -1, kernel)
        
        return sharpened
    
    def adjust_brightness_contrast(self, image, brightness=10, contrast=30):
        """Adjust brightness and contrast"""
        # Convert brightness and contrast to the right format
        beta = brightness
        alpha = contrast / 100.0 + 1.0
        
        # Apply brightness and contrast
        adjusted = cv2.convertScaleAbs(image, alpha=alpha, beta=beta)
        
        return adjusted
    
    def process_image(self, image, options):
        """Process a single image with selected options"""
        processed = image.copy()
        
        # Apply selected enhancements
        if options.get('deskew', True):
            processed = self.deskew_image(processed)
        
        if options.get('denoise', True):
            processed = self.remove_noise(processed)
        
        if options.get('contrast', True):
            processed = self.enhance_contrast(processed)
        
        if options.get('background', True):
            processed = self.remove_background(processed)
        else:
            # Just enhance without removing background
            if options.get('sharpen', True):
                processed = self.sharpen_image(processed)
            
            if options.get('brightness', True):
                processed = self.adjust_brightness_contrast(processed)
        
        return processed
    
    def enhance_pdf(self, input_path, output_path, options, progress_callback=None, page_range=None):
        """
        Enhance a PDF file
        
        Args:
            input_path: Path to input PDF
            output_path: Path to save enhanced PDF
            options: Dictionary of processing options
            progress_callback: Function to call with progress updates
            page_range: Tuple of (start_page, end_page) or None for all pages
        """
        try:
            self.progress_callback = progress_callback
            self.reset_cancel_flag()  # Reset cancel flag for new processing
            
            # Update progress
            if self.progress_callback:
                self.progress_callback(5, "Converting PDF to images...")
            
            # Check for cancellation
            if self.cancel_flag:
                if self.progress_callback:
                    self.progress_callback(0, "Processing cancelled")
                return False
            
            # Check for local poppler installation
            poppler_path = None
            script_dir = os.path.dirname(os.path.abspath(__file__))
            local_poppler = os.path.join(script_dir, 'poppler', 'Library', 'bin')
            
            if os.path.exists(local_poppler):
                poppler_path = local_poppler
            
            # Prepare conversion parameters
            convert_params = {
                'pdf_path': input_path,
                'dpi': 300
            }
            
            if poppler_path:
                convert_params['poppler_path'] = poppler_path
            
            # Add page range if specified
            if page_range:
                start_page, end_page = page_range
                convert_params['first_page'] = start_page
                if end_page:
                    convert_params['last_page'] = end_page
            
            # Convert PDF to images
            images = pdf2image.convert_from_path(**convert_params)
            
            # Check for cancellation
            if self.cancel_flag:
                if self.progress_callback:
                    self.progress_callback(0, "Processing cancelled")
                return False
            
            total_pages = len(images)
            processed_images = []
            split_page_pairs = []  # For booklet mode
            
            if self.progress_callback:
                if page_range:
                    start_page, end_page = page_range
                    end_str = str(end_page) if end_page else "end"
                    self.progress_callback(15, f"Processing pages {start_page}-{end_str} ({total_pages} pages)...")
                else:
                    self.progress_callback(15, f"Processing {total_pages} pages...")
            
            # Process each page
            for idx, img in enumerate(images):
                # Check for cancellation
                if self.cancel_flag:
                    if self.progress_callback:
                        self.progress_callback(0, "Processing cancelled by user")
                    return False
                
                # Convert PIL Image to OpenCV format
                cv_image = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
                
                # Split facing pages if enabled
                if options.get('split_pages', False):
                    left_page, right_page = self.split_facing_pages(cv_image)
                    
                    # Process both pages
                    processed_left = self.process_image(left_page, options)
                    processed_right = self.process_image(right_page, options)
                    
                    # Store for booklet reordering if needed
                    if options.get('booklet_mode', False):
                        split_page_pairs.append((processed_left, processed_right))
                    else:
                        # Add in order: left then right
                        processed_images.append(Image.fromarray(cv2.cvtColor(processed_left, cv2.COLOR_BGR2RGB)))
                        processed_images.append(Image.fromarray(cv2.cvtColor(processed_right, cv2.COLOR_BGR2RGB)))
                else:
                    # Process as single page
                    processed = self.process_image(cv_image, options)
                    processed_pil = Image.fromarray(cv2.cvtColor(processed, cv2.COLOR_BGR2RGB))
                    processed_images.append(processed_pil)
                
                # Update progress
                progress = 15 + int((idx + 1) / total_pages * 70)
                if self.progress_callback:
                    pages_text = f"sheet {idx + 1}/{total_pages}" if options.get('split_pages') else f"page {idx + 1}/{total_pages}"
                    self.progress_callback(progress, f"Processed {pages_text}")
            
            # Reorder booklet pages if enabled
            if options.get('split_pages', False) and options.get('booklet_mode', False) and split_page_pairs:
                if self.progress_callback:
                    self.progress_callback(85, "Reordering booklet pages...")
                
                # Check for cancellation
                if self.cancel_flag:
                    if self.progress_callback:
                        self.progress_callback(0, "Processing cancelled")
                    return False
                
                # Reorder pages from booklet format
                sequential_pages = self.reorder_booklet_pages(split_page_pairs)
                
                # Convert to PIL images
                processed_images = [Image.fromarray(cv2.cvtColor(p, cv2.COLOR_BGR2RGB)) 
                                   for p in sequential_pages]
            
            # Check for cancellation before final conversion
            if self.cancel_flag:
                if self.progress_callback:
                    self.progress_callback(0, "Processing cancelled")
                return False
            
            if self.progress_callback:
                self.progress_callback(90, "Converting images back to PDF...")
            
            # Save processed images as PDF
            # Convert PIL images to bytes
            image_bytes = []
            ocr_texts = []
            
            for idx, img in enumerate(processed_images):
                # Save to bytes
                import io as io_module
                img_byte_arr = io_module.BytesIO()
                img.save(img_byte_arr, format='PNG')
                image_bytes.append(img_byte_arr.getvalue())
                
                # Perform OCR if enabled
                if options.get('ocr', False) and OCR_AVAILABLE:
                    if self.progress_callback:
                        self.progress_callback(90 + int(idx / len(processed_images) * 5), 
                                             f"Performing OCR on page {idx + 1}/{len(processed_images)}...")
                    text = self.perform_ocr(img)
                    ocr_texts.append(text if text else "")
                else:
                    ocr_texts.append(None)
            
            # Create PDF from images
            with open(output_path, "wb") as f:
                f.write(img2pdf.convert(image_bytes))
            
            # Add OCR layer if enabled (this creates a searchable PDF)
            if options.get('ocr', False) and OCR_AVAILABLE and any(ocr_texts):
                if self.progress_callback:
                    self.progress_callback(95, "Adding OCR text layer...")
                # Note: Full OCR layer implementation would require pdf-lib or similar
                # For now, we create a companion text file
                text_output = output_path.replace('.pdf', '_ocr_text.txt')
                with open(text_output, 'w', encoding='utf-8') as txt_file:
                    for idx, text in enumerate(ocr_texts):
                        if text:
                            txt_file.write(f"=== Page {idx + 1} ===\n")
                            txt_file.write(text)
                            txt_file.write("\n\n")
            
            if self.progress_callback:
                self.progress_callback(100, "Enhancement complete!")
            
            return True
            
        except Exception as e:
            if self.progress_callback:
                self.progress_callback(0, f"Error: {str(e)}")
            raise e


class PDFEnhancerGUI:
    """GUI for PDF Enhancer"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Enhancer - Scanned Book Restoration Tool")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Set minimum window size
        self.root.minsize(850, 650)
        
        self.enhancer = PDFEnhancer()
        self.selected_file = StringVar()
        
        # Processing options
        self.option_deskew = IntVar(value=1)
        self.option_denoise = IntVar(value=1)
        self.option_contrast = IntVar(value=1)
        self.option_background = IntVar(value=1)
        self.option_sharpen = IntVar(value=1)
        self.option_brightness = IntVar(value=1)
        self.option_ocr = IntVar(value=0)  # OCR off by default (requires Tesseract)
        
        # Booklet/Facing pages options
        self.option_split_pages = IntVar(value=0)  # Split facing pages off by default
        self.option_booklet_mode = IntVar(value=0)  # Booklet reordering off by default
        
        # Output path
        self.output_file = StringVar()
        self.auto_save = IntVar(value=1)
        
        # Page range options
        self.use_page_range = IntVar(value=0)  # Default to all pages
        self.start_page = StringVar(value="1")
        self.end_page = StringVar(value="")  # Empty means last page
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the user interface with modern tabbed layout"""
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        # ===== TOP SECTION: FILE SELECTION & ACTIONS (Always Visible) =====
        top_section = ttk.Frame(main_container)
        top_section.pack(fill="x", pady=(0, 10))
        
        # Title
        title = Label(top_section, text="📚 PDF Enhancer Pro", 
                     font=("Segoe UI", 18, "bold"), fg="#1976D2")
        title.pack(pady=(0, 10))
        
        # File selection frame
        file_frame = ttk.LabelFrame(top_section, text="📄 Select PDF File", padding=10)
        file_frame.pack(fill="x", pady=(0, 10))
        
        # File path display
        file_display_frame = ttk.Frame(file_frame)
        file_display_frame.pack(fill="x", pady=(0, 10))
        
        self.file_label = ttk.Entry(file_display_frame, textvariable=self.selected_file,
                                    state="readonly", width=60)
        self.file_label.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        browse_btn = Button(file_display_frame, text="📁 Browse", command=self.browse_file,
                           bg="#1976D2", fg="white", font=("Segoe UI", 10, "bold"),
                           padx=15, pady=5, cursor="hand2", relief="flat",
                           borderwidth=0, highlightthickness=0)
        browse_btn.pack(side="left", padx=2)
        self.add_button_hover_effect(browse_btn, "#1976D2", "#1565C0")
        
        # Action buttons
        action_button_frame = ttk.Frame(file_frame)
        action_button_frame.pack(fill="x")
        
        self.process_btn = Button(action_button_frame, text="🚀 ENHANCE NOW", 
                                  command=self.process_pdf,
                                  bg="#2196F3", fg="white", 
                                  font=("Segoe UI", 12, "bold"),
                                  padx=30, pady=6,
                                  cursor="hand2", relief="flat",
                                  borderwidth=0, highlightthickness=0)
        self.process_btn.pack(side="left", padx=(0, 5))
        self.add_button_hover_effect(self.process_btn, "#2196F3", "#1E88E5")
        
        self.cancel_btn = Button(action_button_frame, text="⛔ CANCEL", 
                                 command=self.cancel_processing,
                                 bg="#0D47A1", fg="white", 
                                 font=("Segoe UI", 12, "bold"),
                                 padx=30, pady=6,
                                 cursor="hand2", relief="flat",
                                 borderwidth=0, highlightthickness=0,
                                 state="disabled")
        self.cancel_btn.pack(side="left", padx=2)
        self.add_button_hover_effect(self.cancel_btn, "#0D47A1", "#1565C0")
        
        self.export_btn = Button(action_button_frame, text="💾 EXPORT", 
                                 command=self.quick_export,
                                 bg="#1565C0", fg="white", 
                                 font=("Segoe UI", 12, "bold"),
                                 padx=30, pady=6,
                                 cursor="hand2", relief="flat",
                                 borderwidth=0, highlightthickness=0)
        self.export_btn.pack(side="left", padx=2)
        self.add_button_hover_effect(self.export_btn, "#1565C0", "#1E88E5")
        
        # ===== MIDDLE SECTION: TABBED OPTIONS =====
        # Create notebook (tabbed interface)
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill="both", expand=True, pady=(0, 10))
        
        # Tab 1: Basic Enhancement Options
        tab_basic = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_basic, text="✨ Enhancement Options")
        self.setup_basic_options_tab(tab_basic)
        
        # Tab 2: Advanced Features
        tab_advanced = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_advanced, text="⚙️ Advanced Features")
        self.setup_advanced_options_tab(tab_advanced)
        
        # Tab 3: Output Settings
        tab_output = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(tab_output, text="📋 Output Settings")
        self.setup_output_tab(tab_output)
        
        # ===== BOTTOM SECTION: PROGRESS (Always Visible) =====
        bottom_section = ttk.Frame(main_container)
        bottom_section.pack(fill="x", pady=(5, 0))
        
        progress_frame = ttk.LabelFrame(bottom_section, text="📊 Processing Status", padding=10)
        progress_frame.pack(fill="x")
        
        self.progress_var = StringVar(value="Ready to process")
        self.progress_label = Label(progress_frame, textvariable=self.progress_var,
                                    font=("Segoe UI", 10, "bold"), fg="#1976D2")
        self.progress_label.pack(pady=(0, 5))
        
        # Style the progress bar
        style.configure("Blue.Horizontal.TProgressbar", 
                       troughcolor='#E3F2FD',
                       background='#2196F3',
                       thickness=20)
        
        self.progress_bar = Progressbar(progress_frame, style="Blue.Horizontal.TProgressbar",
                                       length=600, mode='determinate')
        self.progress_bar.pack(pady=(0, 5), fill="x", expand=True)
    
    def add_button_hover_effect(self, button, color_normal, color_hover):
        """Add hover effect to a button"""
        def on_enter(e):
            if button['state'] != 'disabled':
                button['bg'] = color_hover
        
        def on_leave(e):
            if button['state'] != 'disabled':
                button['bg'] = color_normal
        
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
    
    def setup_basic_options_tab(self, parent):
        """Setup the basic enhancement options tab"""
        # Create a scrollable frame
        canvas = Canvas(parent, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind mouse wheel for scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Core Enhancement Options
        core_frame = ttk.LabelFrame(scrollable_frame, text="Core Enhancements", padding=15)
        core_frame.pack(fill="x", pady=(0, 15))
        
        enhancements = [
            ("🔄 Straighten pages (Deskew)", self.option_deskew, 
             "Automatically detects and corrects page rotation"),
            ("🧹 Remove noise", self.option_denoise, 
             "Removes spots, specks, and scanner artifacts"),
            ("🌟 Enhance contrast", self.option_contrast, 
             "Improves text clarity using CLAHE algorithm"),
            ("⚪ Clean background (Whitening)", self.option_background, 
             "Removes yellowing and background discoloration"),
            ("📐 Sharpen text", self.option_sharpen, 
             "Makes text edges crisp and readable"),
            ("💡 Adjust brightness", self.option_brightness, 
             "Optimizes overall brightness and darkness levels"),
        ]
        
        for text, variable, description in enhancements:
            frame = ttk.Frame(core_frame)
            frame.pack(fill="x", pady=5)
            
            cb = Checkbutton(frame, text=text, variable=variable,
                           font=("Segoe UI", 10, "bold"),
                           highlightthickness=0, activebackground="#f0f0f0",
                           selectcolor="white")
            cb.pack(anchor="w")
            
            desc = Label(frame, text=f"   → {description}", 
                        font=("Segoe UI", 9), fg="#666")
            desc.pack(anchor="w", padx=20)
        
        # Quick Actions
        quick_frame = ttk.Frame(scrollable_frame)
        quick_frame.pack(fill="x", pady=10)
        
        select_all_btn = Button(quick_frame, text="✓ Select All", command=self.select_all_basic,
                                bg="#42A5F5", fg="white", font=("Segoe UI", 9, "bold"), 
                                padx=15, pady=4, cursor="hand2", relief="flat",
                                borderwidth=0, highlightthickness=0)
        select_all_btn.pack(side="left", padx=5)
        self.add_button_hover_effect(select_all_btn, "#42A5F5", "#2196F3")
        
        deselect_all_btn = Button(quick_frame, text="✗ Deselect All", command=self.deselect_all_basic,
                                  bg="#64B5F6", fg="white", font=("Segoe UI", 9, "bold"), 
                                  padx=15, pady=4, cursor="hand2", relief="flat",
                                  borderwidth=0, highlightthickness=0)
        deselect_all_btn.pack(side="left", padx=5)
        self.add_button_hover_effect(deselect_all_btn, "#64B5F6", "#42A5F5")
        
        # Info
        info = Label(scrollable_frame, 
                    text="💡 Tip: All options are enabled by default for best results. Disable only if needed.",
                    font=("Segoe UI", 9), fg="#1976D2", bg="#E3F2FD", 
                    relief="solid", borderwidth=1, padx=10, pady=8)
        info.pack(fill="x", pady=10)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def setup_advanced_options_tab(self, parent):
        """Setup the advanced features tab"""
        canvas = Canvas(parent, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind mouse wheel for scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # OCR Section
        ocr_frame = ttk.LabelFrame(scrollable_frame, text="📝 OCR (Optical Character Recognition)", padding=15)
        ocr_frame.pack(fill="x", pady=(0, 15))
        
        ocr_text = "Extract searchable text from PDF pages"
        ocr_status = ""
        if not OCR_AVAILABLE:
            ocr_status = " (Libraries not installed)"
        elif not self.enhancer.tesseract_path:
            ocr_status = " (Tesseract not found - see documentation)"
        else:
            ocr_status = " ✓ Ready"
        
        self.ocr_checkbox = Checkbutton(ocr_frame, text=ocr_text + ocr_status, 
                                        variable=self.option_ocr,
                                        font=("Segoe UI", 10, "bold"),
                                        highlightthickness=0, activebackground="#f0f0f0",
                                        selectcolor="white")
        self.ocr_checkbox.pack(anchor="w", pady=5)
        
        if not OCR_AVAILABLE or not self.enhancer.tesseract_path:
            self.ocr_checkbox.config(state="disabled")
        
        Label(ocr_frame, text="   → Creates a companion text file with extracted content", 
              font=("Segoe UI", 9), fg="#666").pack(anchor="w", padx=20)
        Label(ocr_frame, text="   → Useful for searching, indexing, or converting to editable format", 
              font=("Segoe UI", 9), fg="#666").pack(anchor="w", padx=20)
        
        # Booklet/Facing Pages Section
        booklet_frame = ttk.LabelFrame(scrollable_frame, text="📖 Booklet & Facing Pages", padding=15)
        booklet_frame.pack(fill="x", pady=(0, 15))
        
        self.split_pages_checkbox = Checkbutton(
            booklet_frame, 
            text="Split facing pages (each sheet has 2 pages side-by-side)", 
            variable=self.option_split_pages,
            command=self.toggle_booklet_option,
            font=("Segoe UI", 10, "bold"),
            highlightthickness=0, activebackground="#f0f0f0",
            selectcolor="white"
        )
        self.split_pages_checkbox.pack(anchor="w", pady=5)
        
        Label(booklet_frame, text="   → Separates left and right pages from scanned sheets", 
              font=("Segoe UI", 9), fg="#666").pack(anchor="w", padx=20)
        
        # Booklet mode (indented)
        booklet_inner_frame = ttk.Frame(booklet_frame)
        booklet_inner_frame.pack(fill="x", padx=30, pady=10)
        
        self.booklet_checkbox = Checkbutton(
            booklet_inner_frame, 
            text="📚 Booklet mode (reorder pages from binding format)", 
            variable=self.option_booklet_mode,
            font=("Segoe UI", 10, "bold"),
            highlightthickness=0, activebackground="#f0f0f0",
            selectcolor="white"
        )
        self.booklet_checkbox.pack(anchor="w", pady=5)
        self.booklet_checkbox.config(state="disabled")
        
        Label(booklet_inner_frame, 
              text="→ Converts booklet sheet order to sequential pages", 
              font=("Segoe UI", 9), fg="#666").pack(anchor="w", padx=20)
        Label(booklet_inner_frame, 
              text="→ Example: Sheet 1 (pg 100 & pg 1) → becomes pages 1, 2, 3...", 
              font=("Segoe UI", 9), fg="#666").pack(anchor="w", padx=20)
        
        # Page Range Section
        page_range_frame = ttk.LabelFrame(scrollable_frame, text="📄 Page Selection", padding=15)
        page_range_frame.pack(fill="x", pady=(0, 15))
        
        custom_range_check = Checkbutton(page_range_frame, 
                                         text="Specify custom page range (default: all pages)", 
                                         variable=self.use_page_range,
                                         command=self.toggle_page_range,
                                         font=("Segoe UI", 10, "bold"),
                                         highlightthickness=0, activebackground="#f0f0f0",
                                         selectcolor="white")
        custom_range_check.pack(anchor="w", pady=5)
        
        self.page_range_controls = ttk.Frame(page_range_frame)
        self.page_range_controls.pack(fill="x", pady=10, padx=20)
        
        Label(self.page_range_controls, text="Start Page:", 
              font=("Segoe UI", 10)).pack(side="left", padx=5)
        self.start_page_entry = ttk.Entry(self.page_range_controls, 
                                          textvariable=self.start_page, 
                                          width=10)
        self.start_page_entry.pack(side="left", padx=5)
        
        Label(self.page_range_controls, text="End Page:", 
              font=("Segoe UI", 10)).pack(side="left", padx=(20, 5))
        self.end_page_entry = ttk.Entry(self.page_range_controls, 
                                        textvariable=self.end_page, 
                                        width=10)
        self.end_page_entry.pack(side="left", padx=5)
        
        Label(self.page_range_controls, 
              text="(leave end page empty for last page)", 
              font=("Segoe UI", 9), fg="gray").pack(side="left", padx=10)
        
        self.toggle_page_range()
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def setup_output_tab(self, parent):
        """Setup the output settings tab"""
        # Auto-save option
        auto_save_frame = ttk.LabelFrame(parent, text="💾 Save Options", padding=15)
        auto_save_frame.pack(fill="x", pady=(0, 15))
        
        auto_save_check = Checkbutton(auto_save_frame, 
                                      text="Auto-save to same folder (adds '_enhanced' suffix)", 
                                      variable=self.auto_save, 
                                      command=self.toggle_output_selection,
                                      font=("Segoe UI", 10, "bold"),
                                      highlightthickness=0, activebackground="#f0f0f0",
                                      selectcolor="white")
        auto_save_check.pack(anchor="w", pady=5)
        
        Label(auto_save_frame, text="   → Automatically saves enhanced PDF next to original file", 
              font=("Segoe UI", 9), fg="#666").pack(anchor="w", padx=20)
        
        # Custom output frame
        custom_frame = ttk.LabelFrame(parent, text="📁 Custom Output Location", padding=15)
        custom_frame.pack(fill="x", pady=(0, 15))
        
        self.custom_output_frame = ttk.Frame(custom_frame)
        self.custom_output_frame.pack(fill="x", pady=5)
        
        self.output_label = ttk.Entry(self.custom_output_frame, textvariable=self.output_file,
                                     state="readonly", width=50)
        self.output_label.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        self.output_browse_btn = Button(self.custom_output_frame, text="📂 Save As...", 
                                        command=self.browse_output,
                                        bg="#1E88E5", fg="white", 
                                        font=("Segoe UI", 10, "bold"),
                                        padx=15, pady=5, cursor="hand2", relief="flat",
                                        borderwidth=0, highlightthickness=0)
        self.output_browse_btn.pack(side="left")
        self.add_button_hover_effect(self.output_browse_btn, "#1E88E5", "#2196F3")
        
        self.toggle_output_selection()
        
        # Info section
        info_frame = ttk.LabelFrame(parent, text="ℹ️ Information", padding=15)
        info_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        info_text = """
📌 Output File Naming:
   • Auto-save: Adds '_enhanced' suffix to original filename
   • Custom: Choose any location and filename

📌 Processing Notes:
   • Original file is never modified
   • OCR creates separate '_ocr_text.txt' file
   • Processing time depends on file size and options selected

📌 Supported Files:
   • Input: PDF files only
   • Output: Standard PDF format (compatible with all readers)
        """
        
        Label(info_frame, text=info_text, justify="left", 
              font=("Segoe UI", 9), fg="#333").pack(anchor="w")
    
    def select_all_basic(self):
        """Select all basic enhancement options"""
        self.option_deskew.set(1)
        self.option_denoise.set(1)
        self.option_contrast.set(1)
        self.option_background.set(1)
        self.option_sharpen.set(1)
        self.option_brightness.set(1)
    
    def deselect_all_basic(self):
        """Deselect all basic enhancement options"""
        self.option_deskew.set(0)
        self.option_denoise.set(0)
        self.option_contrast.set(0)
        self.option_background.set(0)
        self.option_sharpen.set(0)
        self.option_brightness.set(0)
    
    def quick_export(self):
        """Quick export/save functionality"""
        if not self.output_file.get():
            messagebox.showinfo("Export", 
                              "Please process a PDF first, or use the 'Save As...' option in Output Settings.")
            return
        
        # If a file has been processed, allow copying to new location
        source = self.output_file.get()
        if os.path.exists(source):
            destination = filedialog.asksaveasfilename(
                title="Export enhanced PDF to",
                defaultextension=".pdf",
                initialfile=os.path.basename(source),
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
            )
            
            if destination:
                shutil.copy2(source, destination)
                messagebox.showinfo("Success", f"File exported to:\n{destination}")
        else:
            messagebox.showinfo("No file to export", 
                              "Please enhance a PDF first using the 'ENHANCE PDF NOW' button.")
    
    def browse_file(self):
        """Open file browser to select PDF"""
        filename = filedialog.askopenfilename(
            title="Select a PDF file",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if filename:
            self.selected_file.set(filename)
            # Auto-generate output path if auto-save is enabled
            if self.auto_save.get():
                base_name = os.path.splitext(filename)[0]
                self.output_file.set(f"{base_name}_enhanced.pdf")
    
    def browse_output(self):
        """Open file browser to select output location"""
        input_path = self.selected_file.get()
        initial_file = "enhanced.pdf"
        
        if input_path:
            base_name = os.path.basename(input_path)
            initial_file = os.path.splitext(base_name)[0] + "_enhanced.pdf"
        
        filename = filedialog.asksaveasfilename(
            title="Save enhanced PDF as",
            defaultextension=".pdf",
            initialfile=initial_file,
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if filename:
            self.output_file.set(filename)
    
    def toggle_output_selection(self):
        """Toggle visibility of custom output selection"""
        if self.auto_save.get():
            # Disable custom output selection
            self.output_label.config(state="disabled")
            self.output_browse_btn.config(state="disabled")
            # Auto-generate output if input is selected
            input_path = self.selected_file.get()
            if input_path:
                base_name = os.path.splitext(input_path)[0]
                self.output_file.set(f"{base_name}_enhanced.pdf")
        else:
            # Enable custom output selection
            self.output_label.config(state="readonly")
            self.output_browse_btn.config(state="normal")
    
    def toggle_page_range(self):
        """Toggle page range controls"""
        if self.use_page_range.get():
            # Enable page range controls
            self.start_page_entry.config(state="normal")
            self.end_page_entry.config(state="normal")
        else:
            # Disable page range controls
            self.start_page_entry.config(state="disabled")
            self.end_page_entry.config(state="disabled")
    
    def toggle_booklet_option(self):
        """Toggle booklet mode checkbox based on split pages checkbox"""
        if self.option_split_pages.get():
            # Enable booklet mode option
            self.booklet_checkbox.config(state="normal")
        else:
            # Disable and uncheck booklet mode
            self.booklet_checkbox.config(state="disabled")
            self.option_booklet_mode.set(0)
    
    def cancel_processing(self):
        """Cancel the current processing operation"""
        self.enhancer.cancel_processing()
        self.progress_var.set("Cancelling... please wait")
        self.cancel_btn.config(state="disabled")
    
    def update_progress(self, value, message):
        """Update progress bar and message"""
        self.progress_bar['value'] = value
        self.progress_var.set(message)
        self.root.update_idletasks()
    
    def process_pdf_thread(self, input_path, output_path, options, page_range=None):
        """Process PDF in separate thread"""
        try:
            self.enhancer.enhance_pdf(input_path, output_path, options, 
                                     self.update_progress, page_range)
            
            # Show success message
            self.root.after(0, lambda: messagebox.showinfo(
                "Success", 
                f"PDF enhanced successfully!\n\nSaved to:\n{output_path}"
            ))
            
        except Exception as e:
            # Show error message
            self.root.after(0, lambda: messagebox.showerror(
                "Error", 
                f"An error occurred:\n{str(e)}"
            ))
        finally:
            # Re-enable process button and disable cancel button
            self.root.after(0, lambda: self.process_btn.config(state="normal"))
            self.root.after(0, lambda: self.cancel_btn.config(state="disabled"))
    
    def process_pdf(self):
        """Process the selected PDF"""
        input_path = self.selected_file.get()
        
        if not input_path:
            messagebox.showwarning("No file selected", 
                                  "Please select a PDF file first.")
            return
        
        if not os.path.exists(input_path):
            messagebox.showerror("File not found", 
                               "The selected file does not exist.")
            return
        
        # Get output path
        if self.auto_save.get():
            # Generate output filename automatically
            base_name = os.path.splitext(input_path)[0]
            output_path = f"{base_name}_enhanced.pdf"
        else:
            # Use custom output path
            output_path = self.output_file.get()
            if not output_path:
                messagebox.showwarning("No output file selected", 
                                      "Please specify where to save the enhanced PDF.")
                return
        
        # Get processing options
        options = {
            'deskew': bool(self.option_deskew.get()),
            'denoise': bool(self.option_denoise.get()),
            'contrast': bool(self.option_contrast.get()),
            'background': bool(self.option_background.get()),
            'sharpen': bool(self.option_sharpen.get()),
            'brightness': bool(self.option_brightness.get()),
            'ocr': bool(self.option_ocr.get()),
            'split_pages': bool(self.option_split_pages.get()),
            'booklet_mode': bool(self.option_booklet_mode.get()),
        }
        
        # Get page range
        page_range = None
        if self.use_page_range.get():
            try:
                start = int(self.start_page.get()) if self.start_page.get() else 1
                end = int(self.end_page.get()) if self.end_page.get() else None
                
                if start < 1:
                    messagebox.showwarning("Invalid page range", 
                                          "Start page must be at least 1.")
                    return
                
                if end is not None and end < start:
                    messagebox.showwarning("Invalid page range", 
                                          "End page must be greater than or equal to start page.")
                    return
                
                page_range = (start, end)
            except ValueError:
                messagebox.showwarning("Invalid page range", 
                                      "Please enter valid page numbers.")
                return
        
        # Disable process button
        self.process_btn.config(state="disabled")
        
        # Reset progress
        self.progress_bar['value'] = 0
        self.progress_var.set("Starting enhancement...")
        
        # Process in separate thread to keep UI responsive
        thread = threading.Thread(target=self.process_pdf_thread, 
                                 args=(input_path, output_path, options, page_range))
        thread.daemon = True
        thread.start()


def main():
    """Main entry point"""
    root = Tk()
    app = PDFEnhancerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
