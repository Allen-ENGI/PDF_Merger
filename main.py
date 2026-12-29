import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PyPDF2 import PdfMerger
from PIL import Image
import img2pdf

class PDFMergerApp:
    def __init__(self, app):
        self.app = app
        self.app.title("PDF Merger & Image to PDF Converter")
        self.app.geometry("700x500")
        
        self.files = []  # Store file paths
        self.file_types = []  # Store type: 'pdf' or 'image'
        
        # Default page size (A4 in points)
        self.page_width = 595
        self.page_height = 842
        
        # UI Setup
        self.setup_ui()
    
    def setup_ui(self):
        # Top frame for buttons
        top_frame = tk.Frame(self.app)
        top_frame.pack(pady=10)
        
        # Add PDF button
        pdf_btn = tk.Button(top_frame, text="Add PDFs", command=self.add_pdfs, width=12)
        pdf_btn.pack(side=tk.LEFT, padx=5)
        
        # Add Images button
        img_btn = tk.Button(top_frame, text="Add Images", command=self.add_images, width=12)
        img_btn.pack(side=tk.LEFT, padx=5)
        
        # Merge button
        merge_btn = tk.Button(top_frame, text="Merge All", command=self.merge_and_save, width=12, bg='lightblue')
        merge_btn.pack(side=tk.LEFT, padx=5)
        
        # Clear button
        clear_btn = tk.Button(top_frame, text="Clear List", command=self.clear_list, width=12)
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        # Page size selection
        size_frame = tk.Frame(self.app)
        size_frame.pack(pady=5)
        
        tk.Label(size_frame, text="Page Size:").pack(side=tk.LEFT, padx=5)
        
        self.size_var = tk.StringVar(value="A4")
        size_options = ttk.Combobox(size_frame, textvariable=self.size_var, 
                                    values=["A4", "Letter", "Legal", "Custom"], 
                                    state="readonly", width=10)
        size_options.pack(side=tk.LEFT, padx=5)
        size_options.bind('<<ComboboxSelected>>', self.on_size_change)
        
        # Custom size entry (hidden initially)
        self.custom_frame = tk.Frame(size_frame)
        tk.Label(self.custom_frame, text="W:").pack(side=tk.LEFT)
        self.custom_width = tk.Entry(self.custom_frame, width=5)
        self.custom_width.pack(side=tk.LEFT, padx=2)
        self.custom_width.insert(0, "595")
        tk.Label(self.custom_frame, text="H:").pack(side=tk.LEFT)
        self.custom_height = tk.Entry(self.custom_frame, width=5)
        self.custom_height.pack(side=tk.LEFT, padx=2)
        self.custom_height.insert(0, "842")
        
        # Listbox with scrollbar
        list_frame = tk.Frame(self.app)
        list_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.listbox = tk.Listbox(list_frame, selectmode=tk.SINGLE, 
                                  width=80, height=15, yscrollcommand=scrollbar.set)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)
        
        # Right-click context menu
        self.context_menu = tk.Menu(self.app, tearoff=0)
        self.context_menu.add_command(label="Remove Selected", command=self.remove_selected)
        self.context_menu.add_command(label="Move Up", command=self.move_up)
        self.context_menu.add_command(label="Move Down", command=self.move_down)
        self.listbox.bind("<Button-3>", self.show_context_menu)
        
        # Status bar
        self.status_label = tk.Label(self.app, text="Ready", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)
    
    def on_size_change(self, event=None):
        """Show/hide custom size fields based on selection"""
        if self.size_var.get() == "Custom":
            self.custom_frame.pack(side=tk.LEFT, padx=5)
            self.update_page_size()
        else:
            self.custom_frame.pack_forget()
            self.update_page_size()
    
    def update_page_size(self):
        """Update page dimensions based on selection"""
        size_map = {
            "A4": (595, 842),
            "Letter": (612, 792),
            "Legal": (612, 1008)
        }
        
        if self.size_var.get() in size_map:
            self.page_width, self.page_height = size_map[self.size_var.get()]
        elif self.size_var.get() == "Custom":
            try:
                self.page_width = int(self.custom_width.get())
                self.page_height = int(self.custom_height.get())
            except ValueError:
                pass
    
    def add_pdfs(self):
        """Add PDF files to the list"""
        files = filedialog.askopenfilenames(
            title="Select PDF Files",
            filetypes=[("PDF files", "*.pdf")]
        )
        for file in files:
            if file not in self.files:
                self.files.append(file)
                self.file_types.append('pdf')
                self.listbox.insert(tk.END, f"[PDF] {os.path.basename(file)}")
        self.update_status(f"Added {len(files)} PDF(s). Total: {len(self.files)} files")
    
    def add_images(self):
        """Add image files to the list"""
        files = filedialog.askopenfilenames(
            title="Select Image Files",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.tif"),
                ("All files", "*.*")
            ]
        )
        for file in files:
            if file not in self.files:
                self.files.append(file)
                self.file_types.append('image')
                self.listbox.insert(tk.END, f"[IMG] {os.path.basename(file)}")
        self.update_status(f"Added {len(files)} image(s). Total: {len(self.files)} files")
    
    def clear_list(self):
        """Clear all files from the list"""
        if self.files and messagebox.askyesno("Clear List", "Remove all files from the list?"):
            self.files.clear()
            self.file_types.clear()
            self.listbox.delete(0, tk.END)
            self.update_status("List cleared")
    
    def remove_selected(self):
        """Remove selected file from the list"""
        selected = self.listbox.curselection()
        if selected:
            index = selected[0]
            self.listbox.delete(index)
            del self.files[index]
            del self.file_types[index]
            self.update_status("File removed")
    
    def move_up(self):
        """Move selected file up in the list"""
        selected = self.listbox.curselection()
        if selected and selected[0] > 0:
            index = selected[0]
            # Swap in lists
            self.files[index], self.files[index-1] = self.files[index-1], self.files[index]
            self.file_types[index], self.file_types[index-1] = self.file_types[index-1], self.file_types[index]
            # Update listbox
            self.update_listbox()
            self.listbox.selection_set(index-1)
    
    def move_down(self):
        """Move selected file down in the list"""
        selected = self.listbox.curselection()
        if selected and selected[0] < len(self.files) - 1:
            index = selected[0]
            # Swap in lists
            self.files[index], self.files[index+1] = self.files[index+1], self.files[index]
            self.file_types[index], self.file_types[index+1] = self.file_types[index+1], self.file_types[index]
            # Update listbox
            self.update_listbox()
            self.listbox.selection_set(index+1)
    
    def show_context_menu(self, event):
        """Show right-click context menu"""
        self.context_menu.post(event.x_root, event.y_root)
    
    def update_listbox(self):
        """Refresh the listbox display"""
        self.listbox.delete(0, tk.END)
        for i, file in enumerate(self.files):
            icon = "[PDF]" if self.file_types[i] == 'pdf' else "[IMG]"
            self.listbox.insert(tk.END, f"{icon} {os.path.basename(file)}")
    
    def update_status(self, message):
        """Update status bar"""
        self.status_label.config(text=message)
        self.app.update_idletasks()
    
    def merge_and_save(self):
        """Merge PDFs and/or images into a single PDF with consistent page size"""
        if not self.files:
            messagebox.showwarning("No Files", "Please add PDF or image files to merge.")
            return
        
        # Update page size before merging
        self.update_page_size()
        
        # Ask where to save
        output_file = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            title="Save Merged PDF As"
        )
        if not output_file:
            return
        
        try:
            self.update_status("Processing...")
            temp_pdfs = []
            
            # Process each file
            for i, (file, file_type) in enumerate(zip(self.files, self.file_types)):
                self.update_status(f"Processing {i+1}/{len(self.files)}: {os.path.basename(file)}")
                
                if file_type == 'pdf':
                    # Use PDF directly
                    temp_pdfs.append(file)
                else:  # image
                    # Convert image to PDF with consistent size
                    temp_pdf = self.image_to_pdf(file, i)
                    if temp_pdf:
                        temp_pdfs.append(temp_pdf)
            
            if not temp_pdfs:
                messagebox.showerror("Error", "No valid files to merge.")
                return
            
            # Merge all PDFs
            merger = PdfMerger()
            for pdf in temp_pdfs:
                if os.path.exists(pdf):
                    merger.append(pdf)
                else:
                    messagebox.showwarning("Warning", f"File not found: {pdf}")
            
            # Save final PDF
            merger.write(output_file)
            merger.close()
            
            # Clean up temporary files
            for i, (file, file_type) in enumerate(zip(self.files, self.file_types)):
                if file_type == 'image':
                    temp_path = f"temp_img_{i}.pdf"
                    if os.path.exists(temp_path):
                        os.remove(temp_path)
            
            self.update_status(f"Successfully merged {len(temp_pdfs)} files")
            messagebox.showinfo("Success", f"Merged PDF saved as:\n{output_file}")
            
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred:\n{str(e)}")
            self.update_status("Error occurred")
    
    def image_to_pdf(self, image_path, index):
        """Convert an image to PDF with consistent page size"""
        try:
            # Open image
            img = Image.open(image_path)
            
            # Convert to RGB if necessary (for PNG with alpha)
            if img.mode in ('RGBA', 'LA', 'P'):
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                rgb_img.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                img = rgb_img
            elif img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Calculate scaling to fit page
            img_width, img_height = img.size
            
            # Convert points to pixels (1 point = 1/72 inch, 96 DPI)
            # Using img2pdf default DPI (72 DPI)
            max_width = self.page_width
            max_height = self.page_height
            
            # Calculate scale to fit within page while maintaining aspect ratio
            scale = min(max_width / img_width, max_height / img_height, 1.0)
            
            if scale < 1.0:
                new_width = int(img_width * scale)
                new_height = int(img_height * scale)
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                img_width, img_height = new_width, new_height
            
            # Create temporary PDF with img2pdf
            temp_pdf = f"temp_img_{index}.pdf"
            
            # Use img2pdf to convert with specified page size
            import io
            with open(temp_pdf, 'wb') as f:
                # Convert image to bytes
                img_bytes = io.BytesIO()
                img.save(img_bytes, format='JPEG', quality=85)
                img_bytes.seek(0)
                
                # Create PDF with fixed page size (in points)
                layout = img2pdf.get_layout_fun(
                    (self.page_width, self.page_height)
                )
                pdf_bytes = img2pdf.convert(
                    img_bytes,
                    layout_fun=layout,
                    producer="PDF Merger Tool"
                )
                f.write(pdf_bytes)
            
            return temp_pdf
            
        except Exception as e:
            messagebox.showerror("Image Error", f"Failed to convert image:\n{str(e)}")
            return None

# Run the application
if __name__ == "__main__":
    app = tk.Tk()
    pdf_app = PDFMergerApp(app)
    app.mainloop()