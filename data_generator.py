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