import sys
import os
from huffman import compress_file, decompress_file, saving_percent

USAGE = (
    "\nmain.py - run from terminal:\n"
    "  python src/main.py compress   samples/sample.txt  out/sample.huf\n"
    "  python src/main.py decompress out/sample.huf      out/restored.txt\n"
)


def save_chart(orig, comp, png_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    saved = saving_percent(orig, comp)
    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(["Original", "Compressed"], [orig, comp],
                  color=["#4C72B0", "#55A868"])
    for bar, val in zip(bars, [orig, comp]):
        ax.text(bar.get_x() + bar.get_width() / 2, val,
                f"{val} B", ha="center", va="bottom")
    ax.set_ylabel("Size (bytes)")
    ax.set_title(f"Huffman result: {saved:.2f}% saved")
    fig.tight_layout()
    os.makedirs(os.path.dirname(png_path) or ".", exist_ok=True)
    fig.savefig(png_path, dpi=120)
    plt.close(fig)
    return png_path


def main():
    if len(sys.argv) != 4:
        print(USAGE)
        return

    cmd, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)

    if cmd == "compress":
        orig, comp = compress_file(src, dst)
        ratio = saving_percent(orig, comp)
        print(f"Original  : {orig} bytes ({orig * 8} bits)")
        print(f"Compressed: {comp} bytes ({comp * 8} bits)")
        print(f"Space saved: {ratio:.2f}%")

        # Cross-check against the real file on disk.
        disk = os.path.getsize(dst)
        print(f"On-disk check: {disk} bytes "
              f"({'matches' if disk == comp else 'MISMATCH'})")

        png = save_chart(orig, comp, "out/result_chart.png")
        print(f"Chart saved to {png}")
    elif cmd == "decompress":
        decompress_file(src, dst)
        print(f"Restored to {dst}")
    else:
        print("Unknown command. Use compress or decompress.")


if __name__ == "__main__":
    main()
