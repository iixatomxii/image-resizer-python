import sys
import os
from PIL import Image
import tkinter as tk
from tkinter import messagebox, simpledialog

# --- Core Resizing Logic ---

def resize_image_file(input_path, width, height):
    """Resizes an image and saves it with a new name."""
    try:
        # 1. Open the image
        img = Image.open(input_path)

        # 2. Define the new size
        new_size = (width, height)
        
        # 3. Resize the image (LANCZOS is a high-quality filter)
        # Note: This will force the image to the new size, potentially distorting the aspect ratio.
        img_resized = img.resize(new_size, Image.Resampling.LANCZOS) 

        # 4. Create a new output file name
        directory, filename = os.path.split(input_path)
        name, ext = os.path.splitext(filename)
        
        # The new file will be saved as 'original_filename_resized_WxH.ext'
        new_filename = f"{name}_resized_{width}x{height}{ext}"
        output_path = os.path.join(directory, new_filename)

        # 5. Save the resized image
        # Use the original image's format (defaulting to PNG for safety)
        save_format = img.format if img.format is not None else "PNG"
        img_resized.save(output_path, format=save_format)

        return f"✅ Success: Resized '{filename}' to {width}x{height} pixels.\nSaved as: {output_path}"

    except FileNotFoundError:
        return f"❌ Error: File not found at {input_path}"
    except Exception as e:
        return f"❌ An error occurred while processing '{os.path.basename(input_path)}': {e}"

# --- GUI and Argument Handling ---

class ResizerApp:
    def __init__(self, master, file_paths):
        self.master = master
        self.file_paths = file_paths
        master.withdraw()  # Hide the main window

        # Prompt for dimensions immediately
        self.prompt_for_dimensions()

    def prompt_for_dimensions(self):
        """Asks the user to input the desired width and height."""
        # Simpledialog is a good way to get single-line user input with Tkinter
        try:
            width = simpledialog.askinteger("Input Width", "Enter the desired **WIDTH** in pixels (e.g., 512):",
                                            initialvalue=512)
            if width is None:
                messagebox.showinfo("Cancelled", "Resizing cancelled.")
                self.master.destroy()
                return

            height = simpledialog.askinteger("Input Height", "Enter the desired **HEIGHT** in pixels (e.g., 512):",
                                             initialvalue=width) # Default height to width
            if height is None:
                messagebox.showinfo("Cancelled", "Resizing cancelled.")
                self.master.destroy()
                return
            
            if width <= 0 or height <= 0:
                 messagebox.showerror("Error", "Dimensions must be positive integers.")
                 self.master.destroy()
                 return

            # Run the resize operation
            self.run_resize(width, height)

        except Exception as e:
            messagebox.showerror("Error", f"Invalid input or unexpected error: {e}")
            self.master.destroy()

    def run_resize(self, width, height):
        """Processes all dropped files with the specified dimensions."""
        results = []
        for path in self.file_paths:
            result = resize_image_file(path, width, height)
            results.append(result)

        # Show a final summary
        summary = "\n\n".join(results)
        messagebox.showinfo("Resize Complete!", summary)
        
        self.master.destroy() # Close the application when done


if __name__ == "__main__":
    # sys.argv is a list of command-line arguments.
    # sys.argv[0] is the script name. 
    # sys.argv[1:] contains the file paths dropped onto the script.
    
    # Check if files were dropped onto the script
    if len(sys.argv) > 1:
        # Get all dropped file paths
        dropped_files = sys.argv[1:]
        
        # Start the Tkinter application
        root = tk.Tk()
        app = ResizerApp(root, dropped_files)
        root.mainloop()

    else:
        # If no files are dropped (script run normally)
        print("💡 Usage:")
        print("1. **Drag and drop** one or more image files (e.g., .jpg, .png) onto this script.")
        print("2. A window will pop up asking for the desired Width and Height in pixels.")
        # Keep the console window open on Windows to see the instruction
        if os.name == 'nt':
            input("Press Enter to exit...")