# 🚦 Nhận diện biển báo giao thông Việt Nam bằng YOLO

Ứng dụng web (Streamlit) nhận diện ~50 loại biển báo giao thông Việt Nam cụ thể
(cấm, nguy hiểm, hiệu lệnh, chỉ dẫn) từ ảnh, video hoặc webcam, hiển thị **tên biển
tiếng Việt** theo QCVN 41:2019/BGTVT. Model: **YOLO11n** (Ultralytics).

## Dataset

| Dataset | Nguồn | Quy mô |
|---|---|---|
| **Vietnam Traffic Sign Detection** (chính) | [Roboflow Universe](https://universe.roboflow.com/vietnam-traffic-sign-detection/vietnam-traffic-sign-detection-2i2j8) | ~4.200 ảnh, 58 lớp, nhãn YOLO |
| Vietnamese Traffic Signs (VNTS) | [Kaggle](https://www.kaggle.com/datasets/maitam/vietnamese-traffic-signs) | dự phòng / bổ sung |
| Zalo AI Challenge 2020 | [Kaggle](https://www.kaggle.com/datasets/phhasian0710/za-traffic-2020) | ~4.500 ảnh, 7 nhóm biển tổng quát |

## Cấu trúc dự án

```
bienbao/
├── app/
│   ├── app.py               # Web app Streamlit
│   └── sign_names.py        # Ánh xạ mã lớp → tên biển tiếng Việt
├── notebooks/
│   └── train_colab.ipynb    # Notebook train trên Google Colab (GPU miễn phí)
├── scripts/
│   ├── download_dataset.py  # Tải dataset từ Roboflow về data/
│   ├── check_dataset.py     # Thống kê lớp, soát chất lượng nhãn
│   └── prepare_dataset.py   # Loại lớp quá ít mẫu, đánh lại ID lớp
├── models/                  # Trọng số model (.pt)
├── data/                    # Dataset (không commit)
└── requirements.txt
```

## 🚀 Quickstart — clone về là chạy ngay

Repo đã kèm sẵn model đã train (`models/best.pt`), chỉ cần cài môi trường:

```powershell
git clone https://github.com/hmt1501/Vietnam-traffic-signs.git
cd Vietnam-traffic-signs
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\streamlit.exe run app\app.py
```

Mở <http://localhost:8501> → tab **Ảnh** → upload ảnh có biển báo là xong.

> Dataset (522 MB) không nằm trong repo. Chỉ khi nào cần train lại / đánh giá
> mới cần tải: xem mục **2. Lấy dataset** bên dưới.

## Hướng dẫn từ đầu đến cuối

### 1. Cài môi trường (đã làm sẵn nếu bạn dùng máy này)

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

### 2. Lấy dataset

1. Tạo tài khoản miễn phí tại [roboflow.com](https://roboflow.com)
2. Lấy API key tại <https://app.roboflow.com/settings/api>
3. Tải dataset:

```powershell
.venv\Scripts\python.exe scripts\download_dataset.py --api-key YOUR_KEY
```

4. Kiểm tra dataset (số mẫu mỗi lớp, ảnh mẫu có bbox lưu ở `data/vn-traffic-signs/_samples/`):

```powershell
.venv\Scripts\python.exe scripts\check_dataset.py
```

5. Làm sạch dataset — loại các lớp có < 5 mẫu train (0–4 mẫu thì model không học được),
   kết quả lưu ở `data/vn-traffic-signs-clean/` (58 → 51 lớp):

```powershell
.venv\Scripts\python.exe scripts\prepare_dataset.py
```

> Notebook Colab đã tự làm bước này — cell "Làm sạch dataset" chạy cùng logic,
> nên model train ra khớp với dataset sạch ở local.

### 3. Train trên Google Colab (máy local không có GPU)

1. Mở [Google Colab](https://colab.research.google.com), upload `notebooks/train_colab.ipynb`
2. **Runtime → Change runtime type → T4 GPU**
3. Dán Roboflow API key vào cell thứ 3, rồi **Runtime → Run all**
4. Chờ ~1–2 giờ; cell cuối tự tải `best.pt` về máy
5. Đặt file vào `models\best.pt`

### 4. Chạy web app

```powershell
.venv\Scripts\streamlit.exe run app\app.py
```

Mở <http://localhost:8501>:
- **Tab Ảnh**: upload ảnh → xem bbox + bảng biển báo (mã, tên tiếng Việt, độ tin cậy)
- **Tab Video**: upload video → xử lý từng frame, tổng hợp biển xuất hiện
- **Tab Webcam**: chụp ảnh từ webcam để nhận diện

> Chưa có `best.pt`? App vẫn chạy được với model pretrained bất kỳ trong `models/`
> (vd. `yolo11n.pt` — chỉ nhận diện 80 lớp COCO, dùng để thử giao diện).

### 5. Đánh giá model (tùy chọn, sau khi có best.pt và dataset local)

```powershell
.venv\Scripts\yolo.exe val model=models\best.pt data=data\vn-traffic-signs\data.yaml split=test
```

## Ghi chú

- Máy không có GPU → inference chạy CPU, model **nano** xử lý 1 ảnh ~100–300 ms là đủ mượt.
- Lớp nào bị `check_dataset.py` cảnh báo ít mẫu sẽ nhận diện kém — cân nhắc gộp lớp hoặc bổ sung ảnh (có thể tự label thêm bằng Roboflow Annotate miễn phí).
- Muốn nâng độ chính xác: đổi `yolo11n.pt` → `yolo11s.pt` trong notebook (chậm hơn ~2-3 lần trên CPU).
