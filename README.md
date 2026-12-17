## HỆ THỐNG QUẢN LÝ THƯ VIỆN SÁCH (CHỦ ĐỀ 2 - NHÓM 7)

Ứng dụng quản lý thư viện quy mô lớn được xây dựng bằng ngôn ngữ **Python**, sử dụng giao diện đồ họa **Tkinter**. Dự án tập trung cài đặt thủ công các **Cấu trúc dữ liệu & Giải thuật cốt lõi** để xử lý dữ liệu lên tới $100.000$ đầu sách và trực quan hóa hiệu năng thực nghiệm bằng **Matplotlib**.

### Tính năng chính

1. **Quản lý & Tìm kiếm Đầu sách (Tab 1):**
   * Sinh tự động bộ dữ liệu thực tế (`books.csv`, `readers.csv`, `borrows.csv`, `queues.csv`) với quy mô linh hoạt từ $1.000$ đến $100.000$ đầu sách (`seed = 42`).
   * Lưu trữ và duyệt đầu sách bằng **Cây nhị phân tìm kiếm (Book BST)** theo mã sách.
   * Sắp xếp đa tiêu chí b-ằng thuật toán **Merge Sort** tự cài đặt: theo *Thể loại & Tên sách*, theo *Lượt mượn giảm dần*, hoặc theo *Độ dài hàng đợi chờ*.
   * Tìm kiếm và đo thời gian phản hồi thực tế ($ms$) giữa **Tìm kiếm trên BST $O(\log n)$**, **Tìm kiếm nhị phân $O(\log n)$** và **Tìm kiếm chuỗi con tuyến tính $O(n)$**.

2. **Quản lý Thẻ Độc giả (Tab 2):**
   * Quản lý thẻ độc giả bằng **Cây nhị phân tìm kiếm (Reader BST)** với khóa là `ma_the` (số nguyên 6 chữ số ngẫu nhiên không trùng lặp).
   * Hỗ trợ đầy đủ thao tác: Thêm thẻ mới, Hiệu chỉnh thông tin, Xóa thẻ (kiểm tra ràng buộc không cho xóa nếu đang giữ sách) và sắp xếp danh sách theo Mã thẻ hoặc Tên + Họ.
   * Ứng dụng quản lý thư viện quy mô lớn được xây dựng bằng ngôn ngữ **Python**, sử dụng giao diện đồ họa **Tkinter**. Dự án tập trung cài đặt thủ công các **Cấu trúc dữ liệu & Giải thuật cốt lõi** để xử lý dữ liệu lên tới $100.000$ đầu sách và trực quan hóa hiệu năng thực nghiệm bằng **Matplotlib**.

3. **Nghiệp vụ Mượn, Trả, Báo mất & Hàng đợi Đặt trước FIFO (Tab 3):**
   * Lưu trữ lịch sử mượn/trả của từng độc giả bằng **Danh sách liên kết kép (`BorrowDoublyList`)**.
   * Kiểm soát chặt chẽ điều kiện mượn sách: thẻ phải đang hoạt động (`trang_thai = 1`), số sách đang giữ $< 3$ cuốn và không có sách quá hạn $> 7$ ngày.
   * Quản lý danh sách đặt trước khi sách hết bản bằng **Hàng đợi (`ReservationQueue` - FIFO)**: tự động gọi người đứng đầu hàng đợi khi có độc giả trả sách; tự động khóa thẻ khi độc giả báo làm mất sách.

4. **Theo dõi Độc giả Quá hạn (Tab 4):**
   * Lọc toàn bộ độc giả đang giữ sách vượt quá $7$ ngày và sắp xếp giảm dần theo số ngày quá hạn bằng **Merge Sort**.

5. **Thống kê & Trực quan hóa Biểu đồ (Tab 5):**
   * Biểu đồ cột ngang: **Top 10 đầu sách có lượt mượn nhiều nhất**.
   * Biểu đồ đường: **Biến động số lượt mượn sách theo 12 tháng**.
   * Biểu đồ bậc thang (Step plot): **Biến động độ dài hàng đợi đặt trước theo thời gian**.
   * Đếm đệ quy trên cây BST số đầu sách hiện đang hết bản (`so_ban == 0`).

6. **Thực nghiệm So sánh Hiệu năng Tìm kiếm (Tab 6):**
   * Đo thời gian truy vấn trung bình trên 8 mốc kích thước dữ liệu ($n \in \{1.000, 2.000, 4.000, 16.000, 32.000, 64.000, 128.000\}$) và xuất biểu đồ **Log–Log** so sánh trực quan giữa Linear Search $O(n)$, Binary Search $O(\log n)$ và BST $O(\log n)$.

### Cấu trúc thư mục dự án

```text
Quanlithuvien/
├── data/                       # Thư mục chứa dữ liệu CSV được sinh tự động
│   ├── books.csv               # Danh mục đầu sách
│   ├── readers.csv             # Danh sách thẻ độc giả
│   ├── borrows.csv             # Lịch sử giao dịch mượn / trả / mất sách
│   └── queues.csv              # Dữ liệu hàng đợi đặt trước sách hết bản
├── src/                        # Mã nguồn chính của ứng dụng
│   ├── data_structures.py      # Cài đặt thủ công BST, Doubly Linked List, Queue, Merge Sort, Search
│   ├── data_generator.py       # Bộ sinh dữ liệu CSV mô phỏng thực tế (phân phối Pareto 80/20)
│   ├── analytics_charts.py     # Trực quan hóa biểu đồ thống kê & thực nghiệm Log-Log (Matplotlib)
│   ├── main_gui.py             # Giao diện đồ họa Tkinter và điều phối toàn bộ nghiệp vụ
│   └── logo.png                # Logo Trường Đại học Sư phạm Hà Nội 2
└── README.md                   # Tài liệu hướng dẫn dự án
```

### Phân công nhiệm vụ nhóm (GitHub Workflow)

| Thành viên | Nhánh Git (`Branch`) | Tệp phụ trách chính | Nội dung đảm nhiệm |
| :--- | :--- | :--- | :--- |
| **Diệu Linh** | `Dieu_Linh` | `src/data_generator.py`<br>`src/file_main.py` *(khối nạp CSV)* | Xây dựng hàm `generate_library_csv()` sinh 4 file CSV theo phân phối Pareto; tích hợp danh sách lớp và viết hàm `action_generate_csv()`, `action_load_data()`. |
| **Mỹ Trang** | `My_Trang` | `src/data_structures.py` | Thiết kế và cài đặt thủ công các CTDL & giải thuật: `BookBST`, `ReaderBST`, `BorrowDoublyList`, `ReservationQueue`, `merge_sort`, `binary_search_by_id`, `linear_search_substring`. |
| **Mỹ Trâm** | `My_Tram` | `src/file_main.py` *(Tab 1–4)*<br>`src/logo.png` | Xây dựng giao diện Tkinter; lập trình toàn bộ nghiệp vụ Tab 1–4 (sắp xếp, tìm kiếm sách, CRUD độc giả, mượn/trả/báo mất, hàng đợi FIFO, lọc quá hạn). |
| **Thu Trà** | `Thu_Tra` | `src/analytics_charts.py`<br>`src/file_main.py` *(Tab 5–6)* | Cài đặt các hàm vẽ biểu đồ Matplotlib (`run_search_benchmark_and_plot`, `plot_top10_books`, `plot_monthly_borrows`, `plot_queue_length_over_time`) và kết nối Tab 5–6. |

### Hướng dẫn cài đặt và chạy chương trình

#### 1. Yêu cầu môi trường
* **Python 3.10+** (khuyến nghị Python 3.11 – 3.14).
* Thư viện chuẩn `tkinter`, `csv`, `random`, `time`, `datetime` (đã tích hợp sẵn trong Python).
* Thư viện ngoài duy nhất: **`matplotlib`**.

#### 2. Cài đặt thư viện
Mở Terminal tại thư mục gốc của dự án và chạy lệnh:
```bash
python -m pip install matplotlib
```

#### 3. Khởi chạy ứng dụng
Di chuyển vào thư mục `src` và chạy tệp `file_main.py` (đảm bảo `logo.png` nằm cùng thư mục `src/` để hiển thị logo trên thanh tiêu đề):
```bash
cd src
python file_main.py
```

#### 4. Quy trình thao tác lần đầu
* Tại Tab 1 (Dữ liệu & Sách), chọn quy mô dữ liệu $n$ (mặc định *10000*) và nhấn *Sinh CSV (Seed=42)*.
* Nhấn *Nạp dữ liệu CSV* để nạp toàn bộ dữ liệu vào cây BST, danh sách liên kết kép và hàng đợi Queue.
* Trải nghiệm các chức năng tìm kiếm, sắp xếp, mượn/trả/đặt trước ở *Tab 2–4*, hoặc xuất biểu đồ thống kê và thực nghiệm Log–Log tại *Tab 5–6*
