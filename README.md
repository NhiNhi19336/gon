# gon

[English](README.en.md)

Đo và kiểm soát ngữ cảnh cho Claude Code: biết token đi đâu, chặn phần thừa, và kiểm chứng một thay đổi có tiết kiệm thật hay không.

## Cài

Trong Claude Code:

```
/plugin marketplace add NhiNhi19336/gon
/plugin install gon@gon
```

Ba file mẫu trong `templates/` chép tay:

- `settings.json` chép vào `.claude/settings.json`. File đó đã có thì gộp mảng `deny` vào.
- `statusline.py`: xem mục [Status line](#status-line).
- `CLAUDE.md` chép vào thư mục gốc dự án, rồi điền phần Project.

## Đo

### Phân rã một phiên

`/gon:ngu-canh` đọc transcript của phiên hiện tại và cho biết token nằm ở đâu:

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

Số tổng và output model lấy từ usage thật mà API trả về mỗi lượt. Số có dấu `~` là ước lượng: mức tăng ngữ cảnh thật của mỗi lượt được phân bổ cho các mục đầu vào của lượt đó theo kích thước. Tỉ lệ ký tự/token được đo riêng cho từng phiên; một phiên đo thử cho khoảng 1,7 ký tự mỗi token, thấp hơn nhiều so với mức 4 ký tự hay dùng để ước tính.

### So sánh hai phiên

```
/gon:ngu-canh --ds              # liệt kê phiên gần đây: thời gian, id, dung lượng, prompt đầu
/gon:ngu-canh --so-sanh A B     # so hai phiên theo id
```

```
                          A          B      B/A
lượt                     32         27     -16%
ngữ cảnh cuối        162.3k     118.0k     -27%
nền                   90.7k      91.2k      +1%
tăng / lượt            2.3k       1.0k     -57%
output                46.9k      21.4k     -54%
output / lượt          1.5k        793     -47%
input đã xử lý        4.03M      2.61M     -35%
  cache read          3.72M      2.41M     -35%
  cache write        308.5k     196.2k     -36%
  không cache            89         71     -20%
```

Hai bảng trên là ví dụ minh hoạ định dạng. Khi chạy thật, bảng so sánh chỉ dùng số từ usage, không có ước lượng. "Input đã xử lý" là tổng ngữ cảnh gửi đi qua mọi lượt, tức phần chiếm nhiều chi phí nhất của một phiên dài.

### Kiểm chứng một thay đổi

Đừng tin con số quảng cáo, kể cả của repo này. Muốn biết một thay đổi (output style, CLAUDE.md, deny) có lời không:

1. Chọn một việc làm lại được, ví dụ sửa một bug cụ thể trên một commit cố định.
2. Phiên A: cấu hình cũ, làm việc đó.
3. Đưa code về đúng commit ban đầu. Phiên B: cấu hình mới, cùng prompt.
4. `/gon:ngu-canh --ds` lấy hai id, rồi `/gon:ngu-canh --so-sanh A B`.

Output của model không cố định, nên muốn chắc thì chạy mỗi bên hai, ba lần.

Chạy ngoài Claude Code:

```
python3 plugins/gon/skills/ngu-canh/ngu_canh.py                    # phiên mới nhất của thư mục hiện tại
python3 plugins/gon/skills/ngu-canh/ngu_canh.py <session-id> --top 20
python3 plugins/gon/skills/ngu-canh/ngu_canh.py --ds 20
python3 plugins/gon/skills/ngu-canh/ngu_canh.py --so-sanh <id-A> <id-B>
```

### Dữ liệu script đọc

`ngu_canh.py` chỉ đọc transcript phiên trên máy: `$CLAUDE_CONFIG_DIR/projects/*.jsonl`, hoặc `~/.claude/projects/` khi biến đó không đặt. Ngoài `GON_LANG` (ngôn ngữ in ra) không đọc biến môi trường nào khác, không gọi mạng, không ghi file. Test: `python3 -m unittest discover -s tests` (transcript giả lập trong `tests/fixtures/`).

## Kiểm soát ngữ cảnh

Mọi nội dung đã vào ngữ cảnh (file đã đọc, log, kết quả lệnh, output của model) được gửi lại ở mỗi lượt sau. Thứ tự hiệu quả, từ cao xuống thấp:

1. **Deny file sinh tự động.** `templates/settings.json` chặn đọc `node_modules`, build output, lock file, log. Không tốn token nào.
2. **Giữ phiên ngắn.** Xong việc thì `/clear`. Việc còn dở mà ngữ cảnh lớn thì `/compact`.
3. **Giảm nền.** System prompt, mô tả tool, MCP server, CLAUDE.md và memory được nạp trước tin nhắn đầu tiên. Một phiên đo thử: hơn 90k token. Tắt MCP server không dùng; giữ CLAUDE.md dưới khoảng 60 dòng, viết bằng tiếng Anh (tiếng Việt có dấu tốn nhiều token hơn).
4. **Đọc có chọn lọc.** Grep trước, đọc sau; file lớn đọc theo khoảng dòng; không đọc lại file chưa đổi.
5. **Giảm output.** Nội dung model viết ra, kể cả nội dung ghi vào file, nằm lại trong ngữ cảnh. Sửa vài dòng thì dùng diff, không ghi lại cả file. Output style `gon`, `nen`, `loi` nhắm vào phần này.
6. **Rút gọn prompt.** Hiệu quả thấp nhất.

Minify code (dồn dòng, tên biến một ký tự) không nằm trong danh sách: tiết kiệm vài token lúc viết nhưng tốn hơn mỗi lần đọc và sửa.

Mẹo theo từng dòng: [MEO.md](MEO.md).

### Status line

```
■■■■□□□□□□ 41% 82k/200k · gon:nen · Opus
```

Hiển thị mức dùng ngữ cảnh, output style đang bật và model. Xanh dưới 50%, vàng dưới 80%, đỏ từ 80% kèm gợi ý `/compact`. Chạy ngoài model nên không tốn token.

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

## Output style

```
/output-style gon:gon    # ngắn
/output-style gon:nen    # nén tối đa, bỏ từ nối
/output-style gon:loi    # code tối thiểu
```

Quay về mặc định: `/output-style default`.

- Mặc định: "Lỗi xảy ra là do biến `user` có thể là None khi người dùng chưa đăng nhập, vì vậy bạn cần kiểm tra trước khi truy cập thuộc tính `name`."
- `gon`: "`user` là None khi chưa đăng nhập. Kiểm tra `user` trước khi đọc `user.name`."
- `nen`: "`user` = None khi chưa login → `user.name` lỗi. Sửa: check `user` trước."

`loi` áp dụng cho code: đúng phạm vi yêu cầu, không thêm tính năng, không tạo abstraction chỉ dùng một chỗ, kiểm tra các mẫu rút gọn trong [DUONG-TAT.md](DUONG-TAT.md) trước khi viết vòng lặp.

Chi phí: một style thêm 2,6k–3,8k ký tự vào mỗi lượt (khoảng 0,7k–1,9k token, thường nằm trong phần được cache). Lời hay lỗ tuỳ phiên; dùng `--so-sanh` để kiểm chứng.

### Ưu tiên

Cả ba style dùng chung hai mức:

- **P0, không đánh đổi lấy token:** tính đúng, chỉ dẫn rõ ràng của người dùng, báo trạng thái trung thực (lỗi, test hỏng, chỗ chưa chắc), an toàn dữ liệu và thao tác không hoàn tác được, kiểm tra trước khi báo xong.
- **P1, mặc định:** ngắn, ít đọc, ít output. Được vượt khi lợi ích rõ ràng, kèm một dòng lý do.

Kèm theo: chi phí tương xứng giá trị; theo quy ước của repo (code dùng chung theo chuẩn chặt, script dùng một lần linh hoạt hơn); phiên càng dài càng siết; không tiết kiệm giả (không bỏ bước bắt buộc, không trả lời nửa vời, không giấu bớt việc).

## Skill và tác tử phụ khác

```
/gon:chia-viec <việc lớn>    # map, chia việc cho tác tử phụ, chạy song song, kiểm tra
/gon:duong-tat src/          # chỗ code rút gọn được mà giữ nguyên hành vi
/gon:soi-cham src/api        # điểm nghẽn hiệu năng, cách sửa tối thiểu
/gon:nen-prompt CLAUDE.md    # nén prompt hoặc file quy tắc (--en: viết lại bằng tiếng Anh)
```

Hai tác tử phụ chạy Haiku:

- `worker`: việc cơ học có đặc tả rõ (sửa cùng một mẫu trên nhiều file, chạy test rồi tóm tắt lỗi, gom dữ kiện). Chạy song song trên các phạm vi độc lập; gặp chỗ cần phán đoán thì dừng và báo lại.
- `mapper`: chỉ đọc; trước khi sửa vùng code chưa quen, trả về file và khoảng dòng liên quan, hàm có sẵn để tái sử dụng, các vị trí cần sửa, các ràng buộc.

Tác tử phụ có ngữ cảnh riêng và chỉ trả về báo cáo ngắn, nhưng mỗi lần khởi động tốn một phần nền riêng. Chỉ lời với việc lớn; việc từ khoảng ba file trở xuống thì phiên chính tự làm. Đổi model: sửa dòng `model:` trong `plugins/gon/agents/`.

Các file model đọc (output style, tác tử phụ, skill) viết bằng tiếng Anh, dạng quy tắc ngắn.

## Tuỳ chỉnh

Mọi file là Markdown, sửa trực tiếp.

`settings.json`: cần Claude đọc `dist` hay `target` thì xoá dòng tương ứng. Quy tắc `deny` chặn cả sửa và ghi vào đường dẫn đó, và chỉ áp dụng cho tool đọc file của Claude, không chặn lệnh shell. Đây là biện pháp giảm token, không phải biện pháp bảo mật.

Script chỉ dùng thư viện chuẩn Python 3.

## Giấy phép

MIT.
