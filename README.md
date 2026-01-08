# Image Duplicate Finder

A Python application with a tkinter GUI to find and delete duplicate images using hash-based comparison.

## Features

- 🔍 **Smart Detection**: Uses SHA256 hashing to accurately identify duplicate images
- 🖼️ **Multiple Formats**: Supports JPG, JPEG, PNG, GIF, BMP, TIFF, and WebP
- 🎯 **Safe Deletion**: By default, keeps the oldest version of each duplicate
- 🗑️ **Trash Mode**: Moves duplicates to a `_Trash` folder instead of permanent deletion (enabled by default)
- 🍎 **macOS Optimized**: Automatically skips system files like `.DS_Store` and hidden files
- 💾 **Space Savings**: Shows how much disk space you can reclaim
- 🖥️ **User-Friendly GUI**: Simple and intuitive tkinter interface
- 📊 **Detailed Results**: Groups duplicates and shows file sizes and paths

## Requirements

- Python 3.8 or higher
- tkinter (usually included with Python)
- Pillow (PIL)

## Installation

### macOS

1. **Install Python** (if not already installed):
   ```bash
   brew install python3
   ```

2. **Clone or download this repository**:
   ```bash
   git clone https://github.com/onionrings29/hashchecker.git
   cd hashchecker
   ```

3. **Install dependencies**:
   ```bash
   pip3 install -r requirements.txt
   ```

## Usage

1. **Run the application**:
   ```bash
   python3 image_duplicate_finder.py
   ```

2. **Find duplicates**:
   - Click "Browse..." to select the directory containing your images
   - Click "Find Duplicates" to scan for duplicate images
   - The app will display groups of duplicate images

3. **Delete duplicates**:
   - By default, the oldest copy of each duplicate is kept (unchecked)
   - Newer duplicates are selected for deletion (checked)
   - You can manually check/uncheck files to customize which ones to delete
   - Choose whether to move files to `_Trash` folder (safer) or permanently delete
   - Click "Delete Selected Duplicates" to remove the selected files
   - Confirm the deletion when prompted

## How It Works

The application works by:

1. **Scanning**: Recursively scans the selected directory for image files
2. **Hashing**: Calculates a SHA256 hash for each image file
3. **Grouping**: Groups images with identical hashes together
4. **Displaying**: Shows duplicate groups with file details
5. **Deleting**: Safely removes selected duplicate files

## Safety Features

- **Trash Mode**: Moves files to a timestamped `_Trash` folder instead of permanent deletion
- **Oldest File Protection**: The oldest copy in each duplicate group is kept by default
- **System File Filtering**: Automatically skips macOS system files (`.DS_Store`, etc.)
- **Confirmation Dialog**: Asks for confirmation before deleting files
- **File Information**: Shows file size and path for each duplicate
- **Manual Selection**: You can choose exactly which files to delete
- **Recoverable**: When using trash mode, files can be easily restored from the `_Trash` folder

## Tips

- **Backup First**: Always backup your images before running bulk deletions
- **Review Carefully**: Check the file paths to ensure you're deleting the right copies
- **Start Small**: Test on a small directory first to understand how it works
- **Keep Originals**: The app keeps the oldest file by default, which is usually the original

## Troubleshooting

### On macOS: "Python is not installed as a framework"

If you get this error when running tkinter, you may need to install Python using the official installer from [python.org](https://www.python.org/downloads/) instead of Homebrew.

Alternatively, create an alias:
```bash
alias python3='python3 -m tkinter'
```

### Permission Errors

If you get permission errors when deleting files:
- Make sure you have write permissions for the directory
- Try running with appropriate permissions
- Check that files are not open in other applications

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
