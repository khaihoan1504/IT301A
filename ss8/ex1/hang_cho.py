"""Hàng chờ phát nhạc: danh sách liên kết đơn, mỗi node giữ một chuỗi "MÃ_BÀI - TÊN_BÀI"."""


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class PlayQueue:
    def __init__(self):
        self.head = None    # bài sẽ phát tiếp theo
        self.tail = None    # bài cuối hàng chờ
        self.size = 0       # số bài đang chờ
        self._codes = set() # chỉ mục mã phụ; các bài vẫn nằm trong node liên kết

    def add_song(self, code, title):
        """Thêm một bài vào cuối hàng chờ. Trả về thông báo (xem đề, mục 2.1)."""
        code = code.strip().upper()
        title = title.strip()
        if code in self._codes:
            return f"Bài {code} đã có trong hàng chờ."
        node = Node(f"{code} - {title}")
        # Giữ mã riêng để không phải tách mã/tên từ chuỗi hiển thị.
        node.code = code
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self.size += 1
        self._codes.add(code)
        return f"Đã thêm: {node.value}"

    def play_next(self):
        """Lấy bài ở đầu hàng chờ ra để phát. Trả về thông báo (xem đề, mục 2.2)."""
        if self.head is None:
            return "Hàng chờ đang trống, không có bài để phát."
        node = self.head
        self.head = node.next
        if self.head is None:
            self.tail = None
        self.size -= 1
        self._codes.remove(node.code)
        node.next = None
        return f"Đang phát: {node.value}"

    def remove_song(self, code):
        """Bỏ bài có mã code khỏi hàng chờ. Trả về thông báo (xem đề, mục 2.3)."""
        code = code.strip().upper()
        previous = None
        current = self.head
        while current is not None:
            if current.code == code:
                if previous is None:
                    self.head = current.next
                else:
                    # Nối node đứng trước thẳng tới node đứng sau bài bị bỏ.
                    previous.next = current.next
                if current is self.tail:
                    self.tail = previous
                self.size -= 1
                self._codes.remove(code)
                current.next = None
                return f"Đã bỏ: {current.value}"
            previous = current
            current = current.next
        return f"Không tìm thấy bài {code} trong hàng chờ."

    def to_lines(self):
        """Trả về list các dòng hiển thị hàng chờ (xem đề, mục 2.4)."""
        if self.head is None:
            return ["Hàng chờ đang trống."]
        lines = []
        current = self.head
        position = 1
        while current is not None:
            lines.append(f"{position}. {current.value}")
            position += 1
            current = current.next
        return lines


if __name__ == "__main__":
    queue = PlayQueue()
    print(queue.add_song("ZM001", "Bình minh trên phố"))
    print(queue.add_song("  zm002 ", " Mưa đêm "))
    print(queue.add_song("ZM003", "Đường về nhà"))
    print(queue.add_song("zm001", "Bình minh trên phố"))
    print(queue.remove_song("ZM999"))
    print(queue.remove_song("zm003"))
    print(queue.add_song("ZM004", "Phố cũ"))
    for line in queue.to_lines():
        print(line)
    print("Số bài đang chờ:", queue.size)
    print(queue.play_next())
    print(queue.play_next())
    print(queue.play_next())
    print(queue.play_next())
    for line in queue.to_lines():
        print(line)
