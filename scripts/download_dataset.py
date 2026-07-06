# -*- coding: utf-8 -*-
"""Tải dataset biển báo giao thông Việt Nam từ Roboflow Universe về data/.

Cách dùng:
    1. Tạo tài khoản miễn phí tại https://roboflow.com
    2. Lấy API key: https://app.roboflow.com/settings/api
    3. Chạy:
        .venv\\Scripts\\python.exe scripts\\download_dataset.py --api-key YOUR_KEY
       hoặc đặt biến môi trường ROBOFLOW_API_KEY rồi chạy không cần tham số.

Dataset mặc định: vietnam-traffic-sign-detection (~4.200 ảnh, 58 lớp)
https://universe.roboflow.com/vietnam-traffic-sign-detection/vietnam-traffic-sign-detection-2i2j8
"""

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_WORKSPACE = "vietnam-traffic-sign-detection"
DEFAULT_PROJECT = "vietnam-traffic-sign-detection-2i2j8"


def main():
    parser = argparse.ArgumentParser(description="Tải dataset từ Roboflow Universe")
    parser.add_argument("--api-key", default=os.environ.get("ROBOFLOW_API_KEY"),
                        help="Roboflow API key (hoặc đặt env ROBOFLOW_API_KEY)")
    parser.add_argument("--workspace", default=DEFAULT_WORKSPACE)
    parser.add_argument("--project", default=DEFAULT_PROJECT)
    parser.add_argument("--version", type=int, default=None,
                        help="Số version của dataset (mặc định: bản mới nhất)")
    parser.add_argument("--out", default=str(ROOT / "data" / "vn-traffic-signs"),
                        help="Thư mục lưu dataset")
    args = parser.parse_args()

    if not args.api_key:
        sys.exit("Thiếu API key. Lấy key miễn phí tại https://app.roboflow.com/settings/api "
                 "rồi chạy với --api-key hoặc đặt env ROBOFLOW_API_KEY.")

    from roboflow import Roboflow

    rf = Roboflow(api_key=args.api_key)
    project = rf.workspace(args.workspace).project(args.project)

    if args.version is None:
        versions = project.versions()
        if not versions:
            sys.exit("Project không có version nào được generate.")
        version = versions[0]  # bản mới nhất
        print(f"Dùng version mới nhất: {version.version}")
    else:
        version = project.version(args.version)

    dataset = version.download("yolov8", location=args.out, overwrite=True)
    print(f"\nĐã tải dataset về: {dataset.location}")
    print("Kiểm tra dataset bằng: .venv\\Scripts\\python.exe scripts\\check_dataset.py")


if __name__ == "__main__":
    main()
