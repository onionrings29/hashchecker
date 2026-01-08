#!/usr/bin/env python3
"""
Image Duplicate Finder
A tkinter-based GUI application to find and delete duplicate images using hash comparison.
"""

import os
import hashlib
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path
from collections import defaultdict
from PIL import Image, ImageTk
import threading
from datetime import datetime


class ImageDuplicateFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Duplicate Finder")
        self.root.geometry("900x700")

        self.selected_dir = None
        self.duplicates = {}
        self.image_hashes = {}
        self.checkboxes = {}
        self.use_trash = tk.BooleanVar(value=True)

        self.setup_ui()

    def setup_ui(self):
        # Top frame for directory selection
        top_frame = ttk.Frame(self.root, padding="10")
        top_frame.pack(fill=tk.X)

        ttk.Label(top_frame, text="Select Directory:").pack(side=tk.LEFT, padx=5)

        self.dir_label = ttk.Label(top_frame, text="No directory selected",
                                   foreground="gray")
        self.dir_label.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        ttk.Button(top_frame, text="Browse...",
                  command=self.select_directory).pack(side=tk.LEFT, padx=5)

        ttk.Button(top_frame, text="Find Duplicates",
                  command=self.find_duplicates).pack(side=tk.LEFT, padx=5)

        # Progress bar
        self.progress_frame = ttk.Frame(self.root, padding="10")
        self.progress_frame.pack(fill=tk.X)

        self.progress_label = ttk.Label(self.progress_frame, text="")
        self.progress_label.pack(side=tk.LEFT, padx=5)

        self.progress_bar = ttk.Progressbar(self.progress_frame, mode='indeterminate')

        # Results frame with scrollbar
        results_frame = ttk.Frame(self.root, padding="10")
        results_frame.pack(fill=tk.BOTH, expand=True)

        # Create canvas and scrollbar
        canvas = tk.Canvas(results_frame)
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Bottom frame for actions
        bottom_frame = ttk.Frame(self.root, padding="10")
        bottom_frame.pack(fill=tk.X)

        self.stats_label = ttk.Label(bottom_frame, text="")
        self.stats_label.pack(side=tk.LEFT, padx=5)

        # Trash option checkbox
        trash_cb = ttk.Checkbutton(bottom_frame, text="Move to _Trash folder (safer)",
                                   variable=self.use_trash)
        trash_cb.pack(side=tk.RIGHT, padx=5)

        self.delete_button = ttk.Button(bottom_frame, text="Delete Selected Duplicates",
                                       command=self.delete_duplicates, state=tk.DISABLED)
        self.delete_button.pack(side=tk.RIGHT, padx=5)

    def select_directory(self):
        directory = filedialog.askdirectory(title="Select Directory to Scan")
        if directory:
            self.selected_dir = directory
            self.dir_label.config(text=directory, foreground="black")

    def should_skip_file(self, filename):
        """Check if file should be skipped (system files, hidden files)."""
        # Skip macOS system files and hidden files
        skip_patterns = ['.DS_Store', '.localized', 'Thumbs.db', 'desktop.ini']
        if filename in skip_patterns or filename.startswith('._'):
            return True
        return False

    def get_file_hash(self, filepath):
        """Calculate SHA256 hash of a file."""
        hasher = hashlib.sha256()
        try:
            with open(filepath, 'rb') as f:
                while chunk := f.read(8192):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except Exception as e:
            print(f"Error hashing {filepath}: {e}")
            return None

    def find_duplicates_thread(self):
        """Thread worker to find duplicates."""
        if not self.selected_dir:
            messagebox.showwarning("No Directory", "Please select a directory first.")
            return

        # Clear previous results
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.checkboxes.clear()
        self.duplicates.clear()
        self.image_hashes.clear()

        # Show progress
        self.progress_label.config(text="Scanning images...")
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.progress_bar.start()

        # Supported image extensions
        image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'}

        # Find all images and calculate hashes
        hash_to_files = defaultdict(list)
        total_images = 0

        for root, dirs, files in os.walk(self.selected_dir):
            # Skip _Trash directory if it exists
            if '_Trash' in dirs:
                dirs.remove('_Trash')

            for file in files:
                # Skip system files
                if self.should_skip_file(file):
                    continue

                if Path(file).suffix.lower() in image_extensions:
                    filepath = os.path.join(root, file)
                    total_images += 1
                    self.root.after(0, lambda t=total_images:
                                  self.progress_label.config(text=f"Scanning images... ({t} found)"))

                    file_hash = self.get_file_hash(filepath)
                    if file_hash:
                        hash_to_files[file_hash].append(filepath)

        # Find duplicates (hashes with more than one file)
        self.duplicates = {h: files for h, files in hash_to_files.items() if len(files) > 1}

        # Stop progress bar
        self.root.after(0, self.progress_bar.stop)
        self.root.after(0, lambda: self.progress_bar.pack_forget())

        # Display results
        self.root.after(0, self.display_results)

    def find_duplicates(self):
        """Start finding duplicates in a separate thread."""
        thread = threading.Thread(target=self.find_duplicates_thread, daemon=True)
        thread.start()

    def display_results(self):
        """Display duplicate groups in the UI."""
        if not self.duplicates:
            self.progress_label.config(text="No duplicates found!")
            self.stats_label.config(text="")
            self.delete_button.config(state=tk.DISABLED)
            messagebox.showinfo("Results", "No duplicate images found!")
            return

        # Calculate statistics
        total_duplicates = sum(len(files) - 1 for files in self.duplicates.values())
        duplicate_groups = len(self.duplicates)

        self.progress_label.config(text=f"Found {duplicate_groups} duplicate groups with {total_duplicates} duplicate files")
        self.delete_button.config(state=tk.NORMAL)

        # Display each duplicate group
        for group_idx, (file_hash, files) in enumerate(self.duplicates.items(), 1):
            group_frame = ttk.LabelFrame(self.scrollable_frame,
                                        text=f"Duplicate Group {group_idx} ({len(files)} files)",
                                        padding="10")
            group_frame.pack(fill=tk.X, padx=5, pady=5)

            # Sort files by modification time (keep oldest by default)
            files_with_mtime = [(f, os.path.getmtime(f)) for f in files]
            files_with_mtime.sort(key=lambda x: x[1])

            for idx, (filepath, mtime) in enumerate(files_with_mtime):
                file_frame = ttk.Frame(group_frame)
                file_frame.pack(fill=tk.X, pady=2)

                # Create checkbox (checked by default for all except the first/oldest)
                var = tk.BooleanVar(value=(idx > 0))
                self.checkboxes[filepath] = var

                cb = ttk.Checkbutton(file_frame, variable=var)
                cb.pack(side=tk.LEFT, padx=5)

                # File info
                file_size = os.path.getsize(filepath)
                file_size_mb = file_size / (1024 * 1024)

                label_text = f"{filepath} ({file_size_mb:.2f} MB)"
                if idx == 0:
                    label_text += " [OLDEST - Keep by default]"

                label = ttk.Label(file_frame, text=label_text)
                label.pack(side=tk.LEFT, padx=5)

        # Calculate potential space savings
        total_space = 0
        for files in self.duplicates.values():
            files_with_mtime = [(f, os.path.getmtime(f)) for f in files]
            files_with_mtime.sort(key=lambda x: x[1])
            for filepath, _ in files_with_mtime[1:]:  # Skip the oldest
                total_space += os.path.getsize(filepath)

        space_mb = total_space / (1024 * 1024)
        self.stats_label.config(text=f"Potential space savings: {space_mb:.2f} MB")

    def delete_duplicates(self):
        """Delete selected duplicate files."""
        files_to_delete = [path for path, var in self.checkboxes.items() if var.get()]

        if not files_to_delete:
            messagebox.showwarning("No Selection", "No files selected for deletion.")
            return

        # Confirmation dialog
        total_size = sum(os.path.getsize(f) for f in files_to_delete)
        size_mb = total_size / (1024 * 1024)

        action = "move to _Trash" if self.use_trash.get() else "permanently delete"
        message = f"Are you sure you want to {action} {len(files_to_delete)} files?\n\n"
        message += f"Total size: {size_mb:.2f} MB\n\n"
        if not self.use_trash.get():
            message += "This action cannot be undone!"

        if messagebox.askyesno("Confirm Deletion", message):
            deleted_count = 0
            failed_count = 0

            # Create trash folder if using trash option
            trash_folder = None
            if self.use_trash.get():
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                trash_folder = os.path.join(self.selected_dir, f"_Trash_{timestamp}")
                try:
                    os.makedirs(trash_folder, exist_ok=True)
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to create trash folder: {e}")
                    return

            for filepath in files_to_delete:
                try:
                    if self.use_trash.get():
                        # Move to trash folder, preserving directory structure
                        rel_path = os.path.relpath(filepath, self.selected_dir)
                        trash_path = os.path.join(trash_folder, rel_path)
                        os.makedirs(os.path.dirname(trash_path), exist_ok=True)
                        shutil.move(filepath, trash_path)
                    else:
                        # Permanently delete
                        os.remove(filepath)
                    deleted_count += 1
                except Exception as e:
                    print(f"Error deleting {filepath}: {e}")
                    failed_count += 1

            action_past = "moved to trash" if self.use_trash.get() else "deleted"
            result_message = f"Successfully {action_past} {deleted_count} files."
            if failed_count > 0:
                result_message += f"\nFailed to process {failed_count} files."
            if self.use_trash.get():
                result_message += f"\n\nFiles are in: {trash_folder}"

            messagebox.showinfo("Deletion Complete", result_message)

            # Refresh the results
            self.find_duplicates()


def main():
    root = tk.Tk()
    app = ImageDuplicateFinder(root)
    root.mainloop()


if __name__ == "__main__":
    main()
