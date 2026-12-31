# Đồ án môn học Sinh trắc học (CSC14112)

## Mô tả đồ án

Đồ án của nhóm thực hiện chủ đề xác thực chữ ký theo dữ liệu chuỗi thời gian (Online Signature Verification). Nhóm lựa chọn phương pháp DsDTW [[1]](dsdtw) làm phương pháp tiên tiến để thực nghiệm, và dùng phương pháp SynSig2Vec [] làm baseline so sánh.

Cấu trúc thư mục hiện tại:

```bash
Source
├── DsDTW                                # Phương pháp thực nghiệm
│   ├── README.md                        # README của tác giả
│   ├── old_requirements.txt             # Requirement của tác giả
│   ├── requirements.txt                 # Requirement của nhóm
│   ├── environment.yml                  # File thiết lập môi trường trên Conda
│   ├── pyproject.toml                   # File thiết lập môi trường trên uv
│   ├── dataset
│   │   ├── utils.py                     # Các hàm bổ trợ cho DataLoader
│   │   ├── datasetTrainAll_SF.py        # DataLoader cho quá trình train theo SF (giả mạo có kỹ năng)
│   │   └── datasetTest_SF.py            # DataLoader cho quá trình test theo SF (giả mạo có kỹ năng)
│   ├── images                           # Ảnh các bảng trong bài báo
│   ├── log                              # Log kết quả của quá trình test, hiện bị ẩn
│   ├── models                           # Trọng số mô hình sau quá trình train, hiện bị ẩn
│   ├── preprocess                       # Thư mục chứa mã tiền xử lý của nhóm cho các bộ dữ liệu khác
│   │   ├── preprocess_MOBISIG.py
│   │   └── preprocess_SVC.py
│   ├── dist.py                          # Các hàm tính khoảng cách giữa các chữ ký
│   ├── dsdtw.py                         # Mã nguồn mô hình của bài báo
│   ├── soft_dtw_cuda.py                 # Mã nguồn cho soft-DTW trên GPU hỗ trợ CUDA
│   ├── dtw_cuda.py                      # Mã nguồn cho DTW trên GPU hỗ trợ CUDA (nhưng không được sử dụng)
│   ├── evaluate_DeepSignDB_finger.py    # Mã nguồn thực nghiệm của tác giả trên dữ liệu thu qua ngón tay thuộc DeepSignDB
│   ├── evaluate_DeepSignDB_stylus.py    # Mã nguồn thực nghiệm của tác giả trên dữ liệu thu qua bút cảm ứng thuộc DeepSignDB
│   ├── main_DsDTW.py                    # Mã nguồn huấn luyện của tác giả trên bộ dữ liệu DeepSignDB
│   ├── verify_stylus_all.py             # Mã nguồn thực nghiệm của tác giả trên dữ liệu thu qua bút cảm ứng
│   ├── verify_finger_all.py             # Mã nguồn thực nghiệm của tác giả trên dữ liệu thu qua ngón tay
│   └── *.sh                             # Các file shell Linux chứa các lệnh chạy các file mã nguồn
├── SynSig2Vec                           # Baseline so sánh
│   ├── README.md                        # README của tác giả
│   ├── LICENSE                          # LICENSE của mã nguồn
│   ├── requirements.txt                 # Requirement của nhóm
│   ├── environment.yml                  # File thiết lập môi trường trên Conda
│   ├── pyproject.toml                   # File thiết lập môi trường trên uv
│   ├── Sig2Vec                          # Thư mục chứa các file mã nguồn và chạy lệnh huấn luyện của baseline
│   ├── data                             # Thư mục chứa file dữ liệu nạp vào mô hình baseline, hiện bị ẩn
│   ├── preprocess                       # Thư mục chứa mã tiền xử lý của tác giả baseline
│   └── sigma_lognormal                  # Thư mục chứa mã nguồn sinh dữ liệu synthetic của baseline
├── .gitignore                       # Các tên file tránh commit
└── README.md                        # File này
```

## Hướng dẫn cài đặt

### PyPI / pip

```bash
pip install -r requirements.txt
```

### Anaconda / Miniconda

```bash
conda env create -f environment.yml
```

### uv

```bash
uv lock
uv sync
```

## Chuẩn bị dữ liệu

Các tập dữ liệu nhóm sử dụng gồm:

- **SVC2004 Task 2 [3](svc2004):** https://cse.hkust.edu.hk/svc2004/download.html, sau khi giải nén thì lưu tại `/path/to/data/raw/SVC2004_Task2/Task2/`.
- **MOBISIG [4](mobisig):** https://www.ms.sapientia.ro/~manyi/mobisig.html, sau khi giải nén thì lưu tại `/path/to/data/raw/MOBISIG/`.

Sau khi giải nén toàn bộ dữ liệu, thực hiện các lệnh chạy bước tiền xử lý:

```bash
cd /path/to/Code/DsDTW
python preprocess/preprocess_MOBISIG.py --data-dir /path/to/data
python preprocess/preprocess_SVC.py --data-dir /path/to/data
```

Kết quả sau khi chạy lệnh là hai file `/path/to/data/MOBISIG_finger.pkl` và `/path/to/data/SVC2004_Task2.pkl` sẵn sàng nạp vào mã nguồn huấn luyện.

## Lệnh chạy dự kiến và seed huấn luyện

Các seed huấn luyện: 111, 222, 333, 444, 555

Các lệnh chạy dự kiến:

```bash
# Huấn luyện trên MOBISIG
cd /path/to/Code/DsDTW
python main_DsDTW.py --seed 111
python main_DsDTW.py --seed 222
python main_DsDTW.py --seed 333
python main_DsDTW.py --seed 444
python main_DsDTW.py --seed 555

# Đánh giá + Demo
## Stylus
python evaluate_DeepSignDB_stylus.py --epoch End --seed 111 --train-shot-g 4
python evaluate_DeepSignDB_stylus.py --epoch End --seed 222 --train-shot-g 4
python evaluate_DeepSignDB_stylus.py --epoch End --seed 333 --train-shot-g 4
python evaluate_DeepSignDB_stylus.py --epoch End --seed 444 --train-shot-g 4
python evaluate_DeepSignDB_stylus.py --epoch End --seed 555 --train-shot-g 4
python verify_stylus_all.py --train-shot-g 4 --epoch End
python verify_stylus_all.py --train-shot-g 1 --epoch End
## Finger
python evaluate_DeepSignDB_finger.py --epoch End --seed 111 --train-shot-g 4
python evaluate_DeepSignDB_finger.py --epoch End --seed 222 --train-shot-g 4
python evaluate_DeepSignDB_finger.py --epoch End --seed 333 --train-shot-g 4
python evaluate_DeepSignDB_finger.py --epoch End --seed 444 --train-shot-g 4
python evaluate_DeepSignDB_finger.py --epoch End --seed 555 --train-shot-g 4
python verify_finger_all.py --train-shot-g 4 --epoch End
python verify_finger_all.py --train-shot-g 1 --epoch End
```

## Phân công công việc dự kiến

| **Công việc** | **Người phụ trách** | **Hạn chót hoàn thành** | **Tiến độ hiện tại** |
|:--------------|:-------------------:|:-----------------------:|:--------------------:|
| Kiểm tra môi trường, trọng số và chạy thử mã nguồn | Quang | 02/01/2027 | 90% |
| Chuẩn hóa và nạp dữ liệu cho 2 bộ SVC2004 Task 2 và MOBISIG | Trung | 02/01/2027 | 100% |
| Chia tập dữ liệu huấn luyện / kiểm thử cho MOBISIG | Hùng | 02/01/2027 | 80% |
| Viết mã nguồn đánh giá 5 mẫu, tách biên, lịch giảm hệ số trơn $\gamma$ | Như | 05/01/2027 | 0% |
| Viết mã nguồn so sánh hai cách chuẩn hóa điểm trong báo cáo | Quyên | 05/01/2027 | 0% |
| Chạy TN1 và TN2 (A, B) | Quang | 07/01/2027 | 0% |
| Chạy TN2 (C) | Như | 09/01/2027 | 0% |
| Chạy TN2 (D) | Quang | 09/01/2027 | 0% |
| Tổng hợp các độ đo | Quang | 10/01/2027 | 0% |
| Trực quan hóa các mẫu sai | Hùng, Quyên | 10/01/2027 | 0% |
| Viết README và chạy lại mã nguồn | Trung, Quang | 11/01/2027 | 70% |

## Trích dẫn

[dsdtw]: [1] DsDTW: Local Representation Learning With Deep soft-DTW for Dynamic Signature Verification. URL: https://ieeexplore.ieee.org/document/9787558

[synsig2vec]: [2] SynSig2Vec: Learning Representations from Synthetic Dynamic Signatures for Real-World Verification. URL: https://ojs.aaai.org/index.php/AAAI/article/view/5416

[svc2004]: [3] SVC2004: First International Signature Verification Competition. URL: https://cse.hkust.edu.hk/svc2004/icba2004paper.pdf

[mobisig]: [4] Finger or Stylus: Their Impact on the Performance of Online Signature Verification Systems. URL: https://www.researchgate.net/publication/322015540_Finger_or_Stylus_Their_Impact_on_the_Performance_of_On-line_Signature_Verification_Systems
