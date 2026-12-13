import csv
import os
import random
from datetime import datetime, timedelta


def generate_library_csv(n_books=10000, seed=42, output_dir="data"):
    random.seed(seed)
    os.makedirs(output_dir, exist_ok=True)

    n_readers = max(1, int(0.5 * n_books))
    n_borrows = 3 * n_books

    # 1. KHO TRI THỨC SÁCH CHUẨN: Mỗi cuốn sách cố định đúng Thể loại & Tác giả
    catalog_by_genre = {
        "Tin học": [
            ("Cấu trúc dữ liệu và Giải thuật", "Đỗ Xuân Lôi"),
            ("Lập trình Python từ cơ bản đến nâng cao", "Nguyễn Văn An"),
            ("Hệ quản trị Cơ sở dữ liệu", "Lê Minh Hoàng"),
            ("Nhập môn Trí tuệ nhân tạo", "Trần Đức Minh"),
            ("Mạng máy tính và Truyền thông", "Phạm Quốc Tuấn"),
            ("Nguyên lý Hệ điều hành", "Hoàng Văn Dũng"),
            ("Kỹ thuật lập trình C/C++", "Vũ Tuấn Kiệt"),
            ("Phân tích và Thiết kế hệ thống", "Nguyễn Thị Lan Anh"),
            ("An toàn và Bảo mật thông tin", "Đặng Minh Sơn"),
            ("Học máy (Machine Learning) ứng dụng", "Bùi Quang Huy"),
        ],
        "Toán học": [
            ("Giải tích hàm một biến", "Nguyễn Đình Trí"),
            ("Đại số tuyến tính", "Ngô Việt Trung"),
            ("Xác suất thống kê ứng dụng", "Đào Hữu Hồ"),
            ("Toán rời rạc", "Nguyễn Đức Nghĩa"),
            ("Phương pháp tính", "Lê Trọng Vinh"),
            ("Tối ưu hóa tuyến tính", "Phan Quốc Khánh"),
            ("Hệ động lực và Lý thuyết hỗn loạn", "Trần Văn Nhung"),
        ],
        "Kinh tế": [
            ("Kinh tế học vi mô", "N. Gregory Mankiw"),
            ("Kinh tế học vĩ mô", "Paul Samuelson"),
            ("Nguyên lý Marketing", "Philip Kotler"),
            ("Quản trị học hiện đại", "Peter Drucker"),
            ("Tài chính doanh nghiệp", "Trần Ngọc Thơ"),
            ("Kinh tế lượng cơ bản", "Nguyễn Quang Dong"),
            ("Khởi nghiệp tinh gọn", "Eric Ries"),
        ],
        "Văn học": [
            ("Nhà giả kim", "Paulo Coelho"),
            ("Dế Mèn phiêu lưu ký", "Tô Hoài"),
            ("Số đỏ", "Vũ Trọng Phụng"),
            ("Tuổi thơ dữ dội", "Phùng Quán"),
            ("Cho tôi xin một vé đi tuổi thơ", "Nguyễn Nhật Ánh"),
            ("Mắt biếc", "Nguyễn Nhật Ánh"),
            ("Hoàng tử bé", "Antoine de Saint-Exupéry"),
            ("Ông già và biển cả", "Ernest Hemingway"),
        ],
        "Kỹ năng sống": [
            ("Đắc nhân tâm", "Dale Carnegie"),
            ("Nhà lãnh đạo không chức danh", "Robin Sharma"),
            ("Tư duy nhanh và chậm", "Daniel Kahneman"),
            ("Thói quen nguyên tử (Atomic Habits)", "James Clear"),
            ("Tuổi trẻ đáng giá bao nhiêu", "Rosie Nguyễn"),
            ("Cà phê cùng Tony", "Tony Buổi Sáng"),
        ],
    }

    # Làm phẳng danh sách (Thể loại, Tên sách, Tác giả cố định)
    base_books = []
    for genre, items in catalog_by_genre.items():
        for title, author in items:
            base_books.append((genre, title, author))

    # 2. SINH BOOKS.CSV (Mỗi mã sách S000001.. có tác giả & thể loại nhất quán)
    books_path = os.path.join(output_dir, "books.csv")
    book_ids = [f"S{i:06d}" for i in range(1, n_books + 1)]
    book_stock = {}  # Lưu số bản hiện có của từng mã sách để đối soát khi cho mượn

    with open(books_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ma_sach", "ten_sach", "tac_gia", "the_loai", "nam_xb", "so_trang", "so_ban"])

        for idx, b_id in enumerate(book_ids):
            genre, base_title, fixed_author = base_books[idx % len(base_books)]
            edition_num = (idx // len(base_books)) + 1

            # Nếu số đầu sách n lớn hơn kho gốc, đánh số tái bản/tập rõ ràng nhưng vẫn giữ nguyên tác giả
            if edition_num == 1:
                full_title = base_title
            else:
                full_title = f"{base_title} (Tái bản lần {edition_num})"

            nam_xb = random.randint(2016, 2026)
            so_trang = random.randint(160, 620)
            initial_copies = random.randint(2, 7)  # Ban đầu thư viện nhập 2-7 bản cho mỗi đầu sách
            book_stock[b_id] = initial_copies

            writer.writerow([b_id, full_title, fixed_author, genre, nam_xb, so_trang, initial_copies])

    # 3. SINH READERS.CSV (Họ + Tên đệm + Tên phong phú, đúng giới tính, không trùng lặp vô lý)
    ho_list = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ", "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương"]
    dem_nam = ["Văn", "Minh", "Hoàng", "Đức", "Quốc", "Tuấn", "Quang", "Hữu", "Công", "Gia", "Bảo", "Thành", "Anh", "Duy", "Nhật"]
    ten_nam = ["An", "Bình", "Cường", "Dũng", "Huy", "Khánh", "Khang", "Khoa", "Long", "Minh", "Nam", "Phong", "Phúc", "Quân", "Sơn", "Thắng", "Thịnh", "Trung", "Tú", "Việt"]

    dem_nu = ["Thị", "Thu", "Ngọc", "Thanh", "Mai", "Lan", "Phương", "Thảo", "Hồng", "Kim", "Khánh", "Minh", "Ánh", "Bích", "Diệu"]
    ten_nu = ["Anh", "Chi", "Châu", "Dung", "Giang", "Hà", "Hạnh", "Hoa", "Hương", "Huyền", "Linh", "Ly", "My", "Nga", "Ngọc", "Nhi", "Nhung", "Oanh", "Phương", "Quyên", "Tâm", "Thảo", "Thư", "Trang", "Trinh", "Uyên", "Vân", "Vy", "Yến"]

    readers_path = os.path.join(output_dir, "readers.csv")
    unique_card_ids = random.sample(range(100000, 999999), n_readers)
    active_readers = []

    with open(readers_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ma_the", "ho", "ten", "phai", "trang_thai"])

        for cid in unique_card_ids:
            ho_chinh = random.choice(ho_list)
            if random.random() < 0.5:
                phai = "Nam"
                ho_va_dem = f"{ho_chinh} {random.choice(dem_nam)}"
                ten = random.choice(ten_nam)
            else:
                phai = "Nữ"
                ho_va_dem = f"{ho_chinh} {random.choice(dem_nu)}"
                ten = random.choice(ten_nu)

            trang_thai = 1 if random.random() < 0.95 else 0
            if trang_thai == 1:
                active_readers.append(cid)
            writer.writerow([cid, ho_va_dem, ten, phai, trang_thai])

    # 4. SINH BORROWS.CSV (Ràng buộc logic: tối đa 3 cuốn/người, không mượn trùng sách, trừ kho thực tế)
    borrows_path = os.path.join(output_dir, "borrows.csv")
    today = datetime.now()
    reader_active_books = {cid: set() for cid in active_readers}

    with open(borrows_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ma_the", "ma_sach", "ngay_muon", "ngay_tra", "trang_thai"])

        for _ in range(n_borrows):
            cid = random.choice(active_readers)
            b_id = random.choice(book_ids)
            r_val = random.random()

            # 88% giao dịch lịch sử đã trả (trang_thai = 1)
            if r_val < 0.88:
                borrow_dt = today - timedelta(days=random.randint(15, 340))
                return_dt = borrow_dt + timedelta(days=random.randint(1, 14))
                writer.writerow([cid, b_id, borrow_dt.strftime("%Y-%m-%d"), return_dt.strftime("%Y-%m-%d"), 1])

            # 10% giao dịch đang mượn (trang_thai = 0): phải còn bản trong kho, chưa quá 3 cuốn & không trùng sách
            elif r_val < 0.98 and book_stock[b_id] > 0 and len(reader_active_books[cid]) < 3 and b_id not in reader_active_books[cid]:
                days_ago = random.randint(1, 22)  # > 7 ngày sẽ tự động tính là quá hạn
                borrow_dt = today - timedelta(days=days_ago)
                book_stock[b_id] -= 1
                reader_active_books[cid].add(b_id)
                writer.writerow([cid, b_id, borrow_dt.strftime("%Y-%m-%d"), "", 0])

            # 2% làm mất sách (trang_thai = 2)
            else:
                borrow_dt = today - timedelta(days=random.randint(20, 250))
                writer.writerow([cid, b_id, borrow_dt.strftime("%Y-%m-%d"), borrow_dt.strftime("%Y-%m-%d"), 2])

    # Cập nhật lại số bản tồn kho thực tế vào books.csv sau khi trừ các bản đang cho mượn
    with open(books_path, mode="r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    for i in range(1, len(rows)):
        b_id = rows[i][0]
        rows[i][6] = str(book_stock[b_id])
    with open(books_path, mode="w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)

    # 5. SINH QUEUES.CSV: Chỉ tạo hàng đợi đặt trước cho những đầu sách thực sự đã hết bản (so_ban == 0)
    out_of_stock_ids = [b_id for b_id, qty in book_stock.items() if qty == 0]
    queues_path = os.path.join(output_dir, "queues.csv")

    with open(queues_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ma_sach", "ma_the", "ngay_dat"])
        for b_id in out_of_stock_ids[:250]:
            q_len = random.randint(1, 4)
            # Chọn những độc giả đang hoạt động và chưa giữ cuốn sách này
            candidates = [cid for cid in active_readers if b_id not in reader_active_books[cid]]
            waiting_readers = random.sample(candidates, min(q_len, len(candidates)))
            for idx, cid in enumerate(waiting_readers):
                res_dt = today - timedelta(days=(len(waiting_readers) - idx))
                writer.writerow([b_id, cid, res_dt.strftime("%Y-%m-%d")])

    return books_path, readers_path, borrows_path, queues_path