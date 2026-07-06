# -*- coding: utf-8 -*-
"""Web app nhận diện biển báo giao thông Việt Nam bằng YOLO.

Chạy:  .venv\\Scripts\\streamlit.exe run app\\app.py
"""

import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image
from ultralytics import YOLO

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sign_names import get_sign_name  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT / "models"

st.set_page_config(page_title="Nhận diện biển báo giao thông VN", page_icon="🚦", layout="wide")


# ---------------------------------------------------------------- model
@st.cache_resource
def load_model(model_path: str) -> YOLO:
    return YOLO(model_path)


def list_models() -> list[str]:
    """Các file .pt trong models/ — best.pt (từ Colab) đứng đầu nếu có."""
    pts = sorted(MODELS_DIR.glob("*.pt"), key=lambda p: (p.name != "best.pt", p.name))
    return [str(p) for p in pts]


def detect(model: YOLO, img_bgr: np.ndarray, conf: float):
    """Chạy detect trên 1 ảnh BGR. Trả về (ảnh BGR đã vẽ bbox, DataFrame kết quả)."""
    result = model.predict(img_bgr, conf=conf, verbose=False)[0]
    annotated = result.plot()  # BGR, bbox + label
    rows = []
    for box in result.boxes:
        cls_name = result.names[int(box.cls)]
        rows.append({
            "Mã lớp": cls_name,
            "Tên biển báo": get_sign_name(cls_name),
            "Độ tin cậy": f"{float(box.conf):.0%}",
        })
    return annotated, pd.DataFrame(rows)


def show_detection(model: YOLO, img_bgr: np.ndarray, conf: float):
    """Detect + hiển thị ảnh kết quả và bảng biển báo."""
    annotated, df = detect(model, img_bgr, conf)
    col1, col2 = st.columns([3, 2])
    with col1:
        st.image(cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB), width="stretch")
    with col2:
        if df.empty:
            st.info("Không phát hiện biển báo nào. Thử giảm ngưỡng tin cậy ở thanh bên.")
        else:
            st.success(f"Phát hiện **{len(df)}** biển báo:")
            st.dataframe(df, hide_index=True, width="stretch")


# ---------------------------------------------------------------- sidebar
st.sidebar.title("⚙️ Cài đặt")

models = list_models()
if not models:
    st.sidebar.error(
        "Chưa có model trong thư mục `models/`.\n\n"
        "Train trên Colab bằng `notebooks/train_colab.ipynb` rồi đặt `best.pt` vào `models/`."
    )
    st.title("🚦 Nhận diện biển báo giao thông Việt Nam")
    st.warning("⬅ Chưa có model. Xem hướng dẫn ở thanh bên.")
    st.stop()

model_path = st.sidebar.selectbox("Model", models, format_func=lambda p: Path(p).name)
conf = st.sidebar.slider("Ngưỡng tin cậy (confidence)", 0.05, 0.95, 0.40, 0.05)
model = load_model(model_path)

n_classes = len(model.names)
st.sidebar.caption(f"Model nhận diện **{n_classes} lớp** biển báo.")
with st.sidebar.expander("Danh sách lớp"):
    for i, name in model.names.items():
        st.write(f"`{name}` — {get_sign_name(name)}")

# ---------------------------------------------------------------- main
st.title("🚦 Nhận diện biển báo giao thông Việt Nam")

tab_img, tab_video, tab_cam = st.tabs(["🖼️ Ảnh", "🎬 Video", "📷 Webcam"])

with tab_img:
    uploaded = st.file_uploader("Tải ảnh lên", type=["jpg", "jpeg", "png", "webp", "bmp"])
    if uploaded:
        img = np.array(Image.open(uploaded).convert("RGB"))
        show_detection(model, cv2.cvtColor(img, cv2.COLOR_RGB2BGR), conf)

with tab_video:
    uploaded_vid = st.file_uploader("Tải video lên", type=["mp4", "avi", "mov", "mkv"])
    frame_skip = st.slider("Xử lý 1 frame mỗi N frame (tăng để nhanh hơn trên CPU)", 1, 10, 3)
    if uploaded_vid and st.button("▶ Xử lý video"):
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_vid.name).suffix) as tmp:
            tmp.write(uploaded_vid.read())
            tmp_path = tmp.name
        cap = cv2.VideoCapture(tmp_path)
        total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        progress = st.progress(0.0, text="Đang xử lý...")
        frame_placeholder = st.empty()
        found: dict[str, int] = {}
        idx = 0
        while cap.isOpened():
            ok, frame = cap.read()
            if not ok:
                break
            if idx % frame_skip == 0:
                annotated, df = detect(model, frame, conf)
                for name in df.get("Tên biển báo", []):
                    found[name] = found.get(name, 0) + 1
                frame_placeholder.image(
                    cv2.cvtColor(annotated, cv2.COLOR_BGR2RGB),
                    caption=f"Frame {idx}/{total}", width="stretch",
                )
            idx += 1
            if total:
                progress.progress(min(idx / total, 1.0), text=f"Frame {idx}/{total}")
        cap.release()
        progress.progress(1.0, text="Hoàn tất!")
        if found:
            st.success("Các biển báo xuất hiện trong video:")
            st.dataframe(
                pd.DataFrame(
                    [{"Tên biển báo": k, "Số frame xuất hiện": v} for k, v in
                     sorted(found.items(), key=lambda x: -x[1])]
                ),
                hide_index=True, width="stretch",
            )
        else:
            st.info("Không phát hiện biển báo nào trong video.")

with tab_cam:
    shot = st.camera_input("Chụp ảnh từ webcam")
    if shot:
        img = np.array(Image.open(shot).convert("RGB"))
        show_detection(model, cv2.cvtColor(img, cv2.COLOR_RGB2BGR), conf)

st.divider()
st.caption(
    "Model: YOLO11 train trên dataset biển báo giao thông Việt Nam (Roboflow Universe). "
    "Tên biển theo QCVN 41:2019/BGTVT."
)
