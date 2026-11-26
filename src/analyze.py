import sys, os, time
from huffman import encode, decode, build_tree, frequency_table

path = sys.argv[1]
text = open(path, encoding="utf-8").read()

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

orig = len(text.encode("utf-8"))
comp = len(packed)
print("=== Size comparison (payload only) ===")
print(f"Original : {orig} bytes")
print(f"Compressed: {comp} bytes")
print(f"Saved    : {(1 - comp/orig)*100:.2f}%")
