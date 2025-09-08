#!/usr/bin/env python3
"""
Enhanced Google Docs to Single PDF Converter
Specifically designed for multi-chapter books with better chapter detection.
"""

import requests
import re
import time
from pathlib import Path
from typing import List, Tuple, Dict
import PyPDF2
from io import BytesIO
import argparse
from urllib.parse import urlparse
import json


class EnhancedDocMerger:
    def __init__(self, main_doc_url: str, output_file: str = "complete_book.pdf"):
        self.main_doc_url = main_doc_url
        self.output_file = output_file
        self.chapters = []
        
    def extract_doc_id(self, url: str) -> str:
        """Extract Google Doc ID from various URL formats."""
        patterns = [
            r'/document/d/([a-zA-Z0-9-_]+)',
            r'/document/u/\d+/d/([a-zA-Z0-9-_]+)',
            r'id=([a-zA-Z0-9-_]+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        raise ValueError(f"Could not extract document ID from URL: {url}")
    
    def get_html_content(self, doc_url: str) -> str:
        """Fetch the HTML version of the document to extract links."""
        try:
            doc_id = self.extract_doc_id(doc_url)
            
            # Try to get the published version first (better for link extraction)
            html_url = f"https://docs.google.com/document/d/{doc_id}/pub"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(html_url, headers=headers)
            
            # If published version doesn't exist, try export
            if response.status_code != 200:
                html_url = f"https://docs.google.com/document/d/{doc_id}/export?format=html"
                response = requests.get(html_url, headers=headers)
            
            response.raise_for_status()
            return response.text
            
        except Exception as e:
            print(f"Error fetching HTML content: {e}")
            return ""
    
    def extract_chapter_info(self) -> List[Dict]:
        """
        Extract chapter information including titles and URLs.
        Returns list of dicts with 'title', 'url', and 'type' keys.
        """
        print(f"Analyzing document structure...")
        
        html_content = self.get_html_content(self.main_doc_url)
        
        if not html_content:
            return []
        
        chapters = []
        
        # Pattern to find links with their surrounding text
        link_pattern = r'<a[^>]*href="([^"]*docs\.google\.com/document[^"]*)"[^>]*>([^<]*)</a>'
        
        matches = re.findall(link_pattern, html_content, re.IGNORECASE)
        
        # Also look for chapter indicators in text
        chapter_pattern = r'(Chapter\s+\d+[^<]*)|Part\s+(One|Two|Three|Four|[IVX]+)'
        
        for i, (url, link_text) in enumerate(matches, 1):
            # Clean the URL
            url = url.replace('&amp;', '&')
            
            # Determine chapter title
            if 'Chapter' in link_text or 'Part' in link_text or 'Appendix' in link_text:
                title = link_text.strip()
            else:
                title = f"Section {i}: {link_text.strip()[:50]}"
            
            chapters.append({
                'title': title,
                'url': url,
                'type': 'chapter' if 'Chapter' in title else 'section'
            })
            
            print(f"  Found: {title}")
        
        return chapters
    
    def download_as_pdf(self, url: str, title: str) -> bytes:
        """Download a Google Doc as PDF with retry logic."""
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                doc_id = self.extract_doc_id(url)
                pdf_url = f"https://docs.google.com/document/d/{doc_id}/export?format=pdf"
                
                print(f"  Downloading: {title}...", end='')
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                response = requests.get(pdf_url, headers=headers, timeout=30)
                response.raise_for_status()
                
                print(" ✓")
                return response.content
                
            except requests.exceptions.Timeout:
                print(f" (timeout, retry {attempt + 1}/{max_retries})")
                time.sleep(2)
            except Exception as e:
                print(f" ✗ Error: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)
                else:
                    return None
        
        return None
    
    def add_bookmark(self, pdf_writer: PyPDF2.PdfWriter, title: str, page_num: int):
        """Add a bookmark to the PDF for navigation."""
        pdf_writer.add_outline_item(title, page_num)
    
    def merge_pdfs_with_bookmarks(self, pdf_data: List[Tuple[str, bytes]]) -> None:
        """Merge PDFs and add bookmarks for each chapter."""
        print(f"\nMerging {len(pdf_data)} documents...")
        
        pdf_writer = PyPDF2.PdfWriter()
        current_page = 0
        
        for title, pdf_content in pdf_data:
            if pdf_content:
                try:
                    pdf_reader = PyPDF2.PdfReader(BytesIO(pdf_content))
                    
                    # Add bookmark for this section
                    self.add_bookmark(pdf_writer, title, current_page)
                    
                    # Add all pages
                    for page in pdf_reader.pages:
                        pdf_writer.add_page(page)
                    
                    num_pages = len(pdf_reader.pages)
                    print(f"  ✓ {title} ({num_pages} pages)")
                    current_page += num_pages
                    
                except Exception as e:
                    print(f"  ✗ Error processing {title}: {e}")
        
        # Add metadata
        pdf_writer.add_metadata({
            '/Title': 'Complete Book',
            '/Author': 'Merged Document',
            '/Subject': 'Consolidated chapters from Google Docs',
            '/Creator': 'Enhanced Doc Merger'
        })
        
        # Write the final PDF
        with open(self.output_file, 'wb') as output:
            pdf_writer.write(output)
        
        print(f"\n{'='*50}")
        print(f"✓ Successfully created: {self.output_file}")
        print(f"  Total pages: {len(pdf_writer.pages)}")
        print(f"  Bookmarks added: {len(pdf_data)}")
        print(f"{'='*50}")
    
    def process(self, include_main: bool = True):
        """Main processing function."""
        print("="*50)
        print("Enhanced Google Doc to PDF Converter")
        print("="*50)
        
        pdf_data = []
        
        # Download main document if requested
        if include_main:
            print("\n1. Processing main document...")
            main_pdf = self.download_as_pdf(self.main_doc_url, "Table of Contents")
            if main_pdf:
                pdf_data.append(("Table of Contents", main_pdf))
        
        # Extract and download chapters
        print("\n2. Extracting chapter links...")
        chapters = self.extract_chapter_info()
        
        if chapters:
            print(f"\n3. Downloading {len(chapters)} linked documents...")
            for chapter in chapters:
                pdf_content = self.download_as_pdf(chapter['url'], chapter['title'])
                if pdf_content:
                    pdf_data.append((chapter['title'], pdf_content))
                
                # Rate limiting
                time.sleep(0.5)
        else:
            print("  No chapter links found in the document.")
        
        # Merge all PDFs
        if pdf_data:
            self.merge_pdfs_with_bookmarks(pdf_data)
        else:
            print("\n✗ No PDFs were successfully downloaded.")
        
        return len(pdf_data)


def main():
    parser = argparse.ArgumentParser(
        description='Convert a Google Doc with linked chapters into a single PDF with bookmarks',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                                    # Use default URL
  %(prog)s https://docs.google.com/...       # Custom URL
  %(prog)s -o mybook.pdf                     # Custom output name
  %(prog)s --no-main https://docs.google.com/...  # Skip main document
        """
    )
    
    parser.add_argument(
        'url',
        nargs='?',
        default='https://docs.google.com/document/u/0/d/1rsaK53T3Lg5KoGwvf8ukOUvbELRtH-V0LnOIFDxBryE/mobilebasic?pli=1',
        help='URL of the main Google Doc'
    )
    parser.add_argument(
        '-o', '--output',
        default='~/Downloads/complete_book.pdf',
        help='Output PDF filename (default: ~/Downloads/complete_book.pdf)'
    )
    parser.add_argument(
        '--no-main',
        action='store_true',
        help='Skip the main document, only process linked chapters'
    )
    
    args = parser.parse_args()
    
    # Expand the ~ in the output path to the actual home directory
    import os
    output_path = os.path.expanduser(args.output)
    
    merger = EnhancedDocMerger(args.url, output_path)
    num_docs = merger.process(include_main=not args.no_main)
    
    if num_docs > 0:
        print(f"\n📚 Your book is ready: {output_path}")
        print("   Open it in any PDF reader to see the bookmarks for easy navigation!")


if __name__ == "__main__":
    main()