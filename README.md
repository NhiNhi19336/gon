# gon

Plugin cho Claude Code: trả lời ngắn, code tối thiểu, giảm token tiêu thụ trong ngữ cảnh.

## Nguyên tắc

1. Chỉ đọc những gì cần cho việc đang làm.
2. Không đọc lại file chưa đổi.
3. Ngữ cảnh lớn thì bàn giao rồi `/clear`.
4. Ưu tiên tra cứu trực tiếp, stdlib, hàm có sẵn trong repo.
5. Dữ liệu nhỏ, biết trước kích thước thì brute force; chưa rõ kích thước thì đo.
6. Trả lời đủ thì dừng.
7. Quy tắc tiết kiệm là mặc định; tính đúng, trung thực và kiểm tra luôn đứng trước.
8. Việc cơ học hàng loạt giao tác tử phụ; việc cần phán đoán giữ ở phiên chính.

## Ưu tiên

Mọi chế độ dùng chung hai mức:

- **P0, không đánh đổi lấy token:** tính đúng, chỉ dẫn rõ ràng của người dùng, báo trạng thái trung thực (lỗi, test hỏng, chỗ chưa chắc), an toàn dữ liệu và thao tác không hoàn tác được, kiểm tra trước khi báo xong.
- **P1, mặc định:** ngắn, ít đọc, ít output. Được vượt khi lợi ích rõ ràng, kèm một dòng lý do: đọc cả file để hiểu, chạy đủ bộ test trước thay đổi rủi ro, tra cứu thay vì đoán, giải thích kỹ khi người dùng chưa rõ.

Quy tắc điều chỉnh:

- Chi phí tương xứng giá trị: bước rẻ và có ích thì làm ngay; bước tốn kém (đọc lớn, chạy lâu, nhiều file) thì làm nếu cần và nêu lý do.
- Theo phong cách người dùng và quy ước của repo. Code dùng chung hoặc công khai theo chuẩn chặt; script dùng một lần linh hoạt hơn.
- Phiên càng dài càng siết tiết kiệm.
- Không tiết kiệm giả: không bỏ bước bắt buộc, không trả lời nửa vời, không giấu bớt việc.

## Cài

Trong Claude Code:

```
/plugin marketplace add NhiNhi19336/gon
/plugin install gon@gon
```

Ba file mẫu trong `templates/` chép tay:

- `CLAUDE.md` chép vào thư mục gốc dự án, rồi điền phần Project.
- `settings.json` chép vào `.claude/settings.json`. File đó đã có thì gộp mảng `deny` vào.
- `statusline.py`: xem mục [Status line](#status-line).

## Output style

```
/output-style gon:gon    # ngắn
/output-style gon:nen    # nén tối đa, bỏ từ nối
/output-style gon:loi    # code tối thiểu
```

Quay về mặc định: `/output-style default`.

Cùng một câu trả lời ở ba mức:

- Mặc định: "Lỗi xảy ra là do biến `user` có thể là None khi người dùng chưa đăng nhập, vì vậy bạn cần kiểm tra trước khi truy cập thuộc tính `name`."
- `gon`: "`user` là None khi chưa đăng nhập. Kiểm tra `user` trước khi đọc `user.name`."
- `nen`: "`user` = None khi chưa login → `user.name` lỗi. Sửa: check `user` trước."

`nen` bỏ từ nối, dùng ký hiệu `→ = ≠ ✓ ✗`, giữ nguyên code, đường dẫn, số và thông báo lỗi. Khi người dùng hỏi giải thích, câu trả lời đó dùng câu đầy đủ.

`loi` áp dụng cho code: đúng phạm vi yêu cầu, không thêm tính năng, không tạo abstraction chỉ dùng một chỗ, kiểm tra các mẫu rút gọn trong [DUONG-TAT.md](DUONG-TAT.md) trước khi viết vòng lặp.

```python
# không bật loi: thường sinh abstraction không cần thiết
class UserFilter(ABC): ...
class ActiveUserFilter(UserFilter): ...
def get_active_users(users, user_filter=None): ...

# bật loi
def active_users(users):
    return [u for u in users if u.active]
```

## Skill

```
/gon:chia-viec <việc lớn>    # map, chia việc cho tác tử phụ, chạy song song, kiểm tra
/gon:ngu-canh                # token trong ngữ cảnh đang nằm ở đâu
/gon:duong-tat src/          # chỗ code rút gọn được mà giữ nguyên hành vi
/gon:soi-cham src/api        # điểm nghẽn hiệu năng, cách sửa tối thiểu
/gon:nen-prompt CLAUDE.md    # nén prompt hoặc file quy tắc (--en: viết lại bằng tiếng Anh)
/gon:ban-giao                # ghi HANDOFF.md trước khi /clear
```

`ngu-canh`, `duong-tat` và `soi-cham` cũng tự kích hoạt khi hỏi kiểu "sao tốn token thế", "rút gọn đoạn này", "sao chậm".

`duong-tat`:

```
utils/report.py:12  dict + vòng lặp đếm → Counter(words).most_common(3)  (-5 dòng)
api/auth.py:40      chuỗi if/elif trả mã lỗi → bảng tra dict  (-14 dòng)
api/users.py:88     biến cờ + break → any(u.banned for u in users)  (-4 dòng)
```

`soi-cham`:

```
[high] api/orders.py:42 - truy vấn khách hàng trong vòng lặp đơn hàng (N+1)
  why: 500 đơn = 500 truy vấn -> fix: một truy vấn WHERE id IN (...)
[med] api/orders.py:58 - kiểm tra mã giảm giá bằng `code in list`
  why: O(n) mỗi lần -> fix: list → set
```

## Chia việc

Plugin kèm hai tác tử phụ chạy Haiku:

- `worker`: việc cơ học có đặc tả rõ. Sửa cùng một mẫu trên nhiều file, chạy test hoặc build rồi tóm tắt lỗi, gom dữ kiện từ nhiều file. Chạy song song trên các phạm vi độc lập. Gặp chỗ cần phán đoán thì dừng và báo lại.
- `mapper`: chỉ đọc. Trước khi sửa vùng code chưa quen, trả về file và khoảng dòng liên quan, hàm có sẵn để tái sử dụng, các vị trí cần sửa theo thứ tự, các ràng buộc phải giữ.

Phiên chính giữ phần thiết kế, phán đoán, sửa chỗ khó và tích hợp. Tác tử phụ có ngữ cảnh riêng, chỉ trả về báo cáo ngắn, nên ngữ cảnh phiên chính không bị lấp bởi log hay nội dung nhiều file.

```
/gon:chia-viec đổi tên userId thành accountId trong toàn dự án
```

Quy trình: map → lập DAG (việc, người làm, phụ thuộc, điều kiện xong) → chạy song song các việc độc lập → tích hợp từ báo cáo → `worker` chạy test → sửa tới khi pass.

Giới hạn: mỗi tác tử phụ khởi động với nền riêng nên cũng tốn token. Việc từ khoảng ba file trở xuống thì phiên chính tự làm. Đổi model của tác tử phụ: sửa dòng `model:` trong `plugins/gon/agents/`.

Quy tắc thực thi chung của ba chế độ: gom tool call độc lập vào một lượt; sửa hết các vị trí trong một file trong một lần mở; ghi lại phát hiện phụ thay vì lệch phạm vi; tìm hàm có sẵn trước khi viết mới; tham chiếu `file:dòng` thay vì chép lại code; đặt alias cho định danh dài lặp lại; bài khó thì viết bản brute-force làm chuẩn đối chiếu trước.

Các file model đọc (output style, tác tử phụ, skill) viết bằng tiếng Anh, dạng quy tắc ngắn.

## Ngữ cảnh

Mọi nội dung đã vào ngữ cảnh (file đã đọc, log, kết quả lệnh, output của model) được gửi lại ở mỗi lượt sau. Kiểm soát ngữ cảnh tiết kiệm nhiều hơn rút gọn prompt.

- **Nền:** system prompt, mô tả tool, MCP server, CLAUDE.md và memory được nạp trước tin nhắn đầu tiên. Một phiên đo thử: hơn 90k token. Tắt MCP server không dùng; giữ CLAUDE.md dưới khoảng 60 dòng.
- **Deny file sinh tự động:** `templates/settings.json` chặn đọc `node_modules`, build output, lock file, log.
- **Đọc có chọn lọc:** grep trước, đọc sau; file lớn đọc theo khoảng dòng.
- **Giao việc đọc nhiều:** đọc nhiều file hoặc chạy test dài thì giao `worker`; phiên chính chỉ nhận báo cáo.
- **Output cũng tính:** nội dung model viết ra, kể cả nội dung ghi vào file, nằm lại trong ngữ cảnh. Sửa vài dòng thì dùng diff, không ghi lại cả file.
- **Dọn ngữ cảnh:** xong việc thì `/clear`. Việc dở mà ngữ cảnh lớn: `/gon:ban-giao`, `/clear`, rồi yêu cầu đọc `HANDOFF.md` để làm tiếp.

Thứ tự hiệu quả, từ cao xuống thấp: deny file sinh tự động và cắt log; giữ phiên ngắn; giảm nền; giảm output (`gon`, `nen`, `loi`); CLAUDE.md ngắn và viết bằng tiếng Anh (tiếng Việt có dấu tốn nhiều token hơn); rút gọn prompt.

Minify code (dồn dòng, tên biến một ký tự) không nằm trong danh sách: tiết kiệm vài token lúc viết nhưng tốn hơn mỗi lần đọc và sửa.

Mẹo theo từng dòng: [MEO.md](MEO.md).

## Status line

```
■■■■□□□□□□ 41% 82k/200k · gon:nen · Opus
```

Hiển thị mức dùng ngữ cảnh, output style đang bật và model. Xanh dưới 50%, vàng dưới 80%, đỏ từ 80% kèm gợi ý `/gon:ban-giao`.

Cài: chép `templates/statusline.py` vào `~/.claude/statusline.py` (repo public thì tải trực tiếp):

```
curl -o ~/.claude/statusline.py https://raw.githubusercontent.com/NhiNhi19336/gon/main/templates/statusline.py
```

Thêm vào `~/.claude/settings.json`:

```json
{
  "statusLine": { "type": "command", "command": "python3 ~/.claude/statusline.py" }
}
```

Windows: đổi `python3` thành `python`.

## Đo

`/gon:ngu-canh` đọc transcript của phiên hiện tại và phân rã ngữ cảnh. Ví dụ:

```
Ngữ cảnh: 64.3k token · 22 lượt · 3f1c9a0e.jsonl
  nền              21.4k  system prompt, tool, MCP, CLAUDE.md
  đầu vào         ~28.7k  tool result, tin nhắn
  output model      9.6k
  hệ thống chèn    ~4.6k  reminder, danh sách tool/skill
Lớn nhất:
   ~11.2k  Read      package-lock.json
    ~6.3k  Bash      npm test ×2
    ~4.1k  Read      src/api/orders.ts ×3
Gợi ý:
  - package-lock.json: file sinh tự động → deny trong .claude/settings.json
  - npm test: output dài → | tail -n 50, cờ -q
  - src/api/orders.ts: đọc 3 lần → bỏ re-read khi file chưa đổi
```

Số tổng và output model lấy từ usage thật mà API trả về mỗi lượt. Số có dấu `~` là ước lượng: mức tăng ngữ cảnh thật của mỗi lượt được phân bổ cho các mục đầu vào của lượt đó theo kích thước. Tỉ lệ ký tự/token được đo riêng cho từng phiên; một phiên đo thử cho khoảng 1,7 đến 1,8 ký tự mỗi token, thấp hơn nhiều so với mức 4 ký tự hay dùng để ước tính.

Chạy ngoài Claude Code:

```
python3 plugins/gon/skills/ngu-canh/ngu_canh.py                  # phiên mới nhất của thư mục hiện tại
python3 plugins/gon/skills/ngu-canh/ngu_canh.py <session-id> --top 20
```

## Tuỳ chỉnh

Mọi file là Markdown, sửa trực tiếp. Quy tắc viết bằng tiếng Anh để giảm token; Claude vẫn trả lời bằng ngôn ngữ của người dùng.

`settings.json`: cần Claude đọc `dist` hay `target` thì xoá dòng tương ứng. Quy tắc `deny` chặn cả sửa và ghi vào đường dẫn đó, và chỉ áp dụng cho tool đọc file của Claude, không chặn lệnh shell. Đây là biện pháp giảm token, không phải biện pháp bảo mật.

Script chỉ dùng thư viện chuẩn Python 3.

## Giấy phép

MIT.
