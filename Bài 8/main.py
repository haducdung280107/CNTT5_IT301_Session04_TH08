"""Chương trình menu dòng lệnh gợi ý combo GrabFood. Chạy: python main.py"""
from combo import make_menu, money, parse_budget, count_combos_v1, count_combos_v2, best_combo, benchmark

SIZES = (16, 18, 20)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== GRABFOOD - CƠM TẤM PHÚC LỘC THỌ =====")
    print("1. Xem thực đơn")
    print("2. Gợi ý combo sát ngân sách")
    print("3. Đếm số combo trong ngân sách")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def _in_thuc_don(menu, i=0):
    """In danh sách món bằng đệ quy."""
    if i >= len(menu):
        return
    ma, ten, gia = menu[i]
    print(f"{ma} | {ten} | {money(gia)}")
    _in_thuc_don(menu, i + 1)


def _noi_ten_mon(ds_mon, i=0):
    """Nối tên món bằng dấu phẩy và khoảng trắng bằng đệ quy."""
    if i >= len(ds_mon):
        return ""
    ten = ds_mon[i][1]
    if i == len(ds_mon) - 1:
        return ten
    return ten + ", " + _noi_ten_mon(ds_mon, i + 1)


def _tinh_tong_gia(ds_mon, i=0):
    """Tính tổng giá các món trong combo bằng đệ quy."""
    if i >= len(ds_mon):
        return 0
    return ds_mon[i][2] + _tinh_tong_gia(ds_mon, i + 1)


def _lay_ds_gia(menu, i=0):
    """Lấy list giá từ thực đơn bằng đệ quy."""
    if i >= len(menu):
        return []
    return [menu[i][2]] + _lay_ds_gia(menu, i + 1)


def _goi_y_combo(menu):
    """Chức năng 2: gợi ý combo sát ngân sách."""
    ngan_sach = parse_budget(input("Ngân sách (đồng): "))
    ds_combo = best_combo(menu, ngan_sach)
    if not ds_combo:
        print("Không có món nào vừa ngân sách.")
        return
    tong = _tinh_tong_gia(ds_combo, 0)
    ten_cac_mon = _noi_ten_mon(ds_combo, 0)
    print(f"Combo {money(tong)} ({len(ds_combo)} món): {ten_cac_mon}")


def _dem_combo_menu(menu):
    """Chức năng 3: chọn giải pháp và đếm combo."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    loai_gp = input("Chọn giải pháp: ").strip()
    if loai_gp not in ("1", "2"):
        print("Lựa chọn không hợp lệ.")
        return
    ngan_sach = parse_budget(input("Ngân sách (đồng): "))
    gia_mon = _lay_ds_gia(menu, 0)
    if loai_gp == "1":
        so_combo = count_combos_v1(gia_mon, ngan_sach)
    else:
        so_combo = count_combos_v2(gia_mon, ngan_sach)
    print(f"Có {so_combo} combo trong {money(ngan_sach)}.")


def _in_bang_do(dong, i=0):
    """In kết quả đo từng kích thước bằng đệ quy."""
    if i >= len(dong):
        return
    n, ms1, ms2 = dong[i]
    print(f"{n} | {ms1:.2f} | {ms2:.2f}")
    _in_bang_do(dong, i + 1)


def _do_so_sanh():
    """Chức năng 4: đo thời gian hai giải pháp."""
    print("số món | giải pháp 1 (ms) | giải pháp 2 (ms)")
    dong = benchmark(SIZES, budget=150000, number=1)
    _in_bang_do(dong, 0)


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    menu = make_menu()
    while True:
        show_menu()
        chon = input("Chọn chức năng (1-5): ").strip()
        try:
            if chon == "1":
                _in_thuc_don(menu, 0)
            elif chon == "2":
                _goi_y_combo(menu)
            elif chon == "3":
                _dem_combo_menu(menu)
            elif chon == "4":
                _do_so_sanh()
            elif chon == "5":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as loi:
            print(f"Lỗi: {loi}")


if __name__ == "__main__":
    main()
