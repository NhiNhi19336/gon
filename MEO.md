# Mẹo

Mỗi mẹo một dòng.

## Prompt
- Nêu việc trước, bối cảnh sau.
- Chỉ đúng file: `@src/api.py` thay vì "tìm trong project".
- Lỗi: dán dòng lỗi và vài dòng quanh nó, không dán cả log.
- Nêu điều kiện hoàn thành: "`npm test` pass là xong".
- Mỗi phiên một việc.
- Ngắn vừa đủ rõ; prompt mơ hồ dẫn tới hỏi lại, tốn hơn.

## Đọc file
- Grep trước, đọc sau.
- File lớn: đọc theo khoảng dòng.
- Deny file sinh tự động bằng `templates/settings.json`.

## Lệnh
- `git diff --stat` trước `git diff`.
- `| tail -n 50`, `-q`, `--silent` để cắt output.
- Chỉ chạy test liên quan: `pytest tests/test_x.py::test_y`.

## Phiên
- `/context`: mức dùng ngữ cảnh.
- `/clear`: xoá ngữ cảnh khi xong việc.
- `/compact`: nén ngữ cảnh khi cần giữ mạch.
- `/gon:ban-giao` trước `/clear` nếu việc còn dở.
- Đọc nhiều file hoặc chạy test dài: giao `worker`, phiên chính chỉ nhận báo cáo.
- Việc lớn nhiều phần: `/gon:chia-viec`, phần độc lập chạy song song.

## Model
- Việc đơn giản (đổi tên, sửa chính tả, viết commit): `/model` chọn model nhẹ.
- Model mạnh cho bài khó.

## Đo
- `/gon:ngu-canh`: thành phần chiếm nhiều token nhất, file bị đọc lại.
- Status line (`templates/statusline.py`): mức dùng ngữ cảnh theo thời gian thực.
- Chạy `/gon:ngu-canh` trước và sau khi bật `gon` để so sánh.
