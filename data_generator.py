import csv
import os
import random
from datetime import datetime, timedelta


def generate_library_csv(n_books=10000, seed=42, output_dir="data"):
    random.seed(seed)
    os.makedirs(output_dir, exist_ok=True)

    # 1. Kho dữ liệu thực tế cho Sách (Việt Nam & Quốc tế)
    book_catalog = {
        "Văn học": [
            ("Nhà Giả Kim", "Paulo Coelho"),
            ("Tuổi Trẻ Đáng Giá Bao Nhiêu", "Rosie Nguyễn"),
            ("Mắt Biếc", "Nguyễn Nhật Ánh"),
            ("Tôi Thấy Hoa Vàng Trên Cỏ Xanh", "Nguyễn Nhật Ánh"),
            ("Cho Tôi Xin Một Vé Đi Tuổi Thơ", "Nguyễn Nhật Ánh"),
            ("Số Đỏ", "Vũ Trọng Phụng"),
            ("Tắt Đèn", "Ngô Tất Tố"),
            ("Dế Mèn Phiêu Lưu Ký", "Tô Hoài"),
            ("Rừng Na Uy", "Haruki Murakami"),
            ("Kafka Bên Bờ Biển", "Haruki Murakami"),
            ("Trăm Năm Cô Đơn", "Gabriel García Márquez"),
            ("Ông Già Và Biển Cả", "Ernest Hemingway"),
            ("Hoàng Tử Bé", "Antoine de Saint-Exupéry"),
            ("Chiến Binh Cầu Vồng", "Andrea Hirata"),
            ("Cây Cam Ngọt Của Tôi", "José Mauro de Vasconcelos"),
            ("Hai Số Phận", "Jeffrey Archer"),
            ("Bố Già", "Mario Puzo"),
            ("Không Gia Đình", "Hector Malot"),
            ("Đồi Gió Hú", "Emily Brontë"),
            ("Kiêu Hãnh Và Định Kiến", "Jane Austen"),
        ],
        "Kinh tế": [
            ("Đắc Nhân Tâm", "Dale Carnegie"),
            ("Cha Giàu Cha Nghèo", "Robert T. Kiyosaki"),
            ("Tư Duy Nhanh Và Chậm", "Daniel Kahneman"),
            ("Nhà Đầu Tư Thông Minh", "Benjamin Graham"),
            ("Từ Tốt Đến Vĩ Đại", "Jim Collins"),
            ("Khởi Nghiệp Tinh Gọn", "Eric Ries"),
            ("Không Bao Giờ Là Thất Bại", "Chung Ju Yung"),
            ("Chiến Tranh Tiền Tệ", "Song Hongbing"),
            ("Quốc Gia Khởi Nghiệp", "Dan Senor & Saul Singer"),
            ("Tâm Lý Học Về Tiền", "Morgan Housel"),
            ("Bí Mật Tư Duy Triệu Phú", "T. Harv Eker"),
            ("Người Giàu Có Nhất Thành Babylon", "George S. Clason"),
            ("Đọc Vị Bất Kỳ Ai", "David J. Lieberman"),
            ("Tái Tạo Tổ Chức", "Frederic Laloux"),
        ],
        "Công nghệ": [
            ("Clean Code - Mã Sạch", "Robert C. Martin"),
            ("Giải Thuật Và Lập Trình", "Lê Minh Hoàng"),
            ("Cấu Trúc Dữ Liệu Và Giải Thuật", "Đỗ Xuân Lôi"),
            ("Lập Trình Hướng Đối Tượng Với Python", "Dusty Phillips"),
            ("Trí Tuệ Nhân Tạo Trong Kỷ Nguyên Mới", "Kai-Fu Lee"),
            ("Thiết Kế Hệ Thống Quy Mô Lớn", "Alex Xu"),
            ("Nhập Môn Học Máy (Machine Learning)", "Andrew Ng"),
            ("Lập Trình C++ Cơ Bản Và Nâng Cao", "Phạm Văn Ất"),
            ("Mạng Máy Tính Và Internet", "James F. Kurose"),
            ("An Toàn Bảo Mật Thông Tin", "William Stallings"),
            ("Sức Mạnh Của Dữ Liệu Lớn", "Viktor Mayer-Schönberger"),
            ("Tư Duy Lập Trình Hiện Đại", "Bjarne Stroustrup"),
        ],
        "Kỹ năng": [
            ("Thói Quen Nguyên Tử (Atomic Habits)", "James Clear"),
            ("7 Thói Quen Hiệu Quả", "Stephen R. Covey"),
            ("Quẳng Gánh Lo Đi Và Vui Sống", "Dale Carnegie"),
            ("Đời Thay Đổi Khi Chúng Ta Thay Đổi", "Andrew Matthews"),
            ("Cà Phê Cùng Tony", "Tony Buổi Sáng"),
            ("Trên Đường Băng", "Tony Buổi Sáng"),
            ("Hành Trình Về Phương Đông", "Baird T. Spalding"),
            ("Đi Tìm Lẽ Sống", "Viktor E. Frankl"),
            ("Hiểu Về Trái Tim", "Minh Niệm"),
            ("Muôn Kiếp Nhân Sinh", "Nguyên Phong"),
            ("Sức Mạnh Của Hiện Tại", "Eckhart Tolle"),
            ("Nghệ Thuật Tinh Tế Của Việc Đếch Quan Tâm", "Mark Manson"),
        ],
        "Khoa học": [
            ("Lược Sử Thời Gian", "Stephen Hawking"),
            ("Vũ Trụ Trong Vỏ Hạt Dẻ", "Stephen Hawking"),
            ("Sapiens: Lược Sử Loài Người", "Yuval Noah Harari"),
            ("Homo Deus: Lược Sử Tương Lai", "Yuval Noah Harari"),
            ("21 Bài Học Cho Thế Kỷ 21", "Yuval Noah Harari"),
            ("Vũ Trụ (Cosmos)", "Carl Sagan"),
            ("Gen: Lịch Sử Và Tương Lai Của Nhân Loại", "Siddhartha Mukherjee"),
            ("Lược Sử Vạn Vật", "Bill Bryson"),
            ("Thế Giới Phẳng", "Thomas L. Friedman"),
            ("Súng, Vi Trùng Và Thép", "Jared Diamond"),
        ],
        "Lịch sử": [
            ("Việt Nam Sử Lược", "Trần Trọng Kim"),
            ("Đại Việt Sử Ký Toàn Thư", "Ngô Sĩ Liên"),
            ("Lịch Sử Văn Minh Thế Giới", "Will Durant"),
            ("Điện Biên Phủ - Điểm Hẹn Lịch Sử", "Võ Nguyên Giáp"),
            ("Xứ Đàng Trong", "Li Tana"),
            ("Bên Thắng Cuộc", "Huy Đức"),
            ("Lịch Sử Do Thái", "Paul Johnson"),
            ("Những Năm Tháng Không Thể Nào Quên", "Võ Nguyên Giáp"),
        ],
    }

    editions = [
        "",
        " (Tái bản 2023)",
        " (Tái bản 2024)",
        " (Bản đặc biệt)",
        " - Tập 1",
        " - Tập 2",
        " (Bìa cứng)",
        " (Ấn bản kỷ niệm)",
        " - NXB Trẻ",
        " - NXB Kim Đồng",
        " - NXB Nhã Nam",
        " - NXB Tổng Hợp",
    ]

    genres = list(book_catalog.keys())
    books_data = []

    for i in range(1, n_books + 1):
        ma_sach = f"S{i:06d}"
        the_loai = random.choice(genres)
        base_title, tac_gia = random.choice(book_catalog[the_loai])

        # Nếu n lớn, thêm hậu tố tái bản/tập/NXB để không bị trùng tên quá đơn điệu
        if i <= 150:
            ten_sach = base_title
        else:
            suffix = random.choice(editions)
            vol_num = f" (Quyển {(i % 20) + 1})" if i > 1000 and suffix == "" else suffix
            ten_sach = f"{base_title}{vol_num}"

        nam_xb = random.randint(2005, 2025)
        so_trang = random.choice([128, 160, 192, 224, 256, 312, 368, 420, 512, 640])

        # Khoảng 8% sách đang hết bản (so_ban = 0) để kích hoạt tính năng Hàng đợi Queue
        if random.random() < 0.08:
            so_ban = 0
        else:
            so_ban = random.choices([1, 2, 3, 4, 5, 7, 10], weights=[25, 25, 20, 12, 8, 5, 5])[0]

        books_data.append([ma_sach, ten_sach, tac_gia, the_loai, nam_xb, so_trang, so_ban])

    with open(os.path.join(output_dir, "books.csv"), mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ma_sach", "ten_sach", "tac_gia", "the_loai", "nam_xb", "so_trang", "so_ban"])
        writer.writerows(books_data)

# 2. Kho dữ liệu Độc giả (Ưu tiên danh sách lớp 28 người, sau đó bổ sung ngẫu nhiên nếu n_readers > 28)
    class_list = [
        ("Nguyễn Quỳnh", "Anh", "Nữ"),
        ("Nguyễn Thị Phương", "Anh", "Nữ"),
        ("Trần Minh", "Ánh", "Nữ"),
        ("Phạm Tiến", "Duẩn", "Nam"),
        ("Lê Việt", "Dũng", "Nam"),
        ("Nguyễn Thùy", "Dương", "Nữ"),
        ("Nguyễn Thu", "Hằng", "Nữ"),
        ("Nguyễn Thị Xuân", "Hiếu", "Nữ"),
        ("Lê Mai Ngọc", "Huyền", "Nữ"),
        ("Nguyễn Khánh", "Huyền", "Nữ"),
        ("Nguyễn Thị Minh", "Khánh", "Nữ"),
        ("Lê Sỹ", "Kiệt", "Nam"),
        ("Phạm Thị Diệu", "Linh", "Nữ"),
        ("Nguyễn Tuyết", "Mai", "Nữ"),
        ("Vũ Lê Bảo", "Nguyên", "Nữ"),
        ("Trần Tùy", "Phong", "Nam"),
        ("Nguyễn Mai", "Phương", "Nữ"),
        ("Nguyễn Nhật", "Quang", "Nam"),
        ("Nguyễn Thị Phương", "Thảo", "Nữ"),
        ("Nguyễn Thị Phương", "Thảo", "Nữ"),
        ("Phạm Thanh", "Thảo", "Nữ"),
        ("Nguyễn Thu", "Trà", "Nữ"),
        ("Nguyễn Mỹ", "Trang", "Nữ"),
        ("Nguyễn Mỹ", "Trâm", "Nữ"),
        ("Trần Bảo", "Trung", "Nam"),
        ("Trần Tuấn", "Tú", "Nam"),
        ("Chu Hồng", "Vân", "Nữ"),
        ("Chung Quế", "Linh", "Nữ"),
    ]

    ho_list = [
        "Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ",
        "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý", "Đinh", "Trịnh", "Đoàn"
    ]
    dem_nam = ["Văn", "Hữu", "Đức", "Minh", "Quang", "Hoàng", "Tuấn", "Anh", "Gia", "Bảo", "Quốc", "Thế", "Xuân", "Thành"]
    ten_nam = ["An", "Bình", "Cường", "Dũng", "Đạt", "Hải", "Hiếu", "Huy", "Hùng", "Khang", "Khoa", "Khôi", "Lâm", "Long", "Nam", "Nghĩa", "Phong", "Phúc", "Quân", "Sơn", "Thắng", "Thịnh", "Trung", "Tú", "Việt", "Vinh"]

    dem_nu = ["Thị", "Ngọc", "Thu", "Minh", "Thanh", "Phương", "Khánh", "Bảo", "Gia", "Hồng", "Lan", "Mai", "Quỳnh", "Thùy", "Yến"]
    ten_nu = ["Anh", "Chi", "Châu", "Dung", "Giang", "Hà", "Hạnh", "Hoa", "Hương", "Lan", "Linh", "Ly", "Mai", "My", "Nga", "Ngân", "Nhi", "Nhung", "Oanh", "Phương", "Quyên", "Tâm", "Thảo", "Thu", "Thủy", "Trang", "Trinh", "Uyên", "Vân", "Vy"]

    n_readers = max(len(class_list), n_books // 2)
    reader_ids = random.sample(range(100000, 999999), n_readers)
    readers_data = []

    for idx, cid in enumerate(reader_ids):
        if idx < len(class_list):
            ho_full, ten, gioi_tinh = class_list[idx]
            trang_thai = 1  # Toàn bộ thành viên lớp đều đang hoạt động
        else:
            gioi_tinh = random.choice(["Nam", "Nữ"])
            ho_chinh = random.choice(ho_list)
            if gioi_tinh == "Nam":
                ho_full = f"{ho_chinh} {random.choice(dem_nam)}"
                ten = random.choice(ten_nam)
            else:
                ho_full = f"{ho_chinh} {random.choice(dem_nu)}"
                ten = random.choice(ten_nu)
            trang_thai = 1 if random.random() < 0.95 else 0

        readers_data.append([cid, ho_full, ten, gioi_tinh, trang_thai])

    with open(os.path.join(output_dir, "readers.csv"), mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ma_the", "ho", "ten", "gioi_tinh", "trang_thai"])
        writer.writerows(readers_data)

    # 3. Dữ liệu Mượn / Trả theo quy luật thực tế (Pareto: 20% sách hot chiếm 80% lượt mượn)
    n_borrows = n_books * 3
    now = datetime.now()
    active_readers = [r[0] for r in readers_data if r[4] == 1]
    all_book_ids = [b[0] for b in books_data]

    # Tạo trọng số mượn giảm dần để có Top 10 sách mượn nhiều rõ rệt
    book_weights = [1.0 / ((idx + 1) ** 0.75) for idx in range(n_books)]
    # Xáo trộn trọng số một chút để sách hot phân bố đều các mã
    shuffled_books = all_book_ids[:]
    random.shuffle(shuffled_books)

    borrows_data = []
    active_borrow_count = {cid: 0 for cid in reader_ids}

    for _ in range(n_borrows):
        cid = random.choice(active_readers)
        bid = random.choices(shuffled_books, weights=book_weights, k=1)[0]

        # Phân bố ngày mượn trong vòng 365 ngày qua (tăng nhẹ vào mùa tựu trường tháng 9-11)
        days_ago = random.randint(1, 365)
        ngay_muon_dt = now - timedelta(days=days_ago)
        ngay_muon = ngay_muon_dt.strftime("%Y-%m-%d")

        # 88% đã trả (1), 10% đang mượn (0), 2% làm mất (2)
        rand_st = random.random()
        if rand_st < 0.88:
            trang_thai = 1
            hold_days = random.randint(1, 14)
            ngay_tra_dt = min(now, ngay_muon_dt + timedelta(days=hold_days))
            ngay_tra = ngay_tra_dt.strftime("%Y-%m-%d")
        elif rand_st < 0.98 and active_borrow_count[cid] < 3:
            # Một số đang mượn trong hạn (1-6 ngày), một số quá hạn (8-25 ngày) để test Tab 4
            trang_thai = 0
            recent_days = random.choice([2, 4, 6, 9, 12, 18, 25])
            ngay_muon_dt = now - timedelta(days=recent_days)
            ngay_muon = ngay_muon_dt.strftime("%Y-%m-%d")
            ngay_tra = ""
            active_borrow_count[cid] += 1
        else:
            trang_thai = 2
            ngay_tra = (min(now, ngay_muon_dt + timedelta(days=random.randint(5, 20)))).strftime("%Y-%m-%d")

        borrows_data.append([cid, bid, ngay_muon, ngay_tra, trang_thai])

    with open(os.path.join(output_dir, "borrows.csv"), mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ma_the", "ma_sach", "ngay_muon", "ngay_tra", "trang_thai"])
        writer.writerows(borrows_data)

    # 4. Dữ liệu Hàng đợi đặt trước (Queue) CHỈ dành cho những sách đã hết bản (so_ban == 0)
    out_of_stock_books = [b[0] for b in books_data if b[6] == 0]
    queues_data = []

    for bid in out_of_stock_books:
        # 60% sách hết bản sẽ có từ 1 đến 6 độc giả đang xếp hàng chờ
        if random.random() < 0.6:
            q_len = random.randint(1, 6)
            waiting_readers = random.sample(active_readers, min(q_len, len(active_readers)))
            for idx, cid in enumerate(waiting_readers):
                # Người đặt trước có ngày đặt sớm hơn người đặt sau (đúng thứ tự FIFO)
                ngay_dat = (now - timedelta(days=(q_len - idx) * 2)).strftime("%Y-%m-%d")
                queues_data.append([bid, cid, ngay_dat])

    with open(os.path.join(output_dir, "queues.csv"), mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ma_sach", "ma_the", "ngay_dat"])
        writer.writerows(queues_data)