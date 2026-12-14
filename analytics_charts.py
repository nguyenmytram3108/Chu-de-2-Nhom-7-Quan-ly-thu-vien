import random
import time
import matplotlib.pyplot as plt
from data_structures import Book, BookBST, merge_sort, linear_search_by_id, binary_search_by_id

plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

def run_search_benchmark_and_plot(sizes=(1000, 5000, 10000, 50000, 100000), n_queries=500):
    random.seed(42)
    t_unsorted, t_binary, t_bst = [], [], []
    log_lines = []

    for n in sizes:
        books_sorted = [
            Book(f"S{i:06d}", f"Sách mẫu {i}", f"Tác giả {i%50}", "Tin học", 2024, 300, 5)
            for i in range(1, n + 1)
        ]
        books_unsorted = books_sorted[:]
        random.shuffle(books_unsorted)

        bst = BookBST()
        for b in books_unsorted:
            bst.insert(b)

        queries = [f"S{random.randint(1, int(n * 1.1)):06d}" for _ in range(n_queries)]

        t0 = time.perf_counter()
        for q in queries:
            linear_search_by_id(books_unsorted, q)
        avg_unsorted = ((time.perf_counter() - t0) / n_queries) * 1000

        t0 = time.perf_counter()
        for q in queries:
            binary_search_by_id(books_sorted, q)
        avg_binary = ((time.perf_counter() - t0) / n_queries) * 1000

        t0 = time.perf_counter()
        for q in queries:
            bst.search(q)
        avg_bst = ((time.perf_counter() - t0) / n_queries) * 1000

        t_unsorted.append(avg_unsorted)
        t_binary.append(avg_binary)
        t_bst.append(avg_bst)
        log_lines.append(
            f"n = {n:<7} | Chưa sắp: {avg_unsorted:8.4f} ms | "
            f"Binary: {avg_binary:8.5f} ms | BST: {avg_bst:8.5f} ms"
        )

    plt.figure(figsize=(8.5, 5.2))
    plt.loglog(sizes, t_unsorted, marker="o", linewidth=2, color="#dc2626", label="Mảng chưa sắp - Linear O(n)")
    plt.loglog(sizes, t_binary, marker="s", linewidth=2, color="#2563eb", label="Mảng đã sắp - Binary O(log n)")
    plt.loglog(sizes, t_bst, marker="^", linewidth=2, color="#16a34a", label="Cây BST - O(log n)")
    plt.title("So sánh thời gian tìm kiếm theo mã (Biểu đồ Log–Log)", fontsize=12, fontweight="bold")
    plt.xlabel("Kích thước dữ liệu n [thang log]")
    plt.ylabel("Thời gian trung bình 1 truy vấn (ms) [thang log]")
    plt.grid(True, which="both", linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.show()
    return "\n".join(log_lines)

def plot_top10_books(books_list):
    sorted_books = merge_sort(books_list, key_fn=lambda b: b.luot_muon, reverse=True)
    top10 = sorted_books[:10]
    top10.reverse()
    labels = [f"{b.ma_sach} - {b.ten_sach[:26]}..." if len(b.ten_sach) > 26 else f"{b.ma_sach} - {b.ten_sach}" for b in top10]
    counts = [b.luot_muon for b in top10]

    plt.figure(figsize=(9, 5))
    bars = plt.barh(labels, counts, color="#0284c7")
    plt.title("Top 10 đầu sách có số lượt mượn nhiều nhất", fontsize=12, fontweight="bold")
    plt.xlabel("Tổng số lượt mượn")
    plt.grid(axis="x", linestyle="--", alpha=0.5)
    for bar in bars:
        w = bar.get_width()
        plt.text(w + max(counts) * 0.01, bar.get_y() + bar.get_height() / 2, f"{int(w)}", va="center", fontsize=9)
    plt.tight_layout()
    plt.show()

def plot_monthly_borrows(borrow_records):
    month_counts = [0] * 12
    for rec in borrow_records:
        parts = rec[2].split("-")
        if len(parts) >= 2 and 1 <= int(parts[1]) <= 12:
            month_counts[int(parts[1]) - 1] += 1
    months = [f"Tháng {i}" for i in range(1, 13)]
    plt.figure(figsize=(9, 4.8))
    plt.plot(months, month_counts, marker="o", linewidth=2.2, color="#7c3aed")
    plt.fill_between(months, month_counts, color="#7c3aed", alpha=0.12)
    plt.title("Số lượt mượn sách theo từng tháng trong năm", fontsize=12, fontweight="bold")
    plt.ylabel("Số lượt mượn")
    plt.xticks(rotation=30)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.show()

def plot_queue_length_over_time(queue_history):
    steps = [item[0] for item in queue_history]
    lengths = [item[1] for item in queue_history]
    plt.figure(figsize=(9, 4.8))
    plt.step(steps, lengths, where="post", marker="o", linewidth=2, color="#ea580c")
    plt.title("Biến động độ dài hàng đợi đặt trước theo thời gian", fontsize=12, fontweight="bold")
    plt.xlabel("Mốc sự kiện giao dịch")
    plt.ylabel("Số người chờ trong Queue")
    plt.yticks(range(0, max(lengths + [3]) + 2))
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.show()