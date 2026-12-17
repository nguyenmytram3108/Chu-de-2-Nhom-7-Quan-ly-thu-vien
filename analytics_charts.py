import random
import time
import matplotlib.pyplot as plt
from data_structures import Book, BookBST, top_n_borrowed, linear_search_by_id, binary_search_by_id

plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def _measure_min_avg_ms(search_fn, queries, repeats=5):
    """Đo thời gian thực thi `repeats` lần (mặc định 5 lần) và lấy giá trị nhỏ nhất (ms / 1 truy vấn)
    theo đúng yêu cầu Mục 4.3 của đề cương BTL."""
    best_total_sec = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        for q in queries:
            search_fn(q)
        elapsed = time.perf_counter() - t0
        if elapsed < best_total_sec:
            best_total_sec = elapsed
    return (best_total_sec / len(queries)) * 1000


def run_search_benchmark_and_plot(
    sizes=(1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000),
    n_queries=500,
    repeats=5,
    seed=42,
):
    rng = random.Random(seed)
    t_unsorted, t_binary, t_bst = [], [], []
    log_lines = [
        f"Cấu hình đo: Seed = {seed} | Số truy vấn/lần = {n_queries} | Lặp {repeats} lần lấy MIN\n"
        + "-" * 86
    ]

    for n in sizes:
        # 1. Tạo danh sách sách đã sắp xếp theo mã tăng dần
        books_sorted = [
            Book(f"S{i:06d}", f"Sách mẫu {i}", f"Tác giả {i % 50}", "Tin học", 2024, 300, 5)
            for i in range(1, n + 1)
        ]

        # 2. Mảng chưa sắp xếp (xáo trộn với seed cố định)
        books_unsorted = books_sorted[:]
        rng.shuffle(books_unsorted)

        # 3. Xây dựng cây BST bằng bulk_insert (xáo trộn seed cố định chống suy biến)
        bst = BookBST()
        bst.bulk_insert(books_sorted, seed=seed)

        # 4. Sinh tập truy vấn gồm cả mã có thật (90%) và mã không tồn tại (10%)
        queries = [f"S{rng.randint(1, int(n * 1.1)):06d}" for _ in range(n_queries)]

        # 5. Đo 5 lần lấy MIN cho từng cấu trúc dữ liệu
        min_unsorted = _measure_min_avg_ms(
            lambda q: linear_search_by_id(books_unsorted, q), queries, repeats=repeats
        )
        min_binary = _measure_min_avg_ms(
            lambda q: binary_search_by_id(books_sorted, q), queries, repeats=repeats
        )
        min_bst = _measure_min_avg_ms(
            lambda q: bst.search(q), queries, repeats=repeats
        )

        t_unsorted.append(min_unsorted)
        t_binary.append(min_binary)
        t_bst.append(min_bst)
        log_lines.append(
            f"n = {n:<7} | Linear (chưa sắp): {min_unsorted:8.4f} ms | "
            f"Binary (đã sắp): {min_binary:8.5f} ms | BST: {min_bst:8.5f} ms"
        )

    plt.figure(figsize=(8.8, 5.4))
    plt.loglog(sizes, t_unsorted, marker="o", linewidth=2, color="#dc2626", label="Mảng chưa sắp - Linear O(n)")
    plt.loglog(sizes, t_binary, marker="s", linewidth=2, color="#2563eb", label="Mảng đã sắp - Binary O(log n)")
    plt.loglog(sizes, t_bst, marker="^", linewidth=2, color="#16a34a", label="Cây BST - O(log n)")
    plt.title(f"So sánh thời gian tìm kiếm theo mã (Biểu đồ Log–Log, Min {repeats} lần đo)", fontsize=12, fontweight="bold")
    plt.xlabel("Kích thước dữ liệu n (tăng gấp đôi) [thang log]")
    plt.ylabel("Thời gian nhỏ nhất 1 truy vấn (ms) [thang log]")
    plt.grid(True, which="both", linestyle="--", alpha=0.6)
    plt.legend()
    plt.tight_layout()
    plt.show()
    return "\n".join(log_lines)


def plot_top10_books(books_list):
    # Dùng chung hàm top_n_borrowed (merge sort giảm dần theo lượt mượn, lấy 10 đầu) với phần còn lại của chương trình
    top10 = top_n_borrowed(books_list, 10)
    top10.reverse()   # barh vẽ từ dưới lên nên đảo để sách nhiều nhất nằm trên cùng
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