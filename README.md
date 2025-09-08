# Concatenator

A Python tool that converts multi-chapter Google Docs into a single, navigable PDF file. Perfect for consolidating books, documentation, or any Google Doc with linked chapters into one continuous document.

## Features

- 🔗 **Automatic Chapter Discovery** - Finds all linked Google Docs within your main document
- 📚 **Smart PDF Merging** - Combines all chapters while preserving formatting
- 🔖 **Navigation Bookmarks** - Adds clickable bookmarks for each chapter
- ⚡ **Batch Processing** - Downloads multiple documents efficiently with rate limiting
- 📁 **Flexible Output** - Save to Downloads folder or any custom location

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/Concatenator.git
cd Concatenator
```

2. Install required dependency:
```bash
pip install PyPDF2
```

## Usage

### Basic Usage

```bash
python concat.py
```
By default, this will process the default document and save to `~/Downloads/complete_book.pdf`

### Custom Document

```bash
python concat.py "https://docs.google.com/document/d/YOUR_DOC_ID/edit"
```

### Custom Output Location

```bash
# Save with custom name in Downloads
python concat.py -o ~/Downloads/MyBook.pdf

# Save to Desktop
python concat.py -o ~/Desktop/MyBook.pdf

# Save to current directory
python concat.py -o ./MyBook.pdf
```

### Advanced Options

```bash
# Skip the main document (only process linked chapters)
python concat.py --no-main

# See all available options
python concat.py --help
```

## How It Works

1. **Fetches the main document** from the provided Google Docs URL
2. **Extracts all chapter links** by analyzing the document's HTML content
3. **Downloads each chapter** as a PDF using Google's export API
4. **Merges all PDFs** into a single file with bookmarks for navigation
5. **Saves to your Downloads folder** (or specified location)

## Example

Converting a book with multiple chapters:

```bash
python concat.py "https://docs.google.com/document/d/1rsaK53T3Lg5KoGwvf8ukOUvbELRtH-V0LnOIFDxBryE/edit" -o ~/Downloads/AI_Agents_Book.pdf
```

Output:
```
==================================================
Enhanced Google Doc to PDF Converter
==================================================

1. Processing main document...
  Downloading: Table of Contents... ✓

2. Extracting chapter links...
  Found: Chapter 1: Introduction
  Found: Chapter 2: Getting Started
  ...

3. Downloading 25 linked documents...
  ✓ Chapter 1: Introduction (15 pages)
  ✓ Chapter 2: Getting Started (22 pages)
  ...

==================================================
✓ Successfully created: /Users/you/Downloads/AI_Agents_Book.pdf
  Total pages: 478
  Bookmarks added: 25
==================================================
```

## Requirements

- Python 3.6+
- PyPDF2
- requests (included with Python)

## Limitations

- Only works with public Google Docs or docs you have access to
- Requires the document to have direct Google Docs links (not shortened URLs)
- HTML entities in chapter titles will appear as-is (e.g., `&hellip;` for ellipsis)

## License

MIT License - Feel free to use and modify as needed.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Author

Created with Python and ☕