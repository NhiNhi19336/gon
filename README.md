# gon

Ít mà đủ. Bộ quy tắc và công cụ cho Claude Code: trả lời cụt, code đúng phần lõi, đi đường tắt, và giữ ngữ cảnh gọn như giữ một túi đồ có hạn.

Token là tài nguyên. Ngữ cảnh là túi đồ: thứ gì cũng chiếm chỗ, đầy thì phải vứt. Cả bộ này xoay quanh một câu hỏi: thứ này có đáng mang theo không.

## Cài

Trong Claude Code:

```
/plugin marketplace add NhiNhi19336/gon
/plugin install gon@gon
```

Hai file mẫu chép tay vào dự án:

- `templates/CLAUDE.md` chép vào thư mục gốc dự án, rồi điền phần Project.
- `templates/settings.json` chép vào `.claude/settings.json`. Nếu file đó đã có thì gộp mảng `deny` vào.

## Ba chế độ

```
/output-style gon:gon    # ngắn
/output-style gon:nen    # cực ngắn, kiểu điện tín
/output-style gon:loi    # code lõi + đường tắt
```

Quay về mặc định: `/output-style default`.

Cùng một câu trả lời ở ba mức:

- Bình thường: "Lỗi xảy ra là do biến `user` có thể là None khi người dùng chưa đăng nhập, vì vậy bạn cần kiểm tra trước khi truy cập thuộc tính `name`."
- `gon`: "`user` là None khi chưa đăng nhập. Kiểm tra `user` trước khi đọc `user.name`."
- `nen`: "`user` = None khi chưa login → `user.name` lỗi. Sửa: check `user` trước."

`nen` bỏ từ nối, dùng ký hiệu `→ = ≠ ✓ ✗`, nhưng giữ nguyên code, đường dẫn, con số và thông báo lỗi. Hỏi "giải thích" thì nó trả lời câu đó bằng câu đầy đủ.

`loi` dành cho lúc viết code: giải đúng việc được hỏi, không thêm tính năng, không dựng lớp trừu tượng cho chỗ dùng một lần, và tìm đường tắt trước khi viết vòng lặp. Đường tắt là gì thì xem [DUONG-TAT.md](DUONG-TAT.md): gấp giấy, đi thang máy, nhảy qua mương, mỗi cái kèm ví dụ code.

```python
# không bật loi, model hay dựng cả lâu đài:
class UserFilter(ABC): ...
class ActiveUserFilter(UserFilter): ...
def get_active_users(users, user_filter=None): ...

# bật loi:
def active_users(users):
    return [u for u in users if u.active]
```

## Skill

```
/gon:soi-cham src/api        # tìm code chậm, kèm cách sửa tối thiểu
/gon:nen-prompt prompt.txt   # rút gọn prompt, giữ đủ yêu cầu (--en: viết lại bằng tiếng Anh)
/gon:ban-giao                # ghi HANDOFF.md trước khi dọn phiên
```

`soi-cham` tự chạy khi ní hỏi kiểu "sao đoạn này chậm". Kết quả trông như sau:

```
[high] api/orders.py:42 - gọi DB lấy khách hàng trong vòng lặp đơn hàng (N+1)
  why: 500 đơn = 500 truy vấn -> fix: lấy một lần bằng WHERE id IN (...)
[med] api/orders.py:58 - kiểm tra mã giảm giá bằng `code in list`
  why: O(n) mỗi lần -> fix: đổi list sang set
Đo lại: thời gian phản hồi /orders với 500 đơn.
```

## Không gian

Mỗi file Claude mở, mỗi đoạn log, mỗi kết quả lệnh đều nằm lại trong túi và bị tính tiền lại ở mọi lượt sau. Quản lý túi quan trọng hơn gõ prompt cụt.

- Xem túi: `/context`.
- Đừng nhặt rác: `templates/settings.json` chặn đọc `node_modules`, thư mục build, file lock, file log.
- Nhặt đúng món: grep trước, đọc sau; file lớn chỉ đọc khoảng dòng cần.
- Xong việc thì dọn túi: `/clear`.
- Việc còn dở mà túi đã nặng: `/gon:ban-giao` cất đồ vào `HANDOFF.md`, rồi `/clear`, rồi bảo Claude đọc file đó làm tiếp.
- Bảng quy tắc mang theo mọi phiên: `CLAUDE.md` được nạp vào mọi lượt, nên giữ dưới khoảng 60 dòng.

Xếp theo mức lời, từ nhiều tới ít: chặn đọc rác và cắt log, giữ phiên ngắn, model viết ít lại (`gon`, `nen`, `loi`), CLAUDE.md ngắn và viết bằng tiếng Anh (tiếng Việt có dấu thường tốn token hơn), cuối cùng mới tới prompt cụt.

Code nén kiểu dồn một dòng, tên biến một chữ thì không nên. Lời vài token lúc viết, mất nhiều hơn mỗi lần đọc lại và sửa. Gọn khác nén.

Mẹo vặt từng dòng: [MEO.md](MEO.md).

## Đo

Đừng tin con số quảng cáo, kể cả của repo này. Đo bằng [ccusage](https://github.com/ryoppippi/ccusage): chạy `npx ccusage` trước và sau khi bật `gon`, so tổng token mỗi phiên.

## Tuỳ chỉnh

Mọi file đều là Markdown, sửa thoải mái. Quy tắc viết bằng tiếng Anh cho đỡ token, còn Claude vẫn trả lời bằng ngôn ngữ của người dùng.

Với `settings.json`: nếu dự án có thư mục `dist` hay `target` mà ní cần Claude đọc thì xoá dòng đó. Quy tắc `deny` chặn cả việc sửa và ghi vào đường dẫn đó, và nó chỉ chặn công cụ đọc file của Claude, không chặn lệnh shell. Đây là cách tiết kiệm token, không phải cách bảo mật.

## Tham khảo

Cùng hướng, đáng xem:

- [Caveman](https://github.com/JuliusBrussee/caveman): bắt Claude nói cụt, gần với `nen`.
- [andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills): một file CLAUDE.md chống code rườm rà, gần với `loi`.
- rtk (Rust Token Killer): nén output của lệnh trước khi vào ngữ cảnh.
- [ccusage](https://github.com/ryoppippi/ccusage): đo token.

## Giấy phép

MIT.
