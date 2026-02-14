# iliad-lookup

CLI tools for reading Homer's Iliad (Fagles translation).

A parser fetches Robert Fagles' Iliad translation from the University of
Baltimore's public HTML pages, cleans the markup, and produces line-numbered
text files. A lookup tool then lets you retrieve lines by book and line number
or search across all 24 books from the command line.

## Requirements

- Python 3
- curl

## Quick start

```bash
# Generate all 24 book files
./parse_iliad.py all

# Or generate a single book
./parse_iliad.py 18
```

This creates files like `iliad-01.txt` through `iliad-24.txt` in the same
directory. Each line is numbered in the format `18.024: text here`.

## Usage

```bash
# Look up a single line
./iliad-lookup 1 1

# Look up a range of lines
./iliad-lookup 18 478-608

# Show a line with surrounding context
./iliad-lookup 22 395 -c 10

# Search for a word or phrase across all books
./iliad-lookup --search "rage"
```

## How it works

`parse_iliad.py` uses curl to download each book's HTML page from UBalt,
strips the markup, decodes HTML entities, and writes clean line-numbered text
to local files. The HTML uses Windows-1252 encoding, which the parser handles.

`iliad-lookup` reads those local text files. It parses the `book.line: text`
format and supports single-line lookup, ranges, context windows, and
regex-capable search across all 24 books.

## Copyright note

The text files produced by the parser contain Robert Fagles' copyrighted
translation of the Iliad (1990, Penguin). They are generated locally on your
machine for personal use and are not distributed with this repository.

## Credit

Built during a reading group seminar on the Great Books.

Co-Authored-By: Claude Opus 4.6 <noreply@anthropic.com>

## License

MIT
