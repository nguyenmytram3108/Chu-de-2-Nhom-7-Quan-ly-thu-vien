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
        if self.hist_oldest_first.get():
            history = r.muon_tra.history_oldest_first()   # duyệt ngược từ tail theo prev
        else:
            history = r.muon_tra.history_newest_first()   # duyệt xuôi từ head theo next
        for curr in history:
            end_dt = datetime.strptime(curr.ngay_tra, "%Y-%m-%d") if curr.ngay_tra else now
            days = (end_dt - datetime.strptime(curr.ngay_muon, "%Y-%m-%d")).days
            self.tree_hist.insert("", tk.END, values=(curr.ma_sach, curr.ten_sach, curr.ngay_muon, curr.ngay_tra, f"{days}d", st_map[curr.trang_thai]))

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