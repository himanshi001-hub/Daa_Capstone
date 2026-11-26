import sys
import os
from huffman import compress_file, decompress_file

USAGE = (
    "\nmain.py - run from terminal:\n"
    "  python src/main.py compress   samples/sample.txt  out/sample.huf\n"
    "  python src/main.py decompress out/sample.huf      out/restored.txt\n"
)


def main():
    if len(sys.argv) != 4:
        print(USAGE)
        return

    cmd, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)

    if cmd == "compress":
        orig, comp = compress_file(src, dst)
        ratio = (1 - comp / orig) * 100 if orig else 0
        print(f"Original : {orig} bytes")
        print(f"Compressed: {comp} bytes")
        print(f"Space saved: {ratio:.2f}%")
    elif cmd == "decompress":
        decompress_file(src, dst)
        print(f"Restored to {dst}")
    else:
        print("Unknown command. Use compress or decompress.")


if __name__ == "__main__":
    main()
