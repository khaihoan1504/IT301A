"""Phần 2 (AI-1): tính tiền sạc theo bậc, bằng đệ quy."""

# Mỗi bậc: (số kWh của bậc, đơn giá đồng/kWh); bậc cuối không giới hạn (None).
BANG_GIA = [(10, 3500), (20, 4000), (None, 4500)]


def tien_sac(kwh, bang_gia=BANG_GIA):
    """Tiền sạc kwh (số nguyên >= 0) theo bảng giá bậc thang, tính bằng đệ quy trên bang_gia.
    Không dùng for, while, comprehension, sum(), map(), reduce().
    Ví dụ: tien_sac(35) = 10*3500 + 20*4000 + 5*4500 = 137500; tien_sac(0) = 0."""
    def tinh_tu_bac(con_lai, vi_tri):
        if con_lai == 0:
            return 0
        gioi_han, don_gia = bang_gia[vi_tri]
        if gioi_han is None or con_lai <= gioi_han:
            return con_lai * don_gia
        return gioi_han * don_gia + tinh_tu_bac(con_lai - gioi_han, vi_tri + 1)

    # Dùng chỉ số bậc để đệ quy mà không sao chép lát cắt bảng giá.
    return tinh_tu_bac(kwh, 0)


def dinh_dang_tien(so_tien):
    """Có sẵn. 137500 -> "137.500đ"."""
    return f"{so_tien:,}".replace(",", ".") + "đ"
