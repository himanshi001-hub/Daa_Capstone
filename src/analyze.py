import sys
import os
import time

from huffman import build_header, decode, encode, frequency_table, saving_percent
from main import save_chart

if len(sys.argv) != 2:
    print("Usage: python src/analyze.py <input file>")
    raise SystemExit(1)

path = sys.argv[1]
with open(path, "rb") as f:
    raw = f.read()
text = raw.decode("utf-8")

t0 = time.perf_counter()
packed, padding, codes, root, length = encode(text)
t1 = time.perf_counter()
decoded = decode(packed, padding, root, length)
t2 = time.perf_counter()

print("=== Complexity ===")
print(f"n = characters in file      : {len(text)}")
print(f"k = unique characters       : {len(codes)}")
print("Frequency count  : O(n)")
print("Build tree       : O(k log k)  (heap operations)")
print("Generate codes   : O(k)")
print("Encode           : O(n)")
print("Decode           : O(n)  (each bit visited once)")
print("Overall time     : O(n + k log k)")
print("Extra space      : O(k) for tree and codes\n")

print("=== Timing ===")
print(f"Encode time : {(t1 - t0)*1000:.3f} ms")
print(f"Decode time : {(t2 - t1)*1000:.3f} ms")
print(f"Round-trip correct: {decoded == text}\n")


orig_bytes = len(raw)
payload_bytes = len(packed)
header = build_header(frequency_table(text), padding, length)
overhead_bytes = len(header) + 4
total_bytes = overhead_bytes + payload_bytes
code_bits = payload_bytes * 8 - padding
saved = saving_percent(orig_bytes, total_bytes)
saved_payload = saving_percent(orig_bytes, payload_bytes)

print("=== Size comparison ===")
print(f"Original          : {orig_bytes} bytes ({orig_bytes * 8} bits)")
print(f"Encoded data      : {payload_bytes} bytes ({payload_bytes * 8} bits)"
      f" = {code_bits} code bits + {padding} padding bits")
print(f"Header + length   : {overhead_bytes} bytes ({overhead_bytes * 8} bits)")
print(f"Compressed file   : {total_bytes} bytes ({total_bytes * 8} bits)")
print(f"Saved             : {saved:.2f}%")
print(f"Saved (payload only): {saved_payload:.2f}%")

png = save_chart(orig_bytes, total_bytes, "out/analyze_chart.png")
print(f"\nChart saved to {png}")
