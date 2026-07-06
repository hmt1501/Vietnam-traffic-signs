# -*- coding: utf-8 -*-
"""Kiểm tra chất lượng dataset YOLO: thống kê số ảnh/nhãn từng lớp,
cảnh báo lớp quá ít mẫu, và vẽ ảnh mẫu có bounding box để soát nhãn.

Cách dùng:
    .venv\\Scripts\\python.exe scripts\\check_dataset.py [--data data/vn-traffic-signs] [--samples 12]
"""

import argparse
import random
import sys
from collections import Counter
from pathlib import Path

import cv2
import yaml

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
from sign_names import get_sign_name  # noqa: E402

MIN_INSTANCES_WARN = 20  # lớp có ít hơn số này sẽ bị cảnh báo


def load_yaml(data_dir: Path) -> dict:
    yaml_path = data_dir / "data.yaml"
    if not yaml_path.exists():
        sys.exit(f"Không thấy {yaml_path}. Hãy chạy scripts/download_dataset.py trước.")
    with open(yaml_path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def count_labels(data_dir: Path, split: str) -> Counter:
    counter = Counter()
    label_dir = data_dir / split / "labels"
    if not label_dir.exists():
        return counter
    for txt in label_dir.glob("*.txt"):
        for line in txt.read_text().splitlines():
            parts = line.split()
            if parts:
                counter[int(parts[0])] += 1
    return counter


def draw_samples(data_dir: Path, names: list, n: int, out_dir: Path):
    """Vẽ n ảnh train ngẫu nhiên kèm bbox để soát chất lượng nhãn."""
    img_dir = data_dir / "train" / "images"
    label_dir = data_dir / "train" / "labels"
    images = sorted(img_dir.glob("*.*"))
    if not images:
        print("Không có ảnh train để vẽ mẫu.")
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    random.seed(42)
    for img_path in random.sample(images, min(n, len(images))):
        img = cv2.imread(str(img_path))
        if img is None:
            continue
        h, w = img.shape[:2]
        txt = label_dir / (img_path.stem + ".txt")
        if txt.exists():
            for line in txt.read_text().splitlines():
                parts = line.split()
                if len(parts) < 5:
                    continue
                cls, cx, cy, bw, bh = int(parts[0]), *map(float, parts[1:5])
                x1, y1 = int((cx - bw / 2) * w), int((cy - bh / 2) * h)
                x2, y2 = int((cx + bw / 2) * w), int((cy + bh / 2) * h)
                cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
                label = names[cls] if cls < len(names) else str(cls)
                cv2.putText(img, label, (x1, max(y1 - 5, 12)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        cv2.imwrite(str(out_dir / img_path.name), img)
    print(f"Đã lưu ảnh mẫu có bbox vào: {out_dir}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=str(ROOT / "data" / "vn-traffic-signs"))
    parser.add_argument("--samples", type=int, default=12)
    args = parser.parse_args()

    data_dir = Path(args.data)
    cfg = load_yaml(data_dir)
    names = cfg["names"] if isinstance(cfg["names"], list) else [cfg["names"][k] for k in sorted(cfg["names"])]

    print(f"Dataset: {data_dir}")
    print(f"Số lớp: {len(names)}\n")

    splits = ["train", "valid", "test"]
    counts = {s: count_labels(data_dir, s) for s in splits}
    img_counts = {s: len(list((data_dir / s / "images").glob("*.*")))
                  if (data_dir / s / "images").exists() else 0 for s in splits}

    print(f"{'Split':<8}{'Ảnh':>8}{'Nhãn':>8}")
    for s in splits:
        print(f"{s:<8}{img_counts[s]:>8}{sum(counts[s].values()):>8}")

    print(f"\n{'ID':>4}  {'Lớp':<28}{'Tên tiếng Việt':<45}{'train':>6}{'valid':>6}{'test':>6}")
    warnings = []
    for i, name in enumerate(names):
        tr, va, te = counts["train"][i], counts["valid"][i], counts["test"][i]
        vn = get_sign_name(name)
        print(f"{i:>4}  {name:<28}{vn:<45}{tr:>6}{va:>6}{te:>6}")
        if tr < MIN_INSTANCES_WARN:
            warnings.append((name, tr))

    if warnings:
        print(f"\n⚠ {len(warnings)} lớp có ít hơn {MIN_INSTANCES_WARN} mẫu train (dễ nhận diện kém):")
        for name, c in warnings:
            print(f"   - {name}: {c} mẫu")

    unmapped = [n for n in names if get_sign_name(n) == n]
    if unmapped:
        print(f"\n⚠ {len(unmapped)} lớp chưa có tên tiếng Việt trong app/sign_names.py:")
        for n in unmapped:
            print(f"   - {n}")

    draw_samples(data_dir, names, args.samples, data_dir / "_samples")


if __name__ == "__main__":
    main()
