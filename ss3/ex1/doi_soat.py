"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    code = code_text.strip().upper()

    if not code.startswith("VP") or not len(code) >= 6 or not code[2:].isdigit():
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")

    for item in book:
        if code == item[0]:
            raise ValueError(f"Mã {code} đã có trong sổ")

    amt_str = amount_text.strip()
    try:
        amount = int(amt_str)
    except ValueError:
        raise ValueError("Số tiền phải là số nguyên dương") from None
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")
        
    tx = [code, amount]
    book.append(tx)

    return tx
        
def summary(book):
    """(số giao dịch, tổng tiền)."""
    total = 0
    for item in book:
        total += item[1]

    return (len(book), total)

def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    # Dò từng giao dịch trong toàn bộ sổ còn lại.
    only_sys = []
    only_bank = []
    diff = []

    for s in system:
        found = False
        for b in bank:
            if s[0] == b[0]:
                found = True
                if s[1] != b[1]:
                    diff.append((s[0], s[1], b[1]))
                break
        if not found:
            only_sys.append(s[0])

    for b in bank:
        found = False
        for s in system:
            if b[0] == s[0]:
                found = True
                break
        if not found:
            only_bank.append(b[0])

    only_sys.sort()
    only_bank.sort()
    diff.sort()
    return(only_sys, only_bank, diff)

def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    sys_sorted = sorted(system)
    bank_sorted = sorted(bank)
    only_sys = []
    only_bank = []
    diff = []

    i = 0
    j = 0
    while i < len(sys_sorted) and j < len(bank_sorted):
        s_code, s_amt = sys_sorted[i]
        b_code, b_amt = bank_sorted[j]

        if s_code == b_code:
            if s_amt != b_amt:
                diff.append((s_code, s_amt, b_amt))
            i += 1
            j += 1
        elif s_code < b_code:
            only_sys.append(s_code)
            i += 1
        elif s_code > b_code:
            only_bank.append(b_code)
            j += 1

    # Khi một sổ hết, phần còn lại chỉ có trong sổ kia.
    while i < len(sys_sorted):
        only_sys.append(sys_sorted[i][0])
        i += 1
    while j < len(bank_sorted):
        only_bank.append(bank_sorted[j][0])
        j += 1
    return only_sys, only_bank, diff
def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    rows = []
    for n in sizes:
        system, bank = make_big_books(n)
        ms_v1 = timeit.timeit(lambda: reconcile_v1(system, bank), number=number) * 1000 / number
        ms_v2 = timeit.timeit(lambda: reconcile_v2(system, bank), number=number) * 1000 / number
        rows.append((n, ms_v1, ms_v2))
    return rows
