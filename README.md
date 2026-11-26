# Huffman File Compression (Capstone)

Compresses text files using Huffman Coding.

## Features
- Character frequency analysis
- Huffman tree construction (min-heap)
- Binary code generation
- Encoding and decoding (round-trip verified)
- Size comparison: original vs compressed
- Complexity analysis: O(n + k log k) time, O(k) space
- Web dashboard (dashboard/index.html)

## Usage
python src/main.py compress samples/sample.txt out/sample.huf
python src/main.py decompress out/sample.huf out/restored.txt
python src/analyze.py samples/sample.txt