# gon

Bộ quy tắc và công cụ nhỏ cho Claude Code, nhằm ba việc: trả lời gọn, viết code đúng phần lõi, và không để token trôi vào những thứ không cần đọc.

## Có gì trong này

- **Chế độ `gon`**: trả lời thẳng vào việc, không mở đầu, không tóm tắt lại câu hỏi, không chào mời ở cuối. Sửa code thì chỉ đưa đoạn thay đổi.
- **Chế độ `loi`**: code đúng phần lõi. Giải đúng bài toán được hỏi, không thêm tính năng, không dựng lớp trừu tượng cho chỗ chỉ dùng một lần, không kiểm tra những lỗi không thể xảy ra. Code ngắn nhưng vẫn đọc được, không nén kiểu khó hiểu.
- **Skill `soi-cham`**: quét code tìm đoạn chậm, trả về danh sách ngắn gồm vị trí, lý do và cách sửa tối thiểu.
- **Skill `nen-prompt`**: rút gọn một prompt dài mà vẫn giữ đủ yêu cầu.
- **Skill `ban-giao`**: khi phiên làm việc đã dài, ghi lại tình hình vào `HANDOFF.md` để mở phiên mới làm tiếp với ngữ cảnh nhỏ.
- **`templates/CLAUDE.md`**: file quy tắc mẫu để chép vào dự án.
- **`templates/settings.json`**: chặn Claude đọc thư mục build, `node_modules`, file lock, file log.

## Cài đặt

Trong Claude Code:

```
/plugin marketplace add NhiNhi19336/gon
/plugin install gon@gon
```

Hai file mẫu không đi theo plugin, cần chép tay:

- `templates/CLAUDE.md` chép vào thư mục gốc của dự án, rồi điền phần Project.
- `templates/settings.json` chép vào `.claude/settings.json` của dự án. Nếu file đó đã có sẵn thì gộp mảng `deny` vào.

## Cách dùng

Bật chế độ trả lời (chọn một trong hai):

```
/output-style gon:gon
/output-style gon:loi
```

Hoặc chọn trong `/config` mục Output style. Muốn quay về mặc định thì chọn `default`.

Gọi skill:

```
/gon:soi-cham src/api
/gon:nen-prompt prompt.txt
/gon:nen-prompt prompt.txt --en
/gon:ban-giao
```

`soi-cham` cũng có thể tự được gọi khi ní hỏi kiểu "sao đoạn này chậm". Hai skill còn lại chỉ chạy khi gọi tên.

## Cái gì thật sự tiết kiệm token

Nhiều người nghĩ gõ prompt cụt, bỏ từ nối là tiết kiệm. Có, nhưng ít. Một câu hỏi vài chục chữ chẳng đáng là bao so với những thứ khác trong một phiên làm việc. Phần tốn nhiều nằm ở chỗ khác, xếp theo mức độ:

1. **Những gì model phải đọc.** Mỗi file mở ra, mỗi đoạn log, mỗi kết quả lệnh đều nằm lại trong ngữ cảnh và bị tính lại ở các lượt sau. Chặn đọc thư mục rác và cắt bớt log là chỗ lời nhiều nhất.
2. **Phiên kéo quá dài.** Ngữ cảnh càng dài thì mỗi lượt càng đắt. Xong một việc thì `/clear`. Việc dang dở thì dùng `ban-giao` rồi mở phiên mới.
3. **Những gì model viết ra.** Giải thích dài dòng, viết lại cả file khi chỉ cần sửa ba dòng. Chế độ `gon` và `loi` xử lý phần này.
4. **File quy tắc dài.** `CLAUDE.md` được nạp vào mọi phiên, nên mỗi dòng thừa trong đó bị tính lại mãi. Giữ dưới khoảng 60 dòng.
5. **Ngôn ngữ của file quy tắc.** Tiếng Việt có dấu thường tốn nhiều token hơn tiếng Anh cho cùng một ý. Vì vậy các file quy tắc ở đây viết bằng tiếng Anh, còn Claude vẫn trả lời bằng ngôn ngữ của người dùng.
6. **Prompt cụt.** Có ích, nhưng ít nhất trong danh sách này. Cụt quá mà làm model hiểu sai thì phải hỏi lại, tốn hơn.

Riêng code nén (viết dồn một dòng, tên biến một chữ) thì không nên. Lời được vài token lúc viết, rồi mất nhiều hơn mỗi lần phải đọc lại và sửa.

## Ví dụ

Cùng một yêu cầu "lấy danh sách user đang hoạt động".

Không bật `loi`, model hay viết kiểu này:

```python
from abc import ABC, abstractmethod

class UserFilter(ABC):
    @abstractmethod
    def apply(self, users): ...

class ActiveUserFilter(UserFilter):
    def apply(self, users):
        if users is None:
            return []
        result = []
        for user in users:
            # Check if the user is active
            if user is not None and getattr(user, "active", False):
                result.append(user)
        return result

def get_active_users(users, user_filter=None):
    user_filter = user_filter or ActiveUserFilter()
    return user_filter.apply(users)
```

Bật `loi`:

```python
def active_users(users):
    return [u for u in users if u.active]
```

Kết quả như nhau với dữ liệu thật. Bản sau bỏ lớp trừu tượng không ai dùng, bỏ kiểm tra `None` cho trường hợp không xảy ra, bỏ comment nói lại điều code đã nói.

Với `soi-cham`, kết quả trông như sau:

```
[high] api/orders.py:42 - gọi DB lấy khách hàng trong vòng lặp đơn hàng (N+1)
  why: 1 truy vấn mỗi đơn, 500 đơn là 500 truy vấn -> fix: lấy hết khách hàng một lần bằng WHERE id IN (...)
[med] api/orders.py:58 - kiểm tra mã giảm giá bằng `code in list`
  why: O(n) mỗi lần -> fix: đổi list sang set
Đo lại: thời gian phản hồi của /orders với 500 đơn.
```

## Tuỳ chỉnh

Các file đều là Markdown thường, sửa thoải mái. Một số chỗ hay cần đổi:

- `templates/settings.json`: nếu dự án có thư mục tên `dist` hay `target` mà ní cần Claude đọc thì xoá dòng tương ứng. Lưu ý quy tắc `deny` chặn cả sửa và ghi vào những đường dẫn đó, và nó chặn công cụ đọc file của Claude chứ không chặn lệnh shell như `cat`, nên đây là cách giảm token chứ không phải cách bảo mật.
- Chế độ `gon` và `loi` giữ nguyên hướng dẫn lập trình mặc định của Claude Code (`keep-coding-instructions: true`), chỉ thêm quy tắc lên trên.

## Giấy phép

MIT.
