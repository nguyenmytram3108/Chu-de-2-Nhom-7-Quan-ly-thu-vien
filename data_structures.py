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

    def insert(self, book):
        if not self.root:
            self.root = BookBSTNode(book)
        else:
            self._insert_rec(self.root, book)

    def _insert_rec(self, node, book):
        if book.ma_sach < node.book.ma_sach:
            if not node.left:
                node.left = BookBSTNode(book)
            else:
                self._insert_rec(node.left, book)
        elif book.ma_sach > node.book.ma_sach:
            if not node.right:
                node.right = BookBSTNode(book)
            else:
                self._insert_rec(node.right, book)
        else:
            node.book = book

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

    def generate_unique_id(self):
        while True:
            cid = random.randint(100000, 999999)
            if self.search(cid) is None:
                return cid

    def insert(self, reader):
        if not self.root:
            self.root = ReaderBSTNode(reader)
        else:
            self._insert_rec(self.root, reader)

    def _insert_rec(self, node, reader):
        if reader.ma_the < node.reader.ma_the:
            if not node.left:
                node.left = ReaderBSTNode(reader)
            else:
                self._insert_rec(node.left, reader)
        elif reader.ma_the > node.reader.ma_the:
            if not node.right:
                node.right = ReaderBSTNode(reader)
            else:
                self._insert_rec(node.right, reader)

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

def linear_search_substring(books_list, keyword):
    kw = keyword.lower().strip()
    return [b for b in books_list if kw in b.ten_sach.lower()]