#!/usr/bin/env python3
"""
Parse UBalt Iliad HTML into line-numbered text files.
Usage: ./parse_iliad.py <book_number>
       ./parse_iliad.py all
"""

import re
import sys
import subprocess
from html import unescape
from pathlib import Path

UBALT_URL = "https://home.ubalt.edu/ntygfit/ai_01_pursuing_fame/ai_01_tell/iliad{:02d}.htm"
SCRIPT_DIR = Path(__file__).parent

def fetch_book(book_num):
    """Download book HTML from UBalt using curl."""
    url = UBALT_URL.format(book_num)
    result = subprocess.run(
        ['curl', '-s', url],
        capture_output=True
    )
    # Decode as windows-1252 (what the HTML declares)
    return result.stdout.decode('windows-1252', errors='replace')

def parse_iliad_book(html, book_num):
    """Extract poetry lines from HTML and number them."""

    # Find the main text content (between first Mso paragraph and end table)
    # Some books use MsoPlainText, others use MsoNormal
    text_match = re.search(
        r'<p class="Mso(?:PlainText|Normal)"[^>]*>(.*?)</table>',
        html,
        re.DOTALL
    )

    if not text_match:
        print("Could not find text content", file=sys.stderr)
        return None

    content = text_match.group(1)

    # Remove the footer navigation (book links at bottom)
    content = re.sub(r'\[01\].*$', '', content, flags=re.DOTALL)

    # Split on <br> tags (various forms)
    lines = re.split(r'<br\s*/?>', content, flags=re.IGNORECASE)

    cleaned_lines = []
    for line in lines:
        # Remove HTML tags
        line = re.sub(r'<[^>]+>', '', line)
        # Decode HTML entities
        line = unescape(line)
        # Normalize whitespace (collapses all whitespace to single spaces)
        line = ' '.join(line.split())
        # Skip empty lines, navigation markers, and standalone book headers
        if (line and
            not line.startswith('[') and
            not re.match(r'^Book [IVXLC]+$', line) and
            len(line) > 1):
            # Remove any embedded line numbers at end of lines (e.g., "460" at line end)
            line = re.sub(r'\s+\d{2,3}\s*$', '', line)
            if line:  # Check again after stripping
                cleaned_lines.append(line)

    # Remove "Book XV" prefix from first line if present
    if cleaned_lines and re.match(r'^Book [IVXLC]+\s+', cleaned_lines[0]):
        cleaned_lines[0] = re.sub(r'^Book [IVXLC]+\s+', '', cleaned_lines[0])

    # Format with line numbers
    output_lines = []
    for i, line in enumerate(cleaned_lines, 1):
        output_lines.append(f"{book_num}.{i:03d}: {line}")

    return '\n'.join(output_lines)

def main():
    if len(sys.argv) < 2:
        print("Usage: ./parse_iliad.py <book_number|all>", file=sys.stderr)
        sys.exit(1)

    arg = sys.argv[1]

    if arg == 'all':
        books = range(1, 25)
    else:
        books = [int(arg)]

    for book_num in books:
        print(f"Fetching Book {book_num}...", file=sys.stderr)
        html = fetch_book(book_num)
        result = parse_iliad_book(html, book_num)

        if result:
            output_path = SCRIPT_DIR / f"iliad-{book_num:02d}.txt"
            output_path.write_text(result + '\n', encoding='utf-8')
            line_count = len(result.split('\n'))
            print(f"  Wrote {line_count} lines to {output_path.name}", file=sys.stderr)
        else:
            print(f"  Failed to parse Book {book_num}", file=sys.stderr)

if __name__ == '__main__':
    main()
