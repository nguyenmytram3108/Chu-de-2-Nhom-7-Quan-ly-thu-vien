import random

# =========================================================================
# 1. HÀNG ĐỢI ĐẶT TRƯỚC (QUEUE FIFO) CHO MỖI ĐẦU SÁCH
# =========================================================================
class QueueNode:
    def __init__(self, ma_the, ngay_dat):
        self.ma_the = int(ma_the)
        self.ngay_dat = ngay_dat
        self.next = None

class ReservationQueue:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def is_empty(self):
        return self.head is None

    def enqueue(self, ma_the, ngay_dat):
        ma_the = int(ma_the)
        curr = self.head
        while curr:
            if curr.ma_the == ma_the:
                return False
            curr = curr.next
        new_node = QueueNode(ma_the, ngay_dat)
        if not self.tail:
            self.head = self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1
        return True

    def dequeue(self):
        if self.is_empty():
            return None
        node = self.head
        self.head = self.head.next
        if not self.head:
            self.tail = None
        self.size -= 1
        return node


# =========================================================================
# 2. ĐẦU SÁCH & CÂY NHỊ PHÂN TÌM KIẾM ĐẦU SÁCH (BOOK BST)
# =========================================================================
class Book:
    def __init__(self, ma_sach, ten_sach, tac_gia, the_loai, nam_xb, so_trang, so_ban, luot_muon=0):
        self.ma_sach = ma_sach      # Mã ISBN / Mã đầu sách (VD: S000001)
        self.ten_sach = ten_sach
        self.tac_gia = tac_gia
        self.the_loai = the_loai
        self.nam_xb = int(nam_xb)
        self.so_trang = int(so_trang)
        self.so_ban = int(so_ban)
        self.luot_muon = int(luot_muon)
        self.waitlist = ReservationQueue()

class BookBSTNode:
    def __init__(self, book):
        self.book = book
        self.left = None
        self.right = None

class BookBST:
    def __init__(self):
        self.root = None
        self.last_duplicates = 0

    def insert(self, book):
        """Thêm sách bằng vòng lặp (không đệ quy, nên không tràn ngăn xếp khi cây lệch).
        Trả về True nếu thêm mới; False nếu mã sách đã có (KHÔNG ghi đè)."""
        new_node = BookBSTNode(book)
        if not self.root:
            self.root = new_node
            return True
        curr = self.root
        while True:
            if book.ma_sach < curr.book.ma_sach:
                if not curr.left:
                    curr.left = new_node
                    return True
                curr = curr.left
            elif book.ma_sach > curr.book.ma_sach:
                if not curr.right:
                    curr.right = new_node
                    return True
                curr = curr.right
            else:
                return False

    def bulk_insert(self, books, seed=42):
        """Nạp nhiều sách theo thứ tự đã xáo trộn (seed cố định).
        Tệp sách ghi mã tăng dần; thêm đúng thứ tự đó sẽ làm cây suy biến thành
        danh sách (chiều cao n). Xáo trộn cho chiều cao cỡ log n.
        Trả về số sách được thêm mới."""
        order = list(books)
        random.Random(seed).shuffle(order)
        added = 0
        for b in order:
            if self.insert(b):
                added += 1
        self.last_duplicates = len(order) - added   # số mã trùng bị từ chối
        return added

    def search(self, ma_sach):
        curr = self.root
        while curr:
            if ma_sach == curr.book.ma_sach:
                return curr.book
            elif ma_sach < curr.book.ma_sach:
                curr = curr.left
            else:
                curr = curr.right
        return None

    def delete(self, ma_sach):
        self.root = self._delete_rec(self.root, ma_sach)

    def _delete_rec(self, node, ma_sach):
        if not node:
            return None
        if ma_sach < node.book.ma_sach:
            node.left = self._delete_rec(node.left, ma_sach)
        elif ma_sach > node.book.ma_sach:
            node.right = self._delete_rec(node.right, ma_sach)
        else:
            if not node.left:
                return node.right
            if not node.right:
                return node.left
            min_n = node.right
            while min_n.left:
                min_n = min_n.left
            node.book = min_n.book
            node.right = self._delete_rec(node.right, min_n.book.ma_sach)
        return node

    def inorder_traversal(self):
        res = []
        def _lnr(node):
            if node:
                _lnr(node.left)
                res.append(node.book)
                _lnr(node.right)
        _lnr(self.root)
        return res

    def count_condition(self, cond_fn):
        def _cnt(node):
            if not node:
                return 0
            return (1 if cond_fn(node.book) else 0) + _cnt(node.left) + _cnt(node.right)
        return _cnt(self.root)


# =========================================================================
# 3. DANH SÁCH LIÊN KẾT KÉP (DOUBLY LINKED LIST) LƯU MƯỢN/TRẢ CỦA ĐỘC GIẢ
# =========================================================================
class BorrowNode:
    def __init__(self, ma_sach, ten_sach, ngay_muon, ngay_tra="", trang_thai=0):
        self.ma_sach = ma_sach
        self.ten_sach = ten_sach
        self.ngay_muon = ngay_muon
        self.ngay_tra = ngay_tra
        self.trang_thai = int(trang_thai)  # 0: đang mượn, 1: đã trả, 2: làm mất sách
        self.prev = None
        self.next = None

class BorrowDoublyList:
    def __init__(self):
        self.head = None
        self.tail = None

    def insert_first(self, ma_sach, ten_sach, ngay_muon, ngay_tra="", trang_thai=0):
        node = BorrowNode(ma_sach, ten_sach, ngay_muon, ngay_tra, trang_thai)
        if not self.head:
            self.head = self.tail = node
        else:
            node.next = self.head
            self.head.prev = node
            self.head = node

    def insert_last(self, ma_sach, ten_sach, ngay_muon, ngay_tra="", trang_thai=0):
        """Thêm lượt mượn ở cuối danh sách, O(1) nhờ con trỏ tail."""
        node = BorrowNode(ma_sach, ten_sach, ngay_muon, ngay_tra, trang_thai)
        if not self.tail:
            self.head = self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node

    def history_newest_first(self):
        """Lịch sử từ mới đến cũ: duyệt xuôi từ head theo next."""
        res = []
        curr = self.head
        while curr:
            res.append(curr)
            curr = curr.next
        return res

    def history_oldest_first(self):
        """Lịch sử từ cũ đến mới: duyệt ngược từ tail theo prev (dùng được nhờ danh sách kép)."""
        res = []
        curr = self.tail
        while curr:
            res.append(curr)
            curr = curr.prev
        return res

    def remove_node(self, node):
        """Xóa một nút đã biết vị trí trong O(1) nhờ prev và next."""
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = node.next = None

    def get_active_borrows(self):
        res = []
        curr = self.head
        while curr:
            if curr.trang_thai == 0:
                res.append(curr)
            curr = curr.next
        return res

    def find_active_book(self, ma_sach):
        curr = self.head
        while curr:
            if curr.ma_sach == ma_sach and curr.trang_thai == 0:
                return curr
            curr = curr.next
        return None


# =========================================================================
# 4. THẺ ĐỘC GIẢ & CÂY NHỊ PHÂN TÌM KIẾM ĐỘC GIẢ (READER BST - KHÓA MATHE)
# =========================================================================
class ReaderCard:
    def __init__(self, ma_the, ho, ten, gioi_tinh, trang_thai=1):
        self.ma_the = int(ma_the)          # Số nguyên ngẫu nhiên không trùng
        self.ho = ho
        self.ten = ten
        self.gioi_tinh = gioi_tinh                   # 'Nam' hoặc 'Nữ'
        self.trang_thai = int(trang_thai)  # 0: bị khóa, 1: đang hoạt động
        self.muon_tra = BorrowDoublyList()

class ReaderBSTNode:
    def __init__(self, reader):
        self.reader = reader
        self.left = None
        self.right = None

class ReaderBST:
    def __init__(self):
        self.root = None
        self.last_duplicates = 0

    def generate_unique_id(self):
        while True:
            cid = random.randint(100000, 999999)
            if self.search(cid) is None:
                return cid

    def insert(self, reader):
        """Thêm thẻ bằng vòng lặp. Trả về True nếu thêm mới; False nếu mã thẻ đã có
        (không ghi đè, cùng quy tắc với BookBST)."""
        new_node = ReaderBSTNode(reader)
        if not self.root:
            self.root = new_node
            return True
        curr = self.root
        while True:
            if reader.ma_the < curr.reader.ma_the:
                if not curr.left:
                    curr.left = new_node
                    return True
                curr = curr.left
            elif reader.ma_the > curr.reader.ma_the:
                if not curr.right:
                    curr.right = new_node
                    return True
                curr = curr.right
            else:
                return False

    def bulk_insert(self, readers, seed=42):
        """Nạp nhiều thẻ theo thứ tự đã xáo trộn (seed cố định). Trả về số thẻ được thêm."""
        order = list(readers)
        random.Random(seed).shuffle(order)
        added = 0
        for r in order:
            if self.insert(r):
                added += 1
        self.last_duplicates = len(order) - added   # số mã thẻ trùng bị từ chối
        return added

    def search(self, ma_the):
        try:
            ma_the = int(ma_the)
        except ValueError:
            return None
        curr = self.root
        while curr:
            if ma_the == curr.reader.ma_the:
                return curr.reader
            elif ma_the < curr.reader.ma_the:
                curr = curr.left
            else:
                curr = curr.right
        return None

    def delete(self, ma_the):
        self.root = self._delete_rec(self.root, int(ma_the))

    def _delete_rec(self, node, ma_the):
        if not node:
            return None
        if ma_the < node.reader.ma_the:
            node.left = self._delete_rec(node.left, ma_the)
        elif ma_the > node.reader.ma_the:
            node.right = self._delete_rec(node.right, ma_the)
        else:
            if not node.left:
                return node.right
            if not node.right:
                return node.left
            min_n = node.right
            while min_n.left:
                min_n = min_n.left
            node.reader = min_n.reader
            node.right = self._delete_rec(node.right, min_n.reader.ma_the)
        return node

    def inorder_by_id(self):
        res = []
        def _lnr(node):
            if node:
                _lnr(node.left)
                res.append(node.reader)
                _lnr(node.right)
        _lnr(self.root)
        return res


# =========================================================================
# 5. THUẬT TOÁN SẮP XẾP (MERGE SORT) & TÌM KIẾM TỰ CÀI ĐẶT
# =========================================================================
def merge_sort(items, key_fn, reverse=False):
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left = merge_sort(items[:mid], key_fn, reverse)
    right = merge_sort(items[mid:], key_fn, reverse)
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        cond = (key_fn(left[i]) >= key_fn(right[j])) if reverse else (key_fn(left[i]) <= key_fn(right[j]))
        if cond:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged

def linear_search_by_id(books_list, target_id):
    for b in books_list:
        if b.ma_sach == target_id:
            return b
    return None

def binary_search_by_id(sorted_books, target_id):
    left, right = 0, len(sorted_books) - 1
    while left <= right:
        mid = (left + right) // 2
        if sorted_books[mid].ma_sach == target_id:
            return sorted_books[mid]
        elif sorted_books[mid].ma_sach < target_id:
            left = mid + 1
        else:
            right = mid - 1
    return None

def contains_substring(text, pattern):
    """So khớp chuỗi con tự cài đặt (không dùng toán tử `in`): với mỗi vị trí i trong text,
    so từng ký tự với pattern. Thời gian O(len(text) * len(pattern)) xấu nhất."""
    n, m = len(text), len(pattern)
    if m == 0:
        return True
    for i in range(n - m + 1):
        j = 0
        while j < m and text[i + j] == pattern[j]:
            j += 1
        if j == m:
            return True
    return False

def linear_search_substring(books_list, keyword):
    kw = keyword.lower().strip()
    return [b for b in books_list if contains_substring(b.ten_sach.lower(), kw)]

def top_n_borrowed(books, n=10):
    """Top n sách mượn nhiều nhất: merge sort theo luot_muon giảm dần rồi lấy n phần tử đầu.
    O(N log N). Merge sort ổn định nên sách cùng lượt mượn giữ nguyên thứ tự ban đầu."""
    return merge_sort(list(books), lambda b: b.luot_muon, reverse=True)[:n]


def load_books(book_bst, books):
    """Nạp sách vào BST: LUÔN dùng bulk_insert (thứ tự xáo trộn, seed cố định), không gọi insert
    lần lượt theo thứ tự tệp. Trả về (số sách thêm mới, số mã trùng bị từ chối)."""
    added = book_bst.bulk_insert(books)
    return added, book_bst.last_duplicates


def load_readers(reader_bst, readers):
    """Nạp thẻ độc giả vào BST bằng bulk_insert. Trả về (số thẻ thêm mới, số mã thẻ trùng)."""
    added = reader_bst.bulk_insert(readers)
    return added, reader_bst.last_duplicates
