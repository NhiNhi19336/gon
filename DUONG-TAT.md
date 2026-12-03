# Đường tắt

Muốn nối hai điểm trên tờ giấy, cách dài là kẻ một đường thẳng. Cách tắt là gấp tờ giấy cho hai điểm chạm nhau. Đi lên tầng 10 thì đi thang máy, không leo cầu thang. Gặp con mương nhỏ, nhìn là biết nhảy qua được, thì nhảy qua, không ai bắc cầu.

Code cũng có những đường tắt như vậy. Chế độ `loi` được dặn phải tìm đường tắt trước khi viết. Dưới đây là bảy đường hay gặp nhất.

## 1. Gấp giấy: tra thẳng thay vì dò

Tìm một người theo id trong danh sách, cách dài là dò từng người. Làm một lần thì không sao, làm một nghìn lần là chậm.

```python
# đi bộ: dò từng người, mỗi lần tìm
for u in users:
    if u.id == uid:
        return u

# gấp giấy: dựng bảng tra một lần, sau đó nhảy thẳng
by_id = {u.id: u for u in users}
by_id[uid]
```

## 2. Thang máy: dùng cái có sẵn

Ngôn ngữ, thư viện chuẩn và cơ sở dữ liệu đã làm sẵn rất nhiều việc, lại làm nhanh hơn và ít lỗi hơn code tự viết.

```python
# leo cầu thang
counts = {}
for w in words:
    counts[w] = counts.get(w, 0) + 1
top = sorted(counts.items(), key=lambda x: -x[1])[:3]

# đi thang máy
from collections import Counter
top = Counter(words).most_common(3)
```

Với dữ liệu trong database cũng vậy: để database tự đếm và nhóm bằng `GROUP BY`, đừng kéo hết dòng về rồi đếm bằng vòng lặp.

## 3. Nhảy qua mương: dữ liệu nhỏ thì làm thẳng

Bảy ngày trong tuần, mười hai tháng, danh sách hai mươi mục cấu hình: dò tuần tự là đủ nhanh. Dựng bảng tra, cache hay class riêng cho mấy thứ này là bắc cầu qua mương.

```python
DAYS = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
i = DAYS.index(day)
```

"Nhìn là biết nhảy qua được" trong code nghĩa là biết chắc kích thước dữ liệu. Biết chắc thì nhảy. Nếu dữ liệu đến từ người dùng và có thể phình to, tức con mương có thể rộng ra, thì đo trước rồi mới quyết.

## 4. Lật sách tới giữa: chia đôi mà tìm

Tra từ điển không ai đọc từ trang đầu. Ta mở ở giữa, thấy từ cần tìm nằm trước hay sau, rồi lại chia đôi nửa đó. Một nghìn trang chỉ cần khoảng mười lần lật.

```python
import bisect
i = bisect.bisect_left(sorted_list, x)
```

Tìm commit nào gây ra lỗi cũng dùng đúng cách này:

```
git bisect start
git bisect bad            # bản hiện tại bị lỗi
git bisect good v1.0      # bản này còn chạy tốt
```

Git sẽ tự chia đôi khoảng commit. Một nghìn commit chỉ cần thử khoảng mười lần.

## 5. Thấy đích thì dừng

Chỉ cần biết có ai bị khoá hay không thì dừng ngay ở người đầu tiên, đừng lọc cả danh sách rồi mới đếm.

```python
# đi hết đường rồi mới quay lại
len([u for u in users if u.banned]) > 0

# thấy là dừng
any(u.banned for u in users)
```

## 6. Gom hàng đi một chuyến

Đi chợ một trăm lần, mỗi lần mua một món, thì mất cả ngày. Gọi database hay API trong vòng lặp cũng y như vậy.

```python
# 500 đơn = 500 chuyến
for o in orders:
    o.customer = db.get_customer(o.customer_id)

# 1 chuyến
customers = db.get_customers({o.customer_id for o in orders})
```

## 7. Nhớ đường đã đi

Một phép tính tốn công, cùng đầu vào thì luôn ra cùng kết quả, mà bị gọi lại nhiều lần, thì nhớ kết quả lại.

```python
from functools import cache

@cache
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)
```

Không có `@cache`, `fib(40)` phải gọi hàm hơn trăm triệu lần. Có nó thì mỗi giá trị chỉ tính một lần, tức khoảng bốn mươi lần.

## Khi nào không nên đi tắt

- Đường tắt phải cho đúng kết quả như đường dài. Nhanh mà sai thì vô dụng.
- Chỉ nhảy khi nhìn rõ bề rộng con mương. Không chắc dữ liệu lớn cỡ nào thì đo trước.
- Nếu người đọc sau khó thấy vì sao đường tắt đúng, viết một dòng comment giải thích.
