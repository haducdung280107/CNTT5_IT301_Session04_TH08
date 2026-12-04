"""Nghiệp vụ gợi ý combo trong ngân sách cho quán Cơm Tấm Phúc Lộc Thọ trên GrabFood.

Thực đơn là list các món [mã món, tên món, giá (đồng)]. Một combo là một tập các món khác nhau (mỗi món nhiều nhất một phần),
không rỗng, tổng giá không vượt ngân sách. Các hàm liệt kê, đếm combo viết bằng ĐỆ QUY.
"""
from functools import lru_cache
import timeit

SAMPLE_MENU = [
    ["CT01", "Cơm tấm sườn", 55000], ["CT02", "Cơm tấm sườn bì chả", 69000], ["CT03", "Canh khổ qua", 25000],
    ["CT04", "Trà đá", 5000], ["CT05", "Chả trứng thêm", 15000], ["CT06", "Nước sâm", 18000], ["CT07", "Sườn thêm", 30000],
]


def make_menu():
    """Có sẵn. Trả về bản sao thực đơn mẫu."""
    return [m[:] for m in SAMPLE_MENU]


def make_big_prices(n):
    """Có sẵn. Giá n món giả lập (đồng)."""
    return [5000 + (k * 7919) % 60 * 1000 for k in range(n)]


def money(amount):
    """Có sẵn. 99000 -> "99.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def parse_budget(text):
    """Có sẵn. Ngân sách là số nguyên từ 10.000 đến 2.000.000; sai báo ValueError."""
    text = text.strip()
    if not text.isdigit() or not 10000 <= int(text) <= 2000000:
        raise ValueError("Ngân sách phải là số nguyên từ 10.000 đến 2.000.000")
    return int(text)


def _dem_v1(prices, budget, i, tong, co_mon):
    """Đệ quy xét chọn hoặc bỏ qua từng món để đếm combo khác rỗng có tổng <= budget."""
    if i == len(prices):
        if co_mon and tong <= budget:
            return 1
        return 0
    chon = _dem_v1(prices, budget, i + 1, tong + prices[i], True)
    bo = _dem_v1(prices, budget, i + 1, tong, co_mon)
    return chon + bo


def count_combos_v1(prices, budget):
    """Giải pháp 1. Số combo (tập món không rỗng) có tổng giá <= budget; prices là list giá. Không làm đổi prices."""
    return _dem_v1(prices, budget, 0, 0, False)


def count_combos_v2(prices, budget):
    """Giải pháp 2: cùng kết quả với giải pháp 1, cách làm khác, nhanh hơn rõ rệt khi ngân sách nhỏ so với thực đơn;
    40 món, ngân sách 200.000đ trong 1 giây. Không làm đổi prices."""
    so_mon = len(prices)
    ds_gia = tuple(prices)

    @lru_cache(maxsize=None)
    def _dem_nho(i, con_lai):
        if con_lai < 0 or i >= so_mon:
            return 0
        tong_cach = 0
        gia = ds_gia[i]
        if gia <= con_lai:
            tong_cach += 1 + _dem_nho(i + 1, con_lai - gia)
        tong_cach += _dem_nho(i + 1, con_lai)
        return tong_cach

    return _dem_nho(0, budget)


def _tot_hon(ds_moi, tong_moi, ds_cu, tong_cu):
    """So sánh 2 combo: tổng cao hơn -> ít món hơn -> chỉ số món nhỏ hơn."""
    if ds_cu is None:
        return True
    if tong_moi != tong_cu:
        return tong_moi > tong_cu
    if len(ds_moi) != len(ds_cu):
        return len(ds_moi) < len(ds_cu)
    return ds_moi < ds_cu


def _tim_combo_rec(menu, budget, i, da_chon, tong):
    """Đệ quy tìm bộ chỉ số món tốt nhất trong menu[i:] có tổng <= budget."""
    if tong > budget:
        return None
    if i == len(menu):
        if not da_chon:
            return None
        return (tong, da_chon)

    tot_nhat = _tim_combo_rec(menu, budget, i + 1, da_chon, tong)
    gia = menu[i][2]
    if tong + gia <= budget:
        nhanh_chon = _tim_combo_rec(menu, budget, i + 1, da_chon + (i,), tong + gia)
        if nhanh_chon is not None:
            tong_chon, idx_chon = nhanh_chon
            if tot_nhat is None or _tot_hon(idx_chon, tong_chon, tot_nhat[1], tot_nhat[0]):
                tot_nhat = nhanh_chon
    return tot_nhat


def _lay_mon_rec(menu, chi_so, pos=0):
    """Lấy danh sách món theo tuple chỉ số bằng đệ quy."""
    if pos >= len(chi_so):
        return []
    mon = menu[chi_so[pos]]
    return [mon[:]] + _lay_mon_rec(menu, chi_so, pos + 1)


def best_combo(menu, budget):
    """Combo có tổng giá lớn nhất không vượt budget; nhiều combo cùng tổng thì chọn combo ít món hơn,
    vẫn bằng thì chọn combo có món đứng trước trong thực đơn (so lần lượt chỉ số món). Trả về list món theo thứ tự thực đơn,
    hoặc [] nếu không món nào vừa ngân sách. Đệ quy."""
    ket_qua = _tim_combo_rec(menu, budget, 0, (), 0)
    if ket_qua is None:
        return []
    _, chi_so = ket_qua
    return _lay_mon_rec(menu, chi_so, 0)


def benchmark(sizes, budget=150000, number=1):
    """Với từng n trong sizes, trên make_big_prices(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    bang_do = []
    for n in sizes:
        gia_mon = make_big_prices(n)
        ms_v1 = timeit.timeit(lambda: count_combos_v1(gia_mon, budget), number=number) * 1000
        ms_v2 = timeit.timeit(lambda: count_combos_v2(gia_mon, budget), number=number) * 1000
        bang_do.append((n, ms_v1, ms_v2))
    return bang_do
