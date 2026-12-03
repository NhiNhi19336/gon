# gon

Ít mà đủ. Bộ quy tắc và công cụ cho Claude Code: trả lời cụt, code đúng phần lõi, đi đường tắt, và giữ ngữ cảnh gọn như giữ một túi đồ có hạn.

Token là tài nguyên. Ngữ cảnh là túi đồ: thứ gì cũng chiếm chỗ, đầy thì phải vứt. Cả bộ này xoay quanh một câu hỏi: thứ này có đáng mang theo không.

## Luật sinh tồn

1. Mang ít, mang đúng: chỉ đọc thứ cần cho việc đang làm.
2. Đồ đã có trong túi thì đừng nhặt lại.
3. Túi nặng thì cất kho rồi dọn.
4. Có thang máy thì đừng leo bộ.
5. Mương hẹp thì nhảy, mương rộng thì đo.
6. Nói đủ thì dừng.
7. Luật phục vụ việc, không phải việc phục vụ luật.
8. Việc nặng giao xe lu, việc khó để robot.

## Không cứng nhắc

Luật ở đây là mặc định, không phải mục đích. Mục đích là làm đúng việc mà không phí. Model tiết kiệm tới mức không dám đọc file cần đọc, không dám chạy test, đoán bừa thay vì tra, thì hỏng còn nặng hơn model dài dòng. Nên mọi chế độ đều có hai tầng:

- **Luật cứng, không bao giờ đổi lấy vài token:** làm đúng, theo đúng lời người dùng, báo thật (lỗi, test hỏng, chỗ chưa chắc), cẩn thận với dữ liệu và thao tác không hoàn tác được, kiểm tra trước khi nói xong.
- **Luật mềm, linh động khi đáng:** cần hiểu cả file thì đọc cả file; sắp sửa chỗ rủi ro thì chạy đủ bộ test; cần biết thì tra web hoặc gọi tác tử phụ; người dùng đang rối hoặc chuyện quan trọng thì giải thích kỹ. Bước rẻ mà có ích thì cứ làm. Bước tốn kém thì làm nếu cần, kèm một dòng nói vì sao.

Giống hồi đi học:

- **Học bản chất thay vì học thuộc.** Mỗi luật đều ghi rõ nó có để làm gì, nên model làm theo ý chứ không bám từng chữ.
- **Biết vạch đỏ nằm ở đâu.** Vắng ba buổi còn được thi, vắng bốn buổi là cấm thi. Luật cứng là vạch đỏ, không ai bước qua. Luật mềm thì co giãn được.
- **Đầu năm còn nhắc nhở, gần thi thì siết.** Phiên còn mới thì chi thoải mái cho thứ có ích. Phiên đã dài thì cắt mạnh tay và gợi ý bàn giao.
- **Lớp ngoan thì thoải mái hơn, có người bắt chước thì quay về đúng chuẩn.** Model theo phong cách của người dùng và quy ước của dự án. Script dùng một lần thì thả lỏng được. Code người khác sẽ chép theo, như thư viện dùng chung hay ví dụ công khai, thì theo chuẩn chặt.

Có một thứ không có ở đây: lách. Với model, người kiểm tra chính là người dùng và bộ test. Tiết kiệm giả, kiểu bỏ bước cần làm cho trông nhanh, trả lời nửa vời cho đỡ token, giấu bớt việc cho trông gọn, là lừa đúng người mình đang làm cho.

## Cài

Trong Claude Code:

```
/plugin marketplace add NhiNhi19336/gon
/plugin install gon@gon
```

Ba file mẫu trong `templates/` chép tay:

- `CLAUDE.md` chép vào thư mục gốc dự án, rồi điền phần Project.
- `settings.json` chép vào `.claude/settings.json`. Nếu file đó đã có thì gộp mảng `deny` vào.
- `tui.py` là thanh túi, xem mục [Thanh túi](#thanh-túi).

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

`loi` dành cho lúc viết code: giải đúng việc được hỏi, không thêm tính năng, không dựng lớp trừu tượng cho chỗ dùng một lần, và tìm đường tắt trước khi viết vòng lặp. Đường tắt là gì thì xem [DUONG-TAT.md](DUONG-TAT.md): gấp giấy, đi thang máy, nhảy qua mương, bản thô làm bàn đạp, dây chuyền chồng chập, chạy song song, mỗi cái kèm ví dụ code.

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
/gon:bien-hinh <việc lớn>    # chia việc cho robot và xe lu, chạy song song
/gon:soi-tui                 # cái gì đang chiếm chỗ trong túi
/gon:duong-tat src/          # chỗ nào đang leo cầu thang mà có thang máy
/gon:soi-cham src/api        # code chậm ở đâu, sửa tối thiểu thế nào
/gon:nen-prompt CLAUDE.md    # gọt prompt hoặc file quy tắc (--en: viết lại bằng tiếng Anh)
/gon:ban-giao                # cất đồ vào HANDOFF.md trước khi dọn phiên
```

`soi-tui`, `duong-tat` và `soi-cham` cũng tự chạy khi ní hỏi kiểu "sao tốn token thế", "rút gọn đoạn này", "sao chậm".

`duong-tat` trả về từng chỗ kèm số dòng bớt được:

```
utils/report.py:12  đếm bằng dict + vòng lặp → Counter(words).most_common(3)  (-5 dòng)
api/auth.py:40      if/elif trả về từng mã lỗi → bảng tra dict  (-14 dòng)
api/users.py:88     cờ found + break → any(u.banned for u in users)  (-4 dòng)
```

`soi-cham` thì xếp theo mức nặng:

```
[high] api/orders.py:42 - gọi DB lấy khách hàng trong vòng lặp đơn hàng (N+1)
  why: 500 đơn = 500 truy vấn -> fix: lấy một lần bằng WHERE id IN (...)
[med] api/orders.py:58 - kiểm tra mã giảm giá bằng `code in list`
  why: O(n) mỗi lần -> fix: đổi list sang set
```

## Robot và xe lu

Lúc cần robot thì là robot, lúc cần xe lu thì thành xe lu.

- **Robot** là phiên chính: suy nghĩ, thiết kế, sửa chỗ khó, ráp các phần lại. Sửa gọn như tháo lắp linh kiện.
- **Xe lu** (`xe-lu`) là tác tử phụ chạy model rẻ: sửa cùng một kiểu trên hàng loạt file, chạy test rồi tóm tắt lỗi, gom thông tin từ nhiều nơi. Nó cán phẳng cả đoạn đường; gặp chỗ lệch thì xử lý nếu rõ cách, không rõ thì ghi lại cho robot quyết.
- **Dò đường** (`do-duong`) là trinh sát chỉ đọc: đi trước vẽ bản đồ, chỉ ra linh kiện có sẵn để mượn, và đường ngắn nhất để sửa.

Vòng tuần hoàn: dò đường → robot lên kế hoạch → nhiều xe lu cán song song → robot ráp và sửa → xe lu chạy test → robot sửa nốt. Mỗi xe lu có túi riêng và chỉ gửi về báo cáo ngắn, nên túi của robot luôn nhẹ.

Gọi cả vòng:

```
/gon:bien-hinh đổi tên userId thành accountId trong toàn dự án
```

Ba chế độ cũng tự biết lúc nào nên gọi xe lu. Giới hạn được ghi rõ trong luật: mỗi tác tử khởi động với hành trang riêng nên cũng tốn token. Việc lớn thì lời, vì túi robot nhẹ mà xe lu chạy model rẻ. Việc nhỏ, khoảng ba file trở xuống, thì robot tự làm cho nhanh.

Xe lu và dò đường mặc định chạy Haiku. Muốn đổi thì sửa dòng `model:` trong `plugins/gon/agents/`.

Các chế độ còn có lối làm "tiện tay": lệnh độc lập gửi chung một lượt; đang mở file nào thì sửa hết mọi chỗ cần sửa trong file đó; thấy gì dọc đường thì ghi vào hàng chờ chứ không bỏ việc chính. Thứ dài mà nhắc đi nhắc lại thì đặt tên một lần (A = OrderService.applyDiscount) rồi gọi tên, không chép lại.

## Không gian

Mỗi file Claude mở, mỗi đoạn log, mỗi kết quả lệnh đều nằm lại trong túi và bị tính lại ở mọi lượt sau. Quản lý túi quan trọng hơn gõ prompt cụt.

- **Hành trang gốc.** System prompt, mô tả tool, MCP server, CLAUDE.md và memory được nạp trước cả câu đầu tiên. Ở một phiên đo thử, phần này đã hơn 90 nghìn token. MCP server nào không dùng thì tắt, CLAUDE.md giữ dưới khoảng 60 dòng.
- **Đừng nhặt rác.** `templates/settings.json` chặn đọc `node_modules`, thư mục build, file lock, file log.
- **Nhặt đúng món.** Grep trước, đọc sau. File lớn thì chỉ đọc khoảng dòng cần.
- **Sai xe lu đi nhặt.** Việc phải đọc nhiều file hay chạy test dài thì giao `xe-lu`; túi robot chỉ nhận báo cáo.
- **Viết cũng chiếm chỗ.** Nội dung Claude ghi ra file nằm lại trong túi y như đồ nhặt vào. Sửa ba dòng thì đưa ba dòng, đừng ghi lại cả file.
- **Xong việc thì dọn túi:** `/clear`.
- **Việc còn dở mà túi đã nặng:** `/gon:ban-giao` cất đồ vào `HANDOFF.md`, rồi `/clear`, rồi bảo Claude đọc file đó làm tiếp.

Xếp theo mức lời, từ nhiều tới ít: chặn đọc rác và cắt log, giữ phiên ngắn, gọt hành trang gốc, model viết ít lại (`gon`, `nen`, `loi`), cuối cùng mới tới prompt cụt.

Code nén kiểu dồn một dòng, tên biến một chữ thì không nên. Lời vài token lúc viết, mất nhiều hơn mỗi lần đọc lại và sửa. Gọn khác nén.

Mẹo vặt từng dòng: [MEO.md](MEO.md).

## Thanh túi

Hiện ngay dưới ô nhập: túi đầy bao nhiêu, đang bật chế độ nào. Xanh dưới 50%, vàng dưới 80%, đỏ từ 80% kèm lời nhắc bàn giao.

```
■■■■□□□□□□ 41% 82k/200k · gon:nen · Opus
```

Cài: chép `templates/tui.py` vào `~/.claude/tui.py` (repo public thì tải thẳng được):

```
curl -o ~/.claude/tui.py https://raw.githubusercontent.com/NhiNhi19336/gon/main/templates/tui.py
```

Rồi thêm vào `~/.claude/settings.json`:

```json
{
  "statusLine": { "type": "command", "command": "python3 ~/.claude/tui.py" }
}
```

Windows thì đổi `python3` thành `python`.

## Đo

Đừng tin con số quảng cáo, kể cả của repo này. `/gon:soi-tui` đọc nhật ký của phiên đang chạy và cho biết túi đang chứa gì. Ví dụ:

```
Túi: 64.3k token · 22 lượt · 3f1c9a0e.jsonl
  hành trang gốc     21.4k  system prompt, tool, MCP, CLAUDE.md
  đồ nhặt vào       ~28.7k  kết quả tool, tin nhắn
  Claude viết ra      9.6k
  hệ thống chèn      ~4.6k  nhắc nhở, danh sách tool/skill
Nặng nhất:
   ~11.2k  Read      package-lock.json
    ~6.3k  Bash      npm test ×2
    ~4.1k  Read      src/api/orders.ts ×3
Gợi ý:
  - package-lock.json: file rác → chặn trong .claude/settings.json
  - npm test: output dài → | tail -n 50, cờ -q
  - src/api/orders.ts: đọc 3 lần → file chưa đổi thì khỏi đọc lại
```

Số tổng và số Claude viết ra lấy từ số liệu thật mà API trả về mỗi lượt. Số của từng món có dấu `~` là ước lượng: mức tăng thật của mỗi lượt được chia cho các món nhặt vào lượt đó theo kích thước. Script tự đo tỉ lệ ký tự trên token cho từng phiên. Ở một phiên đo thử, một token chỉ khoảng 1,8 ký tự, nên đừng nhẩm theo kiểu bốn ký tự một token.

Chạy ngoài Claude Code cũng được:

```
python3 plugins/gon/skills/soi-tui/soi_tui.py              # phiên mới nhất của thư mục đang đứng
python3 plugins/gon/skills/soi-tui/soi_tui.py <session-id> --top 20
```

## Tuỳ chỉnh

Mọi file đều là Markdown, sửa thoải mái. Quy tắc viết bằng tiếng Anh cho đỡ token, còn Claude vẫn trả lời bằng ngôn ngữ của người dùng.

Với `settings.json`: nếu dự án có thư mục `dist` hay `target` mà ní cần Claude đọc thì xoá dòng đó. Quy tắc `deny` chặn cả việc sửa và ghi vào đường dẫn đó, và nó chỉ chặn công cụ đọc file của Claude, không chặn lệnh shell. Đây là cách tiết kiệm token, không phải cách bảo mật.

Script chỉ dùng thư viện chuẩn của Python 3, không cần cài thêm gì.

## Giấy phép

MIT.
