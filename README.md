# Huffman File Compression (Capstone)

Compresses text files using Huffman Coding.

## Features
- Character frequency analysis
- Huffman tree construction (min-heap)
- Binary code generation
- Encoding and decoding (round-trip verified)
- Compact binary frequency header (varints + UTF-8) so files actually shrink
- Size comparison: exact file bytes/bits (header included, CRLF and UTF-8 preserved)
- Original vs compressed size graph in the dashboard (canvas bar chart)
- Complexity analysis: O(n + k log k) time, O(k) space
- Web dashboard (dashboard/index.html)

## Usage
python src/main.py compress samples/sample.txt out/sample.huf
python src/main.py decompress out/sample.huf out/restored.txt
python src/analyze.py samples/sample.txt
