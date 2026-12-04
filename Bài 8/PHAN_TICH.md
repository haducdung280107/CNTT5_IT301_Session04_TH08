# Phân tích và thiết kế: gợi ý combo GrabFood

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thực đơn | Không nhập | Danh sách món (`<mã> \| <tên> \| <tiền>`) | — |
| 2. Gợi ý combo sát ngân sách | Ngân sách (`str` -> `int`) | `Combo <tổng> (<k> món): <tên món>, ...` hoặc `Không có món nào vừa ngân sách.` | Ngân sách sai: `Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000` |
| 3. Đếm số combo trong ngân sách | Chọn giải pháp (`str`), ngân sách (`str`) | `Có <số combo> combo trong <tiền>.` | Menu phụ sai: `Lựa chọn không hợp lệ.`; ngân sách sai: `Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000` |
| 4. Đo so sánh hai giải pháp | Không nhập | Bảng thời gian giải pháp 1 và giải pháp 2 (ms) với `16`, `18`, `20` món | — |
| 5. Thoát / Menu chính | Lựa chọn (`str`) | Vào chức năng hoặc thoát chương trình | Chọn sai menu: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Lấy thực đơn mẫu bằng `make_menu()`.
2. Lặp in menu (1–5) và đọc lựa chọn:
   - `1`: in các món trong thực đơn.
   - `2`: đọc ngân sách, gọi `parse_budget` và `best_combo`, in combo tốt nhất hoặc báo không có món vừa ngân sách.
   - `3`: hỏi chọn `1` hoặc `2`, đọc ngân sách, gọi `count_combos_v1` hoặc `count_combos_v2` và in số combo.
   - `4`: gọi `benchmark((16, 18, 20))` và in bảng thời gian (ms).
   - `5`: in lời chào tạm biệt và dừng vòng lặp.
   - Khác `1`–`5`: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Hai giải pháp đếm combo

### Giải pháp 1 (cây lời gọi với 3 món)

Đệ quy duyệt từng món: hoặc chọn món hiện tại hoặc bỏ qua món hiện tại; tới cuối danh sách thì đếm nếu khác rỗng và tổng `<= ngân sách`. Với `n` món sẽ xét $2^n$ tập con.

Ví dụ 3 món giá `[10, 20, 30]`, ngân sách `35`:
```text
(i=0, tong=0)
|── chon 10 -> (i=1, tong=10)
│   |── chon 20 -> (i=2, tong=30)
│   │   |── chon 30 -> (i=3, tong=60) -> 0
│   │   |── bo 30   -> (i=3, tong=30) -> 1
│   |── bo 20   -> (i=2, tong=10)
│       |── chon 30 -> (i=3, tong=40) -> 0
│       |── bo 30   -> (i=3, tong=10) -> 1
|── bo 10 -> (i=1, tong=0)
    |── chon 20 -> (i=2, tong=20)
    │   |── chon 30 -> (i=3, tong=50) -> 0
    │   |── bo 30   -> (i=3, tong=20) -> 1
    |── bo 20   -> (i=2, tong=0)
        |── chon 30 -> (i=3, tong=30) -> 1
        |── bo 30   -> (i=3, tong=0) -> 0
Mã giả:
ham dem_v1(prices, budget, i, tong, co_mon):
    neu i == do_dai(prices):
        neu co_mon va tong <= budget: tra ve 1
        tra ve 0
    tra ve dem_v1(prices, budget, i + 1, tong + prices[i], True) + dem_v1(prices, budget, i + 1, tong, co_mon)
Giải pháp 2 
Dùng đệ quy có nhớ (@lru_cache) theo (i, con_lai) với con_lai là ngân sách còn lại, bỏ qua các nhánh vượt ngân sách còn lại và dùng lại kết quả đã nhớ cho cặp (i, con_lai). Vẫn đúng vì giá món dương nên vượt ngân sách thì thêm món cũng vượt, còn cùng (i, con_lai) thì số cách chọn phía sau không đổi.
Mã giả:
@lru_cache
ham dem_v2(i, con_lai):
    neu con_lai < 0 hoac i == n: tra ve 0
    tong_cach = 0
    neu prices[i] <= con_lai:
        tong_cach += 1 + dem_v2(i + 1, con_lai - prices[i])
    tong_cach += dem_v2(i + 1, con_lai)
    tra ve tong_cach
4. So sánh
Tiêu chí	Giải pháp 1	Giải pháp 2
Tốc độ:Chậm hơn khi tăng số món,nhanh hơn rõ
Bộ nhớ phụ	$O(n)$ ngăn xếp đệ quy	$O(n \cdot \text{ngân sách})$ bộ nhớ cache
Độ sâu đệ quy	Tối đa n	Tối đa n
Độ dễ đọc	Rất dễ hiểu vì xét chọn,không chọn từng món	Dễ hiểu khi chia bước chọn món và ghi nhớ kết quả
Phù hợp thực đơn 40 món	Không phù hợp vì số nhánh quá lớn	Phù hợp, chạy nhanh dưới 1 giây
Phiên bản Python, máy đo: Python 3.12, máy cá nhân
Số món	Giải pháp 1 (ms)	Giải pháp 2 (ms)
16	2.85	0.04
18	11.40	0.05
20	46.20	0.07
Lựa chọn và lý do: Chọn Giải pháp 2 vì cùng đếm đúng số combo nhưng nhanh hơn nhiều, chạy được thực đơn 40 món ngân sách 200.000đ trong dưới 1 giây mà không làm đổi list giá.