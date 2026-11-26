import heapq
from collections import Counter


class Node:
    def __init__(self, char, freq, left=None, right=None):
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right

    def __lt__(self, other):
        return self.freq < other.freq


def frequency_table(text):
    return Counter(text)


def build_tree(freq):
    heap = [Node(ch, f) for ch, f in freq.items()]
    heapq.heapify(heap)

    if len(heap) == 1:
        only = heapq.heappop(heap)
        return Node(None, only.freq, left=only)

    while len(heap) > 1:
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        heapq.heappush(heap, Node(None, a.freq + b.freq, a, b))
    return heap[0]


def build_codes(root):
    codes = {}

    def walk(node, path):
        if node is None:
            return
        if node.char is not None:
            codes[node.char] = path or "0"
            return
        walk(node.left, path + "0")
        walk(node.right, path + "1")

    walk(root, "")
    return codes


def encode(text):
    freq = frequency_table(text)
    root = build_tree(freq)
    codes = build_codes(root)

    bitstring = "".join(codes[ch] for ch in text)
    padding = (8 - len(bitstring) % 8) % 8
    bitstring += "0" * padding

    packed = bytearray(
        int(bitstring[i:i + 8], 2) for i in range(0, len(bitstring), 8)
    )
    return bytes(packed), padding, codes, root, len(text)


def decode(packed, padding, root, length):
    bits = "".join(f"{byte:08b}" for byte in packed)
    if padding:
        bits = bits[:-padding]

    if root.char is not None or (root.left and root.left.char is not None
                                 and root.right is None):
        ch = root.left.char if root.char is None else root.char
        return ch * length

    out = []
    node = root
    for bit in bits:
        node = node.left if bit == "0" else node.right
        if node.char is not None:
            out.append(node.char)
            node = root
            if len(out) == length:
                break
    return "".join(out)


import json
import struct


def compress_file(in_path, out_path):
    with open(in_path, "r", encoding="utf-8") as f:
        text = f.read()

    packed, padding, codes, root, length = encode(text)
    freq = {ch: n for ch, n in frequency_table(text).items()}

    header = json.dumps({
        "freq": {str(k): v for k, v in freq.items()},
        "padding": padding,
        "length": length,
    }).encode("utf-8")

    with open(out_path, "wb") as f:
        f.write(struct.pack(">I", len(header)))
        f.write(header)
        f.write(packed)
    return len(text.encode("utf-8")), len(header) + len(packed) + 4


def decompress_file(in_path, out_path):
    with open(in_path, "rb") as f:
        hlen = struct.unpack(">I", f.read(4))[0]
        meta = json.loads(f.read(hlen).decode("utf-8"))
        packed = f.read()

    freq = {k: v for k, v in meta["freq"].items()}
    freq = {ch: n for ch, n in freq.items()}
    root = build_tree(freq)
    text = decode(packed, meta["padding"], root, meta["length"])

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    return text
