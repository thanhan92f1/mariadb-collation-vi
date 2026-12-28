> [English](README.md) | **Tiếng Việt**

# mariadb-collation-vi

Các collation của MariaDB sắp xếp và so sánh **tiếng Việt** ra sao? `collvi`
hỏi thẳng máy chủ thay vì đoán:

* liệt kê các collation tiếng Việt của `utf8mb4` mà máy chủ thực sự có
  (`information_schema.COLLATIONS`) cùng vài collation phổ biến để đối chiếu
  (`utf8mb4_bin`, `utf8mb4_general_ci`, `utf8mb4_unicode_ci`,
  `utf8mb4_unicode_520_ci`, `utf8mb4_uca1400_ai_ci`);
* sắp xếp khoảng 140 từ thử bằng từng collation rồi so với thứ tự tiếng Việt
  chuẩn (chữ cái `a ă â b c d đ e ê … ư v x y`, thanh ngang < huyền < hỏi <
  ngã < sắc < nặng, sau đó đến chữ hoa/thường), báo cáo các **cặp đảo thứ
  tự** và các **cặp bị gộp** (bị coi là bằng nhau), nhóm theo mức khác biệt;
* kiểm tra **bẫy so sánh bằng**: `a = á`, `a = ă`, `d = đ`, `Nguyễn = Nguyen`,
  `hoà = hòa` (vị trí dấu), NFC với NFD, khoảng trắng cuối chuỗi;
* chèn các biến thể của tên vào cột **UNIQUE** để xem giá trị nào bị trùng;
* dựng **ma trận tương thích** dạng Markdown qua nhiều phiên bản máy chủ.

> Dự án cá nhân độc lập. Không phải sản phẩm chính thức của, và không được
> MariaDB Foundation hay MariaDB plc bảo trợ. MariaDB là nhãn hiệu của
> MariaDB plc / MariaDB Foundation.

## Bắt đầu nhanh

```bash
pip install git+https://github.com/thanhan92f1/mariadb-collation-vi@v0.1.0
export MARIADB_HOST=127.0.0.1 MARIADB_USER=root MARIADB_PASSWORD=... MARIADB_DATABASE=test
collvi probe --out may-chu.json --details may-chu.md   # in ma trận cho một máy chủ
collvi matrix a.json b.json c.json > matrix.md        # gộp nhiều máy chủ
collvi expected                                        # thứ tự chuẩn của bộ từ thử
```

Công cụ chỉ tạo bảng `TEMPORARY`; tài khoản cần quyền `CREATE TEMPORARY
TABLES` trên cơ sở dữ liệu ghi ở `MARIADB_DATABASE`.

## Ma trận trong CI

Mỗi lần push, CI chạy thử trên container **MariaDB 10.11, 11.4 và 11.8**, rồi
dựng `collation-matrix.md` (trong phần tóm tắt job và artifact
`collation-matrix`, kèm JSON thô và chi tiết từng phiên bản). Bản chụp được
lưu ở [docs/matrix.md](docs/matrix.md).

## Đọc kết quả

* `exact`: cùng thứ tự với chuẩn ở mọi mức.
* `merges: N tone`: N cặp chỉ khác nhau về dấu thanh bị coi là bằng nhau —
  bình thường với collation không phân biệt dấu (`_ai_`), nhưng cũng có nghĩa
  là chỉ mục UNIQUE sẽ từ chối `Hà` khi đã có `Ha`. Lưu ý collation `_ai_`
  *tiếng Việt* chỉ bỏ qua dấu thanh: `ă â ê ô ơ ư đ` vẫn là chữ riêng
  (`pho` ≠ `phở`, `dao` ≠ `Đào`); muốn khớp hoàn toàn không dấu cần
  `utf8mb4_uca1400_ai_ci` hoặc cột đã bỏ dấu.
* `merges: N letter`: các chữ cái mà tiếng Việt coi là khác nhau
  (`a`/`ă`/`â`, `d`/`đ`, `o`/`ô`/`ơ`, `u`/`ư`) bị coi là bằng nhau.
* `inversions`: collation xếp một số cặp khác với chuẩn (ví dụ thứ tự dấu
  thanh hay vị trí của `đ`). Hãy xem tệp chi tiết trước khi dựa vào
  `ORDER BY` để hiển thị danh sách tiếng Việt.

Chọn collation là quyết định của sản phẩm; xem
[docs/choosing.md](docs/choosing.md) để cân nhắc.

## Giấy phép

MIT — xem [LICENSE](LICENSE).
