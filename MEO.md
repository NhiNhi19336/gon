# Mẹo

Mỗi mẹo một dòng.

## Gõ prompt
- Nói việc trước, bối cảnh sau.
- Chỉ đúng file: `@src/api.py` thay vì "tìm trong project".
- Dán lỗi thì chỉ dán dòng báo lỗi và vài dòng quanh nó, không dán cả log.
- Nói rõ thế nào là xong: "chạy `npm test` qua là xong".
- Mỗi phiên làm một việc.
- Cụt vừa đủ hiểu. Cụt quá mà model hiểu sai thì phải hỏi lại, tốn hơn.

## Đọc file
- Grep trước, đọc sau.
- File lớn thì chỉ đọc khoảng dòng cần xem.
- Chặn thư mục rác bằng `templates/settings.json`.

## Chạy lệnh
- Xem `git diff --stat` trước khi mở `git diff`.
- Thêm `| tail -n 50`, `-q`, `--silent` để cắt bớt output.
- Chỉ chạy đúng test liên quan: `pytest tests/test_x.py::test_y`, không chạy cả bộ.

## Quản lý phiên
- `/context`: xem túi đầy tới đâu.
- `/clear`: xong việc thì dọn túi.
- `/compact`: phiên đã dài mà vẫn muốn giữ mạch thì nén lại.
- `/gon:ban-giao` trước khi `/clear` nếu việc còn dở.
- Việc phải đọc nhiều file hay chạy test dài: giao `worker`, phiên chính chỉ nhận báo cáo.
- Việc lớn nhiều phần: `/gon:chia-viec`, phần độc lập chạy song song.

## Chọn model
- Việc vặt như đổi tên, sửa chính tả, viết commit thì dùng `/model` chọn model nhẹ.
- Model mạnh để dành cho bài khó.

## Đo
- `/gon:soi-tui`: món nào nặng nhất trong túi, món nào bị nhặt lại nhiều lần.
- Bật thanh túi (`templates/tui.py`) để lúc nào cũng thấy túi đầy tới đâu.
- Soi túi trước và sau khi bật `gon` thì mới biết lời được bao nhiêu.
