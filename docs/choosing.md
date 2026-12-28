# Choosing a collation for Vietnamese data / Chọn collation cho dữ liệu tiếng Việt

The right collation depends on what the column is for. Run `collvi probe` on
your own server version: the facts below are the questions to ask, the matrix
gives the answers for each version.

| Column purpose | What you want | Typical choice to test |
|---|---|---|
| Display names, sorted lists | Vietnamese order, case-insensitive | a `*_vietnamese_*` collation that shows `exact` or only `case` merges |
| Login / e-mail / codes | exact bytes | `utf8mb4_bin` (or normalise in the app and use `_bin`) |
| Search box, tones optional ("Ha Noi" finds "Hà Nội") | tone-insensitive comparison | `utf8mb4_uca1400_vietnamese_ai_ci` — ignores tones and case only |
| Search box, no marks at all ("ha noi", "pho", "dao" find "Hà Nội", "phở", "Đào") | every mark ignored, `đ` = `d` | `utf8mb4_uca1400_ai_ci`, or better a folded search column (NFD, strip marks, `đ` → `d`) |
| UNIQUE person names | almost never a good idea | add a surrogate key; names are not unique |

Pitfalls the probe checks:

* `_ai_` collations make `Hà` = `Ha` = `Hạ`; a UNIQUE index then rejects
  real, different names. Never put such a collation on a UNIQUE name column.
* The *Vietnamese* `_ai_` collations ignore only **tone marks** (and case with
  `_ci`): `ă â ê ô ơ ư đ` stay distinct letters, so `pho` ≠ `phở`,
  `dao` ≠ `Đào` and `ha noi` ≠ `Hà Nội` (`ô` vs `o`). For search typed with no
  marks at all use the generic `utf8mb4_uca1400_ai_ci` (it also equates
  `d`/`đ`) or a folded column.
* Text typed on some systems is NFD (letter + combining marks). Whether it
  compares equal to NFC text depends on the collation; normalise to NFC in
  the application before writing.
* Old vs new tone placement (`hòa` / `hoà`) are different strings; normalise
  the placement in the application if you need them equal.
* PAD SPACE collations ignore trailing spaces in `=`; `_nopad_` ones do not.

---

**Tóm tắt (VI):** chọn collation theo mục đích của cột. Cột hiển thị/sắp xếp:
collation tiếng Việt cho kết quả `exact` hoặc chỉ gộp chữ hoa/thường. Cột đăng
nhập, mã: `utf8mb4_bin`. Ô tìm kiếm bỏ qua dấu thanh:
`utf8mb4_uca1400_vietnamese_ai_ci` — collation này chỉ bỏ qua dấu thanh (và
hoa/thường), còn `ă â ê ô ơ ư đ` vẫn là chữ riêng nên `pho` ≠ `phở`,
`dao` ≠ `Đào`. Ô tìm kiếm gõ không dấu hoàn toàn: `utf8mb4_uca1400_ai_ci` (coi
cả `đ` = `d`) hoặc tốt hơn là cột tìm kiếm đã bỏ dấu. Tuyệt đối không đặt UNIQUE
trên tên người với collation `_ai_`. Luôn chuẩn hoá NFC và vị
trí dấu thanh ở phía ứng dụng trước khi ghi.
