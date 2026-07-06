# -*- coding: utf-8 -*-
"""Làm sạch dataset YOLO: loại các lớp có quá ít mẫu train (không thể học được),
đánh lại ID lớp và sinh data.yaml mới.

Ảnh chứa biển bị loại vẫn được giữ lại (bbox của lớp đó bị xóa) — chúng trở thành
mẫu nền, dạy model bỏ qua các biển không còn trong danh sách nhận diện.

Cách dùng:
    .venv\\Scripts\\python.exe scripts\\prepare_dataset.py [--min-train 5]
"""

import argparse
import shutil
import sys
from collections import Counter
from pathlib import Path

import yaml

sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
SPLITS = ["train", "valid", "test"]


def count_train_instances(data_dir: Path) -> Counter:
    counter = Counter()
    for txt in (data_dir / "train" / "labels").glob("*.txt"):
        for line in txt.read_text().splitlines():
            parts = line.split()
            if parts:
                counter[int(parts[0])] += 1
    return counter


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=str(ROOT / "data" / "vn-traffic-signs"))
    parser.add_argument("--out", default=str(ROOT / "data" / "vn-traffic-signs-clean"))
    parser.add_argument("--min-train", type=int, default=5,
                        help="Loại lớp có ít hơn số mẫu train này (mặc định: 5)")
    args = parser.parse_args()

    data_dir, out_dir = Path(args.data), Path(args.out)
    with open(data_dir / "data.yaml", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    names = cfg["names"] if isinstance(cfg["names"], list) else [cfg["names"][k] for k in sorted(cfg["names"])]

    counts = count_train_instances(data_dir)
    dropped = [i for i in range(len(names)) if counts[i] < args.min_train]
    kept = [i for i in range(len(names)) if i not in dropped]
    id_map = {old: new for new, old in enumerate(kept)}

    print(f"Tổng lớp: {len(names)} | Giữ: {len(kept)} | Loại: {len(dropped)} "
          f"(ít hơn {args.min_train} mẫu train)")
    for i in dropped:
        print(f"   - loại {names[i]}: {counts[i]} mẫu")

    if not dropped:
        print("Không có lớp nào cần loại — dùng dataset gốc là được.")
        sys.exit(0)

    removed_boxes = 0
    for split in SPLITS:
        src_img, src_lbl = data_dir / split / "images", data_dir / split / "labels"
        dst_img, dst_lbl = out_dir / split / "images", out_dir / split / "labels"
        if not src_img.exists():
            continue
        dst_img.mkdir(parents=True, exist_ok=True)
        dst_lbl.mkdir(parents=True, exist_ok=True)
        for img in src_img.glob("*.*"):
            shutil.copy2(img, dst_img / img.name)
        for txt in src_lbl.glob("*.txt"):
            new_lines = []
            for line in txt.read_text().splitlines():
                parts = line.split()
                if not parts:
                    continue
                cls = int(parts[0])
                if cls in id_map:
                    new_lines.append(" ".join([str(id_map[cls])] + parts[1:]))
                else:
                    removed_boxes += 1
            (dst_lbl / txt.name).write_text("\n".join(new_lines) + ("\n" if new_lines else ""))

    new_names = [names[i] for i in kept]
    new_cfg = {
        "train": "../train/images",
        "val": "../valid/images",
        "test": "../test/images",
        "nc": len(new_names),
        "names": new_names,
    }
    with open(out_dir / "data.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(new_cfg, f, allow_unicode=True, sort_keys=False)

    print(f"\nĐã xóa {removed_boxes} bbox của các lớp bị loại.")
    print(f"Dataset sạch: {out_dir} ({len(new_names)} lớp)")
    print("Kiểm tra lại: .venv\\Scripts\\python.exe scripts\\check_dataset.py --data " + str(out_dir))


if __name__ == "__main__":
    main()
