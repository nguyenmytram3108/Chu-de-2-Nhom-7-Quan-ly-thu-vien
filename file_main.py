import csv
import os
import random
import time
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

from data_structures import (
    Book,
    BookBST,
    ReaderCard,
    ReaderBST,
    merge_sort,
    binary_search_by_id,
    linear_search_substring,
    load_books,
    load_readers,
)
from data_generator import generate_library_csv
from analytics_charts import (
    run_search_benchmark_and_plot,
    plot_top10_books,
    plot_monthly_borrows,
    plot_queue_length_over_time,
)


class UnifiedLibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Phần Mềm Quản Lý Thư Viện Sách - Trường Đại Học Sư Phạm Hà Nội 2")
        self.root.geometry("1200x720")
        
        # Bảng màu Xanh Dương 
        BLUE_BG = "#f4f7fa"          # Nền xám xanh rất nhạt của trang web
        BLUE_FRAME = "#e6eef8"       # Nền phụ cho thanh trạng thái và tab chưa chọn
        BLUE_HEADER = "#003366"      # Xanh navy đậm của thanh tiêu đề trên cùng
        BLUE_ACCENT = "#0055a5"      # Xanh dương chủ đạo (nút Đăng nhập / tab đang chọn)
        BLUE_BTN_HOVER = "#004080"   # Xanh đậm hơn khi di chuột vào nút
        BLUE_BORDER = "#b8cce4"      # Viền khung nhẹ nhàng
        TEXT_DARK = "#1a2b4c"        # Chữ xanh đen dễ đọc
        TEXT_RED = "#c0392b"         # Màu đỏ nhấn (giống chữ THÔNG BÁO MỚI NHẤT)

        self.root.configure(bg=BLUE_BG)

        self.book_bst = BookBST()
        self.reader_bst = ReaderBST()
        self.books_unsorted = []
        self.books_sorted_id = []
        self.borrow_records = []
        self.queue_timeline = [("Khởi tạo", 0)]

        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TFrame", background=BLUE_BG)
        style.configure("TLabelframe", background=BLUE_BG, bordercolor=BLUE_BORDER)
        style.configure("TLabelframe.Label", background=BLUE_BG, foreground=BLUE_HEADER, font=("Segoe UI", 9, "bold"))
        style.configure("TLabel", background=BLUE_BG, foreground=TEXT_DARK)
        style.configure("TRadiobutton", background=BLUE_BG, foreground=TEXT_DARK)

        # Cấu hình Tab (Notebook)
        style.configure("TNotebook", background=BLUE_BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=BLUE_FRAME, foreground=TEXT_DARK, font=("Segoe UI", 9, "bold"), padding=[12, 6])
        style.map(
            "TNotebook.Tab",
            background=[("selected", BLUE_ACCENT), ("active", "#d0e1f9")],
            foreground=[("selected", "white"), ("active", TEXT_DARK)],
        )

        # Cấu hình Nút bấm (Button) giống nút ĐĂNG NHẬP
        style.configure("TButton", background=BLUE_ACCENT, foreground="white", font=("Segoe UI", 9, "bold"), borderwidth=1, bordercolor=BLUE_HEADER)
        style.map(
            "TButton",
            background=[("active", BLUE_BTN_HOVER), ("pressed", BLUE_HEADER)],
            foreground=[("pressed", "white")],
        )

        # Cấu hình Bảng dữ liệu (Treeview)
        style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", foreground=TEXT_DARK, rowheight=24)
        style.configure("Treeview.Heading", background=BLUE_HEADER, foreground="white", font=("Segoe UI", 9, "bold"))
        style.map("Treeview", background=[("selected", "#d0e1f9")], foreground=[("selected", BLUE_HEADER)])

  # --- PHẦN HEADER CHỨA LOGO VÀ TIÊU ĐỀ ---
        header_frame = tk.Frame(root, bg=BLUE_HEADER)
        header_frame.pack(fill=tk.X)

        # Khung gom chung Logo và Tiêu đề để cả cụm nằm chính giữa thanh Header
        center_group = tk.Frame(header_frame, bg=BLUE_HEADER)
        center_group.pack(anchor="center")

        # Chèn Logo bằng tk.PhotoImage mặc định (không cần thư viện PIL)
        src_dir = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(src_dir, "logo.png")

        if os.path.exists(logo_path):
            raw_img = tk.PhotoImage(file=logo_path)
            # Thu nhỏ ảnh cho vừa thanh header (tăng số 3 hoặc 4 nếu logo vẫn to)
            scale = max(1, raw_img.height() // 70)
            self.logo_img = raw_img.subsample(scale, scale)
            lbl_logo = tk.Label(center_group, image=self.logo_img, bg=BLUE_HEADER, bd=0)
            lbl_logo.pack(side=tk.LEFT, padx=(0, 8), pady=0)
        # 2. Khung chứa 2 dòng tiêu đề căn giữa nhau, nằm sát bên phải Logo
        title_box = tk.Frame(center_group, bg=BLUE_HEADER)
        title_box.pack(side=tk.LEFT)

        tk.Label(
            title_box,
            text="TRƯỜNG ĐẠI HỌC SƯ PHẠM HÀ NỘI 2",
            font=("Segoe UI", 14, "bold"),
            bg=BLUE_HEADER,
            fg="white",
        ).pack()

        tk.Label(
            title_box,
            text="HỆ THỐNG QUẢN LÝ THƯ VIỆN SÁCH",
            font=("Segoe UI", 10),
            bg=BLUE_HEADER,
            fg="#dbeafe",
        ).pack(pady=(2, 0))

        # Dải phân cách màu xanh sáng ngay dưới Header
        tk.Frame(root, bg=BLUE_ACCENT, height=4).pack(fill=tk.X)
    
        # --- BỔ SUNG LẠI PHẦN TẠO NOTEBOOK VÀ THANH TRẠNG THÁI ---
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

        self.tab_books = ttk.Frame(self.notebook)
        self.tab_readers = ttk.Frame(self.notebook)
        self.tab_borrow = ttk.Frame(self.notebook)
        self.tab_overdue = ttk.Frame(self.notebook)
        self.tab_stats = ttk.Frame(self.notebook)
        self.tab_bench = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_books, text="1. Dữ liệu & Sách")
        self.notebook.add(self.tab_readers, text="2. Thẻ Độc Giả (BST)")
        self.notebook.add(self.tab_borrow, text="3. Mượn, Trả & Hàng Đợi (Queue)")
        self.notebook.add(self.tab_overdue, text="4. Độc Giả Quá Hạn")
        self.notebook.add(self.tab_stats, text="5. Thống Kê & Biểu Đồ")
        self.notebook.add(self.tab_bench, text="6. Thực Nghiệm Log-Log")

        self.setup_tab_books()
        self.setup_tab_readers()
        self.setup_tab_borrow()
        self.setup_tab_overdue()
        self.setup_tab_stats()
        self.setup_tab_bench()

        self.status_var = tk.StringVar(value="Sẵn sàng. Nhấn 'Sinh CSV (Seed=42)' -> 'Nạp dữ liệu CSV' ở Tab 1 để bắt đầu.")
        tk.Label(
            root,
            textvariable=self.status_var,
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            padx=10,
            bg=BLUE_FRAME,
            fg=TEXT_DARK,
        ).pack(side=tk.BOTTOM, fill=tk.X)

    def setup_tab_books(self):
        frm_top = ttk.LabelFrame(self.tab_books, text="Sinh & Nạp dữ liệu quy mô lớn / Sắp xếp (Merge Sort)", padding=8)
        frm_top.pack(fill=tk.X, padx=10, pady=4)

        ttk.Label(frm_top, text="Số đầu sách (n):").pack(side=tk.LEFT, padx=4)
        self.n_books_var = tk.StringVar(value="10000")
        ttk.Combobox(frm_top, textvariable=self.n_books_var, values=["1000", "10000", "50000", "100000"], width=8).pack(side=tk.LEFT, padx=4)

        ttk.Button(frm_top, text="Sinh CSV (Seed=42)", command=self.action_generate_csv).pack(side=tk.LEFT, padx=4)
        ttk.Button(frm_top, text="Nạp dữ liệu CSV", command=self.action_load_data).pack(side=tk.LEFT, padx=4)

        ttk.Separator(frm_top, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=6)
        ttk.Button(frm_top, text="Xếp theo Thể loại & Tên", command=lambda: self.action_sort_books("genre_name")).pack(side=tk.LEFT, padx=3)
        ttk.Button(frm_top, text="Xếp theo Lượt mượn", command=lambda: self.action_sort_books("borrows")).pack(side=tk.LEFT, padx=3)
        ttk.Button(frm_top, text="Xếp theo Hàng đợi chờ", command=lambda: self.action_sort_books("waitlist")).pack(side=tk.LEFT, padx=3)
        ttk.Button(frm_top, text="Duyệt giữa BST", command=self.action_bst_inorder).pack(side=tk.LEFT, padx=3)

        frm_search = ttk.LabelFrame(self.tab_books, text="Tìm kiếm đầu sách", padding=8)
        frm_search.pack(fill=tk.X, padx=10, pady=4)

        ttk.Label(frm_search, text="Từ khóa:").pack(side=tk.LEFT, padx=4)
        self.search_entry = ttk.Entry(frm_search, width=25)
        self.search_entry.pack(side=tk.LEFT, padx=4)

        self.search_mode = tk.StringVar(value="bst_id")
        ttk.Radiobutton(frm_search, text="Theo Mã (BST)", variable=self.search_mode, value="bst_id").pack(side=tk.LEFT, padx=4)
        ttk.Radiobutton(frm_search, text="Theo Mã (Binary)", variable=self.search_mode, value="bin_id").pack(side=tk.LEFT, padx=4)
        ttk.Radiobutton(frm_search, text="Một phần Tên (Linear)", variable=self.search_mode, value="sub_name").pack(side=tk.LEFT, padx=4)

        ttk.Button(frm_search, text="Tìm kiếm", command=self.action_search_book).pack(side=tk.LEFT, padx=6)
        self.lbl_search_time = ttk.Label(frm_search, text="0.0000 ms", foreground="#c0392b", font=("Segoe UI", 9, "bold"))
        self.lbl_search_time.pack(side=tk.LEFT, padx=6)
        ttk.Button(frm_search, text="Xóa đầu sách", command=self.action_delete_book).pack(side=tk.RIGHT, padx=6)

        cols = ("ma", "ten", "tac_gia", "the_loai", "nam", "trang", "so_ban", "luot", "cho")
        self.tree_books = ttk.Treeview(self.tab_books, columns=cols, show="headings", height=16)
        headers = ["Mã Sách", "Tên Sách", "Tác Giả", "Thể Loại", "Năm XB", "Trang", "Bản Còn", "Lượt Mượn", "Hàng Đợi"]
        widths = [85, 290, 150, 95, 65, 65, 70, 80, 75]
        for c, h, w in zip(cols, headers, widths):
            self.tree_books.heading(c, text=h)
            self.tree_books.column(c, width=w, anchor=tk.W if c == "ten" else tk.CENTER)
        self.tree_books.pack(fill=tk.BOTH, expand=True, padx=10, pady=4)

    def _refresh_books_table(self, books_list, limit=500):
        for item in self.tree_books.get_children():
            self.tree_books.delete(item)
        for b in books_list[:limit]:
            self.tree_books.insert("", tk.END, values=(b.ma_sach, b.ten_sach, b.tac_gia, b.the_loai, b.nam_xb, b.so_trang, b.so_ban, b.luot_muon, b.waitlist.size))

    def setup_tab_readers(self):
        frm_in = ttk.LabelFrame(self.tab_readers, text="Thêm / Hiệu chỉnh / Xóa Thẻ Độc Giả (Cây BST khóa MATHE)", padding=10)
        frm_in.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(frm_in, text="Mã Thẻ (tự sinh khi thêm):").grid(row=0, column=0, padx=5, pady=4)
        self.ent_r_id = ttk.Entry(frm_in, width=15)
        self.ent_r_id.grid(row=0, column=1, padx=5, pady=4)

        ttk.Label(frm_in, text="Họ:").grid(row=0, column=2, padx=5, pady=4)
        self.ent_r_ho = ttk.Entry(frm_in, width=20)
        self.ent_r_ho.grid(row=0, column=3, padx=5, pady=4)

        ttk.Label(frm_in, text="Tên:").grid(row=0, column=4, padx=5, pady=4)
        self.ent_r_ten = ttk.Entry(frm_in, width=15)
        self.ent_r_ten.grid(row=0, column=5, padx=5, pady=4)

        ttk.Label(frm_in, text="Giới Tính:").grid(row=1, column=0, padx=5, pady=4)
        self.cb_r_gioi_tinh = ttk.Combobox(frm_in, values=["Nam", "Nữ"], width=12, state="readonly")
        self.cb_r_gioi_tinh.set("Nam")
        self.cb_r_gioi_tinh.grid(row=1, column=1, padx=5, pady=4)

        ttk.Label(frm_in, text="Trạng thái thẻ:").grid(row=1, column=2, padx=5, pady=4)
        self.cb_r_status = ttk.Combobox(frm_in, values=["1 - Hoạt động", "0 - Bị khóa"], width=17, state="readonly")
        self.cb_r_status.set("1 - Hoạt động")
        self.cb_r_status.grid(row=1, column=3, padx=5, pady=4)

        btn_f = ttk.Frame(frm_in)
        btn_f.grid(row=1, column=4, columnspan=2, padx=5, pady=4)
        ttk.Button(btn_f, text="Thêm thẻ mới", command=self.action_add_reader).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_f, text="Hiệu chỉnh", command=self.action_edit_reader).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_f, text="Xóa thẻ", command=self.action_delete_reader).pack(side=tk.LEFT, padx=4)

        frm_bar = ttk.Frame(self.tab_readers, padding=5)
        frm_bar.pack(fill=tk.X, padx=10)
        ttk.Button(frm_bar, text="In DS theo Mã Thẻ tăng dần (BST)", command=lambda: self._refresh_readers_table("id")).pack(side=tk.LEFT, padx=5)
        ttk.Button(frm_bar, text="In DS theo Tên + Họ tăng dần (Merge Sort)", command=lambda: self._refresh_readers_table("name")).pack(side=tk.LEFT, padx=5)
        ttk.Label(frm_bar, text="  |  Tìm nhanh Mã Thẻ:").pack(side=tk.LEFT, padx=5)
        self.ent_find_reader = ttk.Entry(frm_bar, width=15)
        self.ent_find_reader.pack(side=tk.LEFT, padx=4)
        ttk.Button(frm_bar, text="Tìm", command=self.action_find_reader).pack(side=tk.LEFT, padx=4)

        cols = ("ma_the", "ho", "ten", "gioi_tinh", "trang_thai", "dang_muon")
        self.tree_readers = ttk.Treeview(self.tab_readers, columns=cols, show="headings", height=16)
        for c, h, w in zip(cols, ["Mã Thẻ (Số ngẫu nhiên)", "Họ", "Tên", "Giới Tính", "Trạng Thái Thẻ", "Đang Mượn (Tối đa 3)"], [160, 220, 150, 90, 180, 160]):
            self.tree_readers.heading(c, text=h)
            self.tree_readers.column(c, width=w, anchor=tk.CENTER)
        self.tree_readers.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        self.tree_readers.bind("<<TreeviewSelect>>", self.on_select_reader)

    def _refresh_readers_table(self, mode="id", limit=500):
        for item in self.tree_readers.get_children():
            self.tree_readers.delete(item)
        readers = self.reader_bst.inorder_by_id()
        if mode == "name":
            readers = merge_sort(readers, key_fn=lambda r: (r.ten.lower(), r.ho.lower()))
        for r in readers[:limit]:
            st_str = "1 - Hoạt động" if r.trang_thai == 1 else "0 - Bị khóa"
            self.tree_readers.insert("", tk.END, values=(r.ma_the, r.ho, r.ten, r.gioi_tinh, st_str, len(r.muon_tra.get_active_borrows())))

    def on_select_reader(self, event):
        sel = self.tree_readers.selection()
        if not sel:
            return
        v = self.tree_readers.item(sel[0], "values")
        self.ent_r_id.delete(0, tk.END); self.ent_r_id.insert(0, v[0])
        self.ent_r_ho.delete(0, tk.END); self.ent_r_ho.insert(0, v[1])
        self.ent_r_ten.delete(0, tk.END); self.ent_r_ten.insert(0, v[2])
        self.cb_r_gioi_tinh.set(v[3])
        self.cb_r_status.set(v[4])

    def setup_tab_borrow(self):
        frm_top = ttk.LabelFrame(self.tab_borrow, text="Nghiệp vụ Mượn / Trả / Báo mất / Đặt trước (Queue FIFO)", padding=10)
        frm_top.pack(fill=tk.X, padx=12, pady=6)

        ttk.Label(frm_top, text="Mã Thẻ Độc Giả:").grid(row=0, column=0, padx=5, pady=4, sticky=tk.W)
        self.ent_b_reader = ttk.Entry(frm_top, width=18)
        self.ent_b_reader.grid(row=0, column=1, padx=5, pady=4)
        ttk.Button(frm_top, text="Kiểm tra thẻ & Lịch sử mượn", command=self.action_check_reader_history).grid(row=0, column=2, padx=5, sticky=tk.W)

        ttk.Label(frm_top, text="Mã Sách (VD: S000001):").grid(row=1, column=0, padx=5, pady=4, sticky=tk.W)
        self.ent_b_book = ttk.Entry(frm_top, width=18)
        self.ent_b_book.insert(0, "S000001")
        self.ent_b_book.grid(row=1, column=1, padx=5, pady=4)

        bf = ttk.Frame(frm_top)
        bf.grid(row=1, column=2, padx=5, sticky=tk.W)
        ttk.Button(bf, text="1. Mượn Sách", command=self.action_borrow).pack(side=tk.LEFT, padx=3)
        ttk.Button(bf, text="2. Trả Sách (Gọi Queue)", command=lambda: self.action_return(False)).pack(side=tk.LEFT, padx=3)
        ttk.Button(bf, text="3. Báo Mất (Khóa thẻ)", command=lambda: self.action_return(True)).pack(side=tk.LEFT, padx=3)
        ttk.Button(bf, text="4. Đặt Trước (Enqueue)", command=self.action_reserve).pack(side=tk.LEFT, padx=3)
        ttk.Button(bf, text="Xem Hàng Đợi Sách Này", command=self.action_view_book_queue).pack(side=tk.LEFT, padx=3)

        self.lbl_reader_rule = ttk.Label(
            self.tab_borrow,
            text="Quy định: Chỉ cho mượn khi thẻ Hoạt động (1), đang mượn < 3 cuốn và KHÔNG có sách quá hạn (> 7 ngày).",
            font=("Segoe UI", 9, "bold"),
            foreground="#0055a5",
        )
        self.lbl_reader_rule.pack(anchor=tk.W, padx=15, pady=3)

        paned = ttk.PanedWindow(self.tab_borrow, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=12, pady=5)

        frm_left = ttk.LabelFrame(paned, text="Lịch sử mượn của độc giả (Danh sách liên kết kép MUONTRA)", padding=5)
        paned.add(frm_left, weight=3)

        cols_h = ("ma_sach", "ten_sach", "ngay_muon", "ngay_tra", "so_ngay", "trang_thai")
        self.hist_oldest_first = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            frm_left,
            text="Xem từ cũ đến mới (duyệt ngược từ tail theo prev)",
            variable=self.hist_oldest_first,
            command=self.action_check_reader_history,
        ).pack(anchor=tk.W, pady=(0, 3))
        self.tree_hist = ttk.Treeview(frm_left, columns=cols_h, show="headings", height=13)
        for c, h, w in zip(cols_h, ["Mã Sách", "Tên Sách", "Ngày Mượn", "Ngày Trả", "Giữ", "Trạng Thái"], [80, 210, 95, 95, 60, 140]):
            self.tree_hist.heading(c, text=h)
            self.tree_hist.column(c, width=w, anchor=tk.W if c == "ten_sach" else tk.CENTER)
        self.tree_hist.pack(fill=tk.BOTH, expand=True)

        frm_right = ttk.LabelFrame(paned, text="Hàng đợi đặt trước của sách (Queue FIFO)", padding=5)
        paned.add(frm_right, weight=2)

        self.lbl_queue_info = ttk.Label(frm_right, text="Nhập Mã Sách và nhấn 'Xem Hàng Đợi Sách Này'", foreground="#c0392b", font=("Segoe UI", 9, "bold"))
        self.lbl_queue_info.pack(anchor=tk.W, pady=3)

        cols_q = ("stt", "ma_the", "ho_ten", "ngay_dat")
        self.tree_queue = ttk.Treeview(frm_right, columns=cols_q, show="headings", height=11)
        for c, h, w in zip(cols_q, ["Vị Trí", "Mã Thẻ", "Họ Tên Độc Giả", "Ngày Đặt"], [65, 85, 160, 95]):
            self.tree_queue.heading(c, text=h)
            self.tree_queue.column(c, width=w, anchor=tk.CENTER)
        self.tree_queue.pack(fill=tk.BOTH, expand=True)

        ttk.Button(frm_right, text="Hủy đặt trước cho Mã Thẻ đang nhập", command=self.action_cancel_reserve).pack(pady=4)

    def setup_tab_overdue(self):
        frm_top = ttk.Frame(self.tab_overdue, padding=10)
        frm_top.pack(fill=tk.X, padx=10)
        ttk.Button(frm_top, text="Lọc & In DS Độc Giả Mượn Quá Hạn (> 7 ngày) - Sắp xếp giảm dần", command=self.action_load_overdue).pack(side=tk.LEFT, padx=5)
        self.lbl_overdue_cnt = ttk.Label(frm_top, text="", font=("Segoe UI", 10, "bold"), foreground="#c0392b")
        self.lbl_overdue_cnt.pack(side=tk.LEFT, padx=15)

        cols = ("ma_the", "ho_ten", "gioi_tinh", "ma_sach", "ten_sach", "ngay_muon", "qua_han")
        self.tree_overdue = ttk.Treeview(self.tab_overdue, columns=cols, show="headings", height=18)
        for c, h, w in zip(cols, ["Mã Thẻ", "Họ Tên Độc Giả", "Phái", "Mã Sách", "Tên Sách", "Ngày Mượn", "Số Ngày Quá Hạn"], [110, 200, 70, 100, 290, 110, 130]):
            self.tree_overdue.heading(c, text=h)
            self.tree_overdue.column(c, width=w, anchor=tk.W if c == "ten_sach" else tk.CENTER)
        self.tree_overdue.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

    def setup_tab_stats(self):
        frm = ttk.Frame(self.tab_stats, padding=15)
        frm.pack(fill=tk.X)
        ttk.Button(frm, text="Top 10 Sách Mượn Nhiều (Cột ngang)", command=self.action_top10).pack(side=tk.LEFT, padx=6)
        ttk.Button(frm, text="Lượt Mượn Theo Tháng (Đường)", command=lambda: plot_monthly_borrows(self.borrow_records) if self.borrow_records else None).pack(side=tk.LEFT, padx=6)
        ttk.Button(frm, text="Độ Dài Hàng Đợi Theo Thời Gian", command=lambda: plot_queue_length_over_time(self.queue_timeline)).pack(side=tk.LEFT, padx=6)
        ttk.Button(frm, text="Đếm Đệ Quy Sách Hết Bản (BST)", command=self.action_recursive_count).pack(side=tk.LEFT, padx=6)

        self.lbl_stats = ttk.Label(self.tab_stats, text="Nạp dữ liệu ở Tab 1 sau đó chọn các biểu đồ thống kê ở trên.", font=("Segoe UI", 11))
        self.lbl_stats.pack(pady=40)

    def setup_tab_bench(self):
        frm = ttk.Frame(self.tab_bench, padding=15)
        frm.pack(fill=tk.X)
        ttk.Button(frm, text="Chạy Thực Nghiệm So Sánh Tìm Kiếm (n = 1.000 -> 100.000) & Vẽ Biểu Đồ Log-Log", command=self.action_run_benchmark).pack(side=tk.LEFT, padx=10)
        self.txt_bench = tk.Text(self.tab_bench, height=18, font=("Consolas", 10), bg="#ffffff", fg="#1a2b4c")
        self.txt_bench.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

    def action_generate_csv(self):
        n = int(self.n_books_var.get())
        self.status_var.set(f"Đang sinh 4 file CSV (bao gồm cả queues.csv) với n = {n}...")
        self.root.update_idletasks()
        generate_library_csv(n_books=n, seed=42, output_dir="data")
        self.status_var.set(f"Đã sinh xong dữ liệu CSV trong thư mục data/ (n={n}).")
        messagebox.showinfo("Hoàn tất", f"Đã sinh dữ liệu CSV cho {n} đầu sách, {n//2} độc giả, {n*3} lượt mượn và hàng đợi đặt trước!")

    def action_load_data(self):
        b_path = os.path.join("data", "books.csv")
        r_path = os.path.join("data", "readers.csv")
        m_path = os.path.join("data", "borrows.csv")
        q_path = os.path.join("data", "queues.csv")

        if not os.path.exists(b_path):
            messagebox.showwarning("Thiếu dữ liệu", "Hãy nhấn 'Sinh CSV (Seed=42)' trước!")
            return

        self.status_var.set("Đang nạp dữ liệu vào BST, DSLK Kép và Hàng đợi Queue...")
        self.root.update_idletasks()

        self.books_sorted_id = []
        with open(b_path, mode="r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                self.books_sorted_id.append(Book(row["ma_sach"], row["ten_sach"], row["tac_gia"], row["the_loai"], row["nam_xb"], row["so_trang"], row["so_ban"], 0))

        # Mảng đã sắp theo mã để tìm nhị phân (không tin thứ tự trong tệp)
        self.books_sorted_id = merge_sort(self.books_sorted_id, key_fn=lambda b: b.ma_sach)

        # Nạp BST bằng bulk_insert (thứ tự xáo trộn, seed cố định) để cây không suy biến
        self.book_bst = BookBST()
        books_added, books_dup = load_books(self.book_bst, self.books_sorted_id)
        if books_dup:
            # Mã sách trùng bị BST từ chối: loại luôn khỏi các danh sách còn lại để các cấu trúc khớp nhau
            seen = set()
            unique_books = []
            for b in self.books_sorted_id:
                if b.ma_sach not in seen:
                    seen.add(b.ma_sach)
                    unique_books.append(b)
            self.books_sorted_id = unique_books

        self.books_unsorted = self.books_sorted_id[:]
        random.Random(42).shuffle(self.books_unsorted)

        readers_raw = []
        with open(r_path, mode="r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                readers_raw.append(ReaderCard(row["ma_the"], row["ho"], row["ten"], row["gioi_tinh"], row["trang_thai"]))
        self.reader_bst = ReaderBST()
        readers_added, readers_dup = load_readers(self.reader_bst, readers_raw)

        self.borrow_records = []
        with open(m_path, mode="r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                cid, bid, m_dt, r_dt, st = int(row["ma_the"]), row["ma_sach"], row["ngay_muon"], row["ngay_tra"], int(row["trang_thai"])
                self.borrow_records.append((cid, bid, m_dt, r_dt, st))
                book = binary_search_by_id(self.books_sorted_id, bid)
                if book:
                    book.luot_muon += 1
                    reader = self.reader_bst.search(cid)
                    if reader:
                        reader.muon_tra.insert_first(bid, book.ten_sach, m_dt, r_dt, st)

        total_queued = 0
        if os.path.exists(q_path):
            with open(q_path, mode="r", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    book = binary_search_by_id(self.books_sorted_id, row["ma_sach"])
                    if book and book.waitlist.enqueue(int(row["ma_the"]), row["ngay_dat"]):
                        total_queued += 1

        self._refresh_books_table(self.books_sorted_id)
        self._refresh_readers_table("id")
        self.status_var.set(
            f"Nạp thành công {books_added} sách ({books_dup} mã trùng bị từ chối), "
            f"{readers_added} độc giả ({readers_dup} mã thẻ trùng bị từ chối), "
            f"{len(self.borrow_records)} lượt mượn và {total_queued} lượt đặt trước trong Queue."
        )

    def action_sort_books(self, mode):
        if not self.books_unsorted:
            return
        t0 = time.perf_counter()
        if mode == "genre_name":
            res = merge_sort(self.books_unsorted, key_fn=lambda b: (b.the_loai.lower(), b.ten_sach.lower()))
        elif mode == "borrows":
            res = merge_sort(self.books_unsorted, key_fn=lambda b: b.luot_muon, reverse=True)
        else:
            res = merge_sort(self.books_unsorted, key_fn=lambda b: b.waitlist.size, reverse=True)
        ms = (time.perf_counter() - t0) * 1000
        self._refresh_books_table(res)
        self.status_var.set(f"Sắp xếp {len(res)} sách bằng Merge Sort mất {ms:.2f} ms.")
        
    def action_delete_book(self):
        sel = self.tree_books.selection()
        ma_sach = self.tree_books.item(sel[0], "values")[0] if sel else self.search_entry.get().strip()
        b = self.book_bst.search(ma_sach)
        if not b:
            messagebox.showwarning("Chưa chọn sách", "Hãy bấm chọn 1 dòng sách trong bảng (hoặc nhập Mã sách vào ô Từ khóa) để xóa!")
            return
        if not b.waitlist.is_empty() or any(r.muon_tra.find_active_book(ma_sach) for r in self.reader_bst.inorder_by_id()):
            messagebox.showwarning("Không thể xóa", f"Sách '{b.ma_sach}' đang có độc giả mượn hoặc đang có hàng đợi đặt trước!")
            return
        if not messagebox.askyesno("Xác nhận xóa", f"Bạn có chắc muốn xóa đầu sách '{b.ma_sach} - {b.ten_sach}' khỏi cây BST?"):
            return

        self.book_bst.delete(ma_sach)
        self.books_unsorted = [x for x in self.books_unsorted if x.ma_sach != ma_sach]
        self.books_sorted_id = [x for x in self.books_sorted_id if x.ma_sach != ma_sach]
        self._refresh_books_table(self.books_sorted_id)
        self.status_var.set(f"Đã xóa đầu sách {ma_sach} khỏi cây BST.") 

    def action_bst_inorder(self):
        if self.book_bst.root:
            self._refresh_books_table(self.book_bst.inorder_traversal())

    def action_search_book(self):
        kw = self.search_entry.get().strip()
        if not kw or not self.books_sorted_id:
            return
        t0 = time.perf_counter()
        mode = self.search_mode.get()
        res = []
        if mode == "bst_id":
            b = self.book_bst.search(kw)
            if b: res = [b]
        elif mode == "bin_id":
            b = binary_search_by_id(self.books_sorted_id, kw)
            if b: res = [b]
        else:
            res = linear_search_substring(self.books_unsorted, kw)
        ms = (time.perf_counter() - t0) * 1000
        self.lbl_search_time.config(text=f"{ms:.4f} ms ({len(res)} KQ)")
        self._refresh_books_table(res)

    def action_add_reader(self):
        ho, ten, gioi_tinh = self.ent_r_ho.get().strip(), self.ent_r_ten.get().strip(), self.cb_r_gioi_tinh.get()
        if not ho or not ten:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập Họ và Tên!")
            return
        st = 1 if self.cb_r_status.get().startswith("1") else 0
        cid = self.reader_bst.generate_unique_id()
        if not self.reader_bst.insert(ReaderCard(cid, ho, ten, gioi_tinh, st)):
            messagebox.showerror("Lỗi", f"Mã thẻ {cid} đã tồn tại, không thể thêm!")
            return
        self._refresh_readers_table("id")
        messagebox.showinfo("Thành công", f"Đã tạo thẻ độc giả mới với Mã tự động: {cid}")

    def action_edit_reader(self):
        r = self.reader_bst.search(self.ent_r_id.get().strip())
        if not r:
            messagebox.showerror("Lỗi", "Không tìm thấy Mã thẻ!")
            return
        r.ho = self.ent_r_ho.get().strip()
        r.ten = self.ent_r_ten.get().strip()
        r.gioi_tinh = self.cb_r_gioi_tinh.get()
        r.trang_thai = 1 if self.cb_r_status.get().startswith("1") else 0
        self._refresh_readers_table("id")
        messagebox.showinfo("Thành công", "Đã cập nhật thẻ độc giả!")

    def action_delete_reader(self):
        r = self.reader_bst.search(self.ent_r_id.get().strip())
        if not r:
            messagebox.showerror("Lỗi", "Không tìm thấy Mã thẻ!")
            return
        if len(r.muon_tra.get_active_borrows()) > 0:
            messagebox.showwarning("Không thể xóa", "Độc giả đang mượn sách, không thể xóa thẻ!")
            return
        self.reader_bst.delete(r.ma_the)
        self._refresh_readers_table("id")
        messagebox.showinfo("Thành công", f"Đã xóa thẻ {r.ma_the} khỏi cây BST.")

    def action_find_reader(self):
        r = self.reader_bst.search(self.ent_find_reader.get().strip())
        if not r:
            messagebox.showinfo("Kết quả", "Không tìm thấy độc giả này trên cây BST!")
            return
        for item in self.tree_readers.get_children():
            self.tree_readers.delete(item)
        st_str = "1 - Hoạt động" if r.trang_thai == 1 else "0 - Bị khóa"
        self.tree_readers.insert("", tk.END, values=(r.ma_the, r.ho, r.ten, r.gioi_tinh, st_str, len(r.muon_tra.get_active_borrows())))

    def _check_eligibility(self, reader):
        if reader.trang_thai == 0:
            return False, "Thẻ độc giả đang BỊ KHÓA (trạng thái = 0)!"
        actives = reader.muon_tra.get_active_borrows()
        if len(actives) >= 3:
            return False, "Đã mượn tối đa 3 cuốn sách!"
        now = datetime.now()
        for node in actives:
            days = (now - datetime.strptime(node.ngay_muon, "%Y-%m-%d")).days
            if days > 7:
                return False, f"Đang giữ sách '{node.ma_sach}' quá hạn ({days} ngày > 7 ngày)!"
        return True, "Đủ điều kiện mượn sách."

    def action_check_reader_history(self):
        for item in self.tree_hist.get_children():
            self.tree_hist.delete(item)
        r = self.reader_bst.search(self.ent_b_reader.get().strip())
        if not r:
            self.lbl_reader_rule.config(text="Không tìm thấy Mã Thẻ Độc Giả!", foreground="#c0392b")
            return
        ok, msg = self._check_eligibility(r)
        self.lbl_reader_rule.config(
            text=f"Độc giả: {r.ho} {r.ten} ({r.gioi_tinh}) | {msg}",
            foreground="#16a34a" if ok else "#c0392b",
        )
        now = datetime.now()
        st_map = {0: "0 - Đang mượn", 1: "1 - Đã trả", 2: "2 - Làm mất"}
        curr = r.muon_tra.head
        while curr:
            end_dt = datetime.strptime(curr.ngay_tra, "%Y-%m-%d") if curr.ngay_tra else now
            days = (end_dt - datetime.strptime(curr.ngay_muon, "%Y-%m-%d")).days
            self.tree_hist.insert("", tk.END, values=(curr.ma_sach, curr.ten_sach, curr.ngay_muon, curr.ngay_tra, f"{days}d", st_map[curr.trang_thai]))
            curr = curr.next

    def action_view_book_queue(self):
        for item in self.tree_queue.get_children():
            self.tree_queue.delete(item)
        b = self.book_bst.search(self.ent_b_book.get().strip())
        if not b:
            self.lbl_queue_info.config(text="Không tìm thấy Mã Sách!")
            return
        self.lbl_queue_info.config(text=f"Sách {b.ma_sach} (Còn {b.so_ban} bản) | Đang chờ: {b.waitlist.size} người")
        curr = b.waitlist.head
        pos = 1
        while curr:
            r = self.reader_bst.search(curr.ma_the)
            full_name = f"{r.ho} {r.ten}" if r else "N/A"
            self.tree_queue.insert("", tk.END, values=(f"#{pos}", curr.ma_the, full_name, curr.ngay_dat))
            curr = curr.next
            pos += 1

    def action_borrow(self):
        r = self.reader_bst.search(self.ent_b_reader.get().strip())
        b = self.book_bst.search(self.ent_b_book.get().strip())
        if not r or not b:
            messagebox.showerror("Lỗi", "Mã thẻ độc giả hoặc Mã sách không tồn tại!")
            return
        ok, msg = self._check_eligibility(r)
        if not ok:
            messagebox.showwarning("Từ chối mượn sách", msg)
            return
        if b.so_ban <= 0:
            ans = messagebox.askyesno(
                "Sách đã hết bản",
                f"Sách '{b.ten_sach}' hiện đã hết bản (so_ban = 0).\nBạn có muốn đưa độc giả {r.ho} {r.ten} vào hàng đợi đặt trước không?",
            )
            if ans:
                self.action_reserve()
            return
        b.so_ban -= 1
        b.luot_muon += 1
        today = datetime.now().strftime("%Y-%m-%d")
        r.muon_tra.insert_first(b.ma_sach, b.ten_sach, today, "", 0)
        self.action_check_reader_history()
        self._refresh_books_table(self.books_sorted_id)
        messagebox.showinfo("Thành công", f"Độc giả {r.ho} {r.ten} đã mượn '{b.ten_sach}'.")

    def action_return(self, is_lost):
        r = self.reader_bst.search(self.ent_b_reader.get().strip())
        b = self.book_bst.search(self.ent_b_book.get().strip())
        if not r or not b:
            messagebox.showerror("Lỗi", "Mã thẻ hoặc Mã sách không tồn tại!")
            return
        node = r.muon_tra.find_active_book(b.ma_sach)
        if not node:
            messagebox.showwarning("Không hợp lệ", "Độc giả hiện không mượn cuốn sách này!")
            return
        today = datetime.now().strftime("%Y-%m-%d")
        node.ngay_tra = today
        if is_lost:
            node.trang_thai = 2
            r.trang_thai = 0
            messagebox.showwarning("Báo mất sách", f"Đã ghi nhận làm mất sách '{b.ma_sach}' và KHÓA thẻ {r.ma_the}!")
        else:
            node.trang_thai = 1
            b.so_ban += 1
            if not b.waitlist.is_empty():
                nxt = b.waitlist.dequeue()
                nxt_reader = self.reader_bst.search(nxt.ma_the)
                nxt_name = f"{nxt_reader.ho} {nxt_reader.ten}" if nxt_reader else ""
                self.queue_timeline.append((f"Trả ({len(self.queue_timeline)})", b.waitlist.size))
                messagebox.showinfo(
                    "Gọi đầu hàng đợi",
                    f"Đã trả sách '{b.ten_sach}'!\nGọi người đứng đầu hàng đợi: Mã thẻ {nxt.ma_the} ({nxt_name}) đến nhận sách!\n(Còn {b.waitlist.size} người đang chờ)",
                )
            else:
                messagebox.showinfo("Thành công", f"Đã trả sách '{b.ten_sach}' thành công!")
        self.action_check_reader_history()
        self.action_view_book_queue()
        self._refresh_books_table(self.books_sorted_id)
        self._refresh_readers_table("id")

    def action_reserve(self):
        r = self.reader_bst.search(self.ent_b_reader.get().strip())
        b = self.book_bst.search(self.ent_b_book.get().strip())
        if not r or not b:
            messagebox.showerror("Lỗi", "Mã thẻ hoặc Mã sách không tồn tại!")
            return
        if b.so_ban > 0:
            messagebox.showinfo("Còn sách", "Sách vẫn còn bản trong kho, bạn có thể mượn trực tiếp!")
            return
        today = datetime.now().strftime("%Y-%m-%d")
        if b.waitlist.enqueue(r.ma_the, today):
            self.queue_timeline.append((f"Đặt ({len(self.queue_timeline)})", b.waitlist.size))
            self._refresh_books_table(self.books_sorted_id)
            self.action_view_book_queue()
            messagebox.showinfo("Đặt trước thành công", f"Đã đưa mã thẻ {r.ma_the} vào cuối Queue (Vị trí chờ: #{b.waitlist.size}).")
        else:
            messagebox.showwarning("Trùng lặp", "Độc giả này đã có tên trong hàng đợi của sách rồi!")

    def action_cancel_reserve(self):
        b = self.book_bst.search(self.ent_b_book.get().strip())
        try:
            target_cid = int(self.ent_b_reader.get().strip())
        except ValueError:
            messagebox.showerror("Lỗi", "Nhập Mã Thẻ hợp lệ để hủy đặt trước!")
            return
        if not b or b.waitlist.is_empty():
            return
        curr, prev = b.waitlist.head, None
        while curr:
            if curr.ma_the == target_cid:
                if prev is None:
                    b.waitlist.head = curr.next
                else:
                    prev.next = curr.next
                if curr == b.waitlist.tail:
                    b.waitlist.tail = prev
                b.waitlist.size -= 1
                self.queue_timeline.append((f"Hủy ({len(self.queue_timeline)})", b.waitlist.size))
                self.action_view_book_queue()
                self._refresh_books_table(self.books_sorted_id)
                messagebox.showinfo("Đã hủy", f"Đã xóa mã thẻ {target_cid} khỏi hàng đợi sách {b.ma_sach}.")
                return
            prev, curr = curr, curr.next
        messagebox.showinfo("Không tìm thấy", f"Mã thẻ {target_cid} không nằm trong hàng đợi của sách {b.ma_sach}.")

    def action_load_overdue(self):
        for item in self.tree_overdue.get_children():
            self.tree_overdue.delete(item)
        now = datetime.now()
        overdue_items = []
        for r in self.reader_bst.inorder_by_id():
            for node in r.muon_tra.get_active_borrows():
                days = (now - datetime.strptime(node.ngay_muon, "%Y-%m-%d")).days
                if days > 7:
                    overdue_items.append((r.ma_the, f"{r.ho} {r.ten}", r.gioi_tinh, node.ma_sach, node.ten_sach, node.ngay_muon, days - 7))
        overdue_sorted = merge_sort(overdue_items, key_fn=lambda x: x[6], reverse=True)
        for row in overdue_sorted[:500]:
            self.tree_overdue.insert("", tk.END, values=(row[0], row[1], row[2], row[3], row[4], row[5], f"{row[6]} ngày"))
        self.lbl_overdue_cnt.config(text=f"Tổng cộng: {len(overdue_sorted)} lượt mượn đang quá hạn (> 7 ngày)")

    def action_top10(self):
        if not self.books_unsorted:
            return
        plot_top10_books(self.books_unsorted)   # bên trong gọi top_n_borrowed(..., 10)

    def action_recursive_count(self):
        if not self.book_bst.root:
            return
        out_cnt = self.book_bst.count_condition(lambda b: b.so_ban == 0)
        msg = f"Kết quả duyệt đệ quy BST: Có {out_cnt} đầu sách hiện đã hết bản (so_ban == 0)."
        self.lbl_stats.config(text=msg)
        messagebox.showinfo("Đếm đệ quy BST", msg)

    def action_run_benchmark(self):
        self.txt_bench.delete("1.0", tk.END)
        self.txt_bench.insert(tk.END, "Đang chạy thực nghiệm trên 8 mốc kích thước tăng gấp đôi (1.000 -> 128.000, đo 5 lần lấy Min)...\n\n")
        self.root.update_idletasks()
        rep = run_search_benchmark_and_plot()
        self.txt_bench.insert(tk.END, rep + "\n\nĐã xuất biểu đồ Log-Log!")


if __name__ == "__main__":
    root = tk.Tk()
    app = UnifiedLibraryApp(root)
    root.mainloop()
