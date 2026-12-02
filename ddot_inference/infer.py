"""Read US plate numbers from already-cropped plate images."""

import argparse
import json
from pathlib import Path
import sys

import torch
from PIL import Image


HERE = Path(__file__).resolve().parent
WEIGHTS = HERE / "parseq-tiny-ddot-75.5.pt"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}
sys.path.insert(0, str(HERE.parent))

from ocr_runtime import Recognizer as PARSeqRecognizer


class Recognizer(PARSeqRecognizer):
    """Load the DDOT checkpoint once and reuse it for cropped plate images."""

    def __init__(self, weights=WEIGHTS, device="cpu"):
        super().__init__(weights, device)

    def predict(self, images, batch_size=16):
        if batch_size < 1:
            raise ValueError("batch size must be positive")
        return [
            {"raw": result["raw"], "plate": result["text"]}
            for result in super().predict(images, batch_size)
        ]


def image_paths(inputs):
    for path in inputs:
        if path.is_file():
            yield path
        elif path.is_dir():
            yield from sorted(
                entry for entry in path.rglob("*")
                if entry.is_file() and entry.suffix.lower() in IMAGE_EXTENSIONS
            )
        else:
            raise FileNotFoundError(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("images", nargs="+", type=Path, help="Plate crops or folders of plate crops")
    parser.add_argument("--weights", type=Path, default=WEIGHTS, help="Optional PARSeq-Tiny checkpoint")
    parser.add_argument("--device", choices=("cpu", "mps", "cuda"), default="cpu")
    parser.add_argument("--batch-size", type=int, default=16)
    args = parser.parse_args()

    if args.batch_size < 1:
        parser.error("--batch-size must be positive")
    if args.device == "mps" and not torch.backends.mps.is_available():
        parser.error("MPS is unavailable; use --device cpu")
    if args.device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA is unavailable; use --device cpu")

    try:
        paths = list(image_paths(args.images))
        if not paths:
            parser.error("no images found")
        reader = Recognizer(args.weights, args.device)
        for start in range(0, len(paths), args.batch_size):
            block = paths[start:start + args.batch_size]
            images = []
            for path in block:
                with Image.open(path) as image:
                    images.append(image.convert("RGB"))
            for path, result in zip(block, reader.predict(images, args.batch_size)):
                print(json.dumps({"image": str(path), **result}, ensure_ascii=False))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
