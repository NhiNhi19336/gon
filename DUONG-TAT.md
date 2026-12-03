# Đường tắt

Các mẫu rút ngắn code mà giữ nguyên kết quả. Chế độ `loi` kiểm tra các mẫu này trước khi viết vòng lặp hoặc thành phần mới; skill `duong-tat` tìm chúng trong code có sẵn.

## 1. Tra cứu trực tiếp thay vì duyệt

Tìm theo khoá trong list tốn O(n) mỗi lần. Tra nhiều lần thì dựng dict một lần, mỗi lần tra O(1).

```python
# O(n) mỗi lần tra
for u in users:
    if u.id == uid:
        return u

# dựng dict một lần, tra O(1)
by_id = {u.id: u for u in users}
by_id[uid]
```

## 2. Dùng hàm có sẵn

Stdlib và database đã có sẵn nhiều thao tác, nhanh hơn và ít lỗi hơn code tự viết.

```python
# tự viết
counts = {}
for w in words:
    counts[w] = counts.get(w, 0) + 1
top = sorted(counts.items(), key=lambda x: -x[1])[:3]

# stdlib
from collections import Counter
top = Counter(words).most_common(3)
```

Đếm hay nhóm dữ liệu nằm trong database thì dùng `GROUP BY`, không kéo hết bản ghi về rồi đếm bằng vòng lặp.

## 3. Brute force khi n nhỏ và biết trước

Ngày trong tuần, tháng trong năm, vài chục mục cấu hình: duyệt tuần tự là đủ. Index, cache hay class riêng cho dữ liệu cỡ này là thừa.

```python
DAYS = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
i = DAYS.index(day)
```

Điều kiện: biết chắc kích thước. Dữ liệu đến từ người dùng và có thể tăng thì đo trước khi chọn.

## 4. Tìm kiếm nhị phân

Dữ liệu đã sắp xếp: mỗi bước loại một nửa, n = 1000 cần khoảng 10 bước.

```python
import bisect
i = bisect.bisect_left(sorted_list, x)
```

Tìm commit gây lỗi theo cùng cách:

```
git bisect start
git bisect bad            # bản hiện tại lỗi
git bisect good v1.0      # bản này chạy đúng
```

1000 commit cần thử khoảng 10 lần.

## 5. Thoát sớm

Chỉ cần biết có phần tử thoả điều kiện hay không thì dừng ở phần tử đầu tiên.

```python
# duyệt hết, tạo list, rồi mới kiểm tra
len([u for u in users if u.banned]) > 0

# dừng ở phần tử đầu tiên khớp
any(u.banned for u in users)
```

## 6. Batching

Gọi database hay API trong vòng lặp tạo N round-trip (lỗi N+1).

```python
# 500 đơn = 500 truy vấn
for o in orders:
    o.customer = db.get_customer(o.customer_id)

# 1 truy vấn
customers = db.get_customers({o.customer_id for o in orders})
```

## 7. Memoization

Hàm thuần, tốn kém, bị gọi lặp lại với cùng đầu vào thì lưu kết quả.

```python
from functools import cache

@cache
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)
```

Không có `@cache`, `fib(40)` gọi hàm hơn 300 triệu lần. Có `@cache`, mỗi giá trị chỉ tính một lần, tức 41 lần.

## 8. Brute force làm chuẩn đối chiếu

Bài khó thì viết bản brute-force trước: chậm nhưng chắc chắn đúng. Sau đó viết bản tối ưu và so hai bản trên hàng nghìn đầu vào ngẫu nhiên (differential testing). Bản brute-force được giữ lại làm chuẩn đối chiếu.

```python
def slow(xs):  # thử mọi đoạn con, chắc chắn đúng
    return max(sum(xs[i:j]) for i in range(len(xs)) for j in range(i + 1, len(xs) + 1))

def fast(xs):  # O(n), một lượt
    best = cur = xs[0]
    for x in xs[1:]:
        cur = max(x, cur + x)
        best = max(best, cur)
    return best

import random
for _ in range(1000):
    xs = [random.randint(-9, 9) for _ in range(random.randint(1, 12))]
    assert slow(xs) == fast(xs)
```

## 9. Chuẩn hoá ở cửa vào

Dữ liệu vào không đồng nhất thì chuẩn hoá một lần ngay ở cửa vào. Phần lõi chỉ xử lý một dạng, không rải `if` kiểm tra dạng khắp nơi.

```python
# không chuẩn hoá: hàm nào cũng phải tự xử lý
def is_vip(phone):
    return phone.replace(" ", "").replace("+84", "0") in VIP

def send_sms(phone, text):
    api.send(phone.replace(" ", "").replace("+84", "0"), text)

# chuẩn hoá một lần ở cửa vào, phần lõi chỉ lo một dạng
phone = raw.replace(" ", "").replace("+84", "0")
is_vip = phone in VIP
api.send(phone, text)
```

## 10. Một lượt, nhiều kết quả

Gom nhiều phép tính vào một lượt duyệt. Hiệu quả nhất khi mỗi lượt đọc tốn kém: file lớn, gọi mạng, truy vấn database.

```python
# ba lượt: đọc file log ba lần
errors = sum("ERROR" in l for l in open(path))
warns = sum("WARN" in l for l in open(path))
slow = [l for l in open(path) if took_ms(l) > 1000]

# một lượt
errors = warns = 0
slow = []
for l in open(path):
    errors += "ERROR" in l
    warns += "WARN" in l
    if took_ms(l) > 1000:
        slow.append(l)
```

Pipeline bằng generator: các khâu nối nhau, mỗi dòng đọc vào đi qua toàn bộ các khâu. Cả pipeline chạy đúng một lượt, bộ nhớ gần như không tăng theo kích thước file.

```python
rows = (parse(l) for l in open(path))
big = (r for r in rows if r.amount > 1000)
total = sum(r.amount for r in big)
```

Dữ liệu đã nằm trong bộ nhớ thì khác: `min(xs)`, `max(xs)`, `sum(xs)` chạy ba lượt vẫn nhanh và rõ hơn một vòng lặp tự viết.

## 11. Chạy song song tác vụ độc lập

Các lời gọi I/O không phụ thuộc nhau thì chạy đồng thời.

```python
# tuần tự: chờ mạng ba lần
user = await get_user(uid)
orders = await get_orders(uid)
coupons = await get_coupons(uid)

# đồng thời: chờ một lần
user, orders, coupons = await asyncio.gather(
    get_user(uid), get_orders(uid), get_coupons(uid)
)
```

JavaScript dùng `Promise.all`. Tác vụ sau cần kết quả của tác vụ trước thì vẫn chạy tuần tự.

## 12. Tái sử dụng trước khi viết mới

Trước khi viết hàm tiện ích, tìm xem repo đã có chưa:

```
grep -rn "def format_money\|function formatMoney" src/
```

Có rồi thì dùng. Chưa có thì viết tại chỗ cần. Khi xuất hiện chỗ dùng thật thứ hai mới tách thành hàm dùng chung (rule of two).

## Khi nào không áp dụng

- Kết quả phải giống hệt bản gốc. Nhanh hơn mà sai thì không dùng.
- Brute force chỉ khi biết chắc kích thước dữ liệu; chưa rõ thì đo.
- Lý do mẫu rút gọn đúng không hiển nhiên thì thêm một dòng comment giải thích.
