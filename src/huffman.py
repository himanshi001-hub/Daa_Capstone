import heapq
import json
import struct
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


def _write_varint(value, out):
    while value >= 0x80:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    out.append(value)


def _read_varint(data, pos):
    value = 0
    shift = 0
    while True:
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return value, pos
        shift += 7


def build_header(freq, padding, length):
    """Compact binary metadata block stored at the front of every .huf file.

    Layout: b"H1" | varint(length) | padding byte | varint(symbol count) |
    for each symbol: varint(count) | byte length | UTF-8 bytes of symbol.

    Unlike JSON this stores no quotes, keys or separators, so the header is
    small enough that the compressed file is genuinely smaller than the input.
    """
    out = bytearray(b"H1")
    _write_varint(length, out)
    out.append(padding)
    _write_varint(len(freq), out)
    for ch, n in freq.items():
        encoded = ch.encode("utf-8")
        _write_varint(n, out)
        out.append(len(encoded))
        out.extend(encoded)
    return bytes(out)


def parse_header(header):
    """Decode a compact header; legacy JSON headers are accepted as well."""
    if header[:2] != b"H1":
        meta = json.loads(header.decode("utf-8"))
        return meta["freq"], meta["padding"], meta["length"]

    pos = 2
    length, pos = _read_varint(header, pos)
    padding = header[pos]
    pos += 1
    count, pos = _read_varint(header, pos)
    freq = {}
    for _ in range(count):
        n, pos = _read_varint(header, pos)
        size = header[pos]
        pos += 1
        ch = header[pos:pos + size].decode("utf-8")
        pos += size
        freq[ch] = n
    return freq, padding, length


def build_tree(freq):
    heap = [Node(ch, f) for ch, f in freq.items()]
    heapq.heapify(heap)

    if not heap:
        return Node(None, 0)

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
    if length == 0:
        return ""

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


def compute_sizes(in_path, out_path):
    """Return (original_bytes, compressed_bytes) for a finished .huf file.

    Original  = size of the source file on disk (bytes).
    Compressed = size of the .huf file on disk (bytes), including the
                 4-byte header length, compact header, and packed data.
    """
    import os
    return os.path.getsize(in_path), os.path.getsize(out_path)


def saving_percent(orig, comp):
    """Single formula used everywhere: percentage of space saved."""
    return (1 - comp / orig) * 100 if orig else 0.0


def compress_file(in_path, out_path):
    with open(in_path, "rb") as f:
        raw = f.read()
    text = raw.decode("utf-8")

    packed, padding, codes, root, length = encode(text)
    freq = frequency_table(text)
    header = build_header(freq, padding, length)

    with open(out_path, "wb") as f:
        f.write(struct.pack(">I", len(header)))
        f.write(header)
        f.write(packed)

    original_size = len(raw)
    compressed_size = 4 + len(header) + len(packed)
    return original_size, compressed_size


def decompress_file(in_path, out_path):
    with open(in_path, "rb") as f:
        hlen = struct.unpack(">I", f.read(4))[0]
        meta = f.read(hlen)
        packed = f.read()

    freq, padding, length = parse_header(meta)
    root = build_tree(freq)
    text = decode(packed, padding, root, length)

    with open(out_path, "wb") as f:
        f.write(text.encode("utf-8"))
    return text
