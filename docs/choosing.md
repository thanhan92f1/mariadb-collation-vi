# Choosing a collation for Vietnamese data / Chọn collation cho dữ liệu tiếng Việt

The right collation depends on what the column is for. Run `collvi probe` on
your own server version: the facts below are the questions to ask, the matrix
gives the answers for each version.

| Column purpose | What you want | Typical choice to test |
|---|---|---|
| Display names, sorted lists | Vietnamese order, case-insensitive | a `*_vietnamese_*` collation that shows `exact` or only `case` merges |
| Login / e-mail / codes | exact bytes | `utf8mb4_bin` (or normalise in the app and use `_bin`) |
| Search box ("ha noi" finds "Hà Nội") | accent-insensitive comparison | an `_ai_ci` collation — but never on a UNIQUE column of names |
| UNIQUE person names | almost never a good idea | add a surrogate key; names are not unique |

Pitfalls the probe checks:

* `_ai_` collations make `Hà` = `Ha` = `Hạ`; a UNIQUE index then rejects
  real, different names.
* Text typed on some systems is NFD (letter + combining marks). Whether it
  compares equal to NFC text depends on the collation; normalise to NFC in
  the application before writing.
* Old vs new tone placement (`hòa` / `hoà`) are different strings; normalise
  the placement in the application if you need them equal.
* PAD SPACE collations ignore trailing spaces in `=`; `_nopad_` ones do not.

---

**Tóm tắt (VI):** chọn collation theo mục đích của cột. Cột hiển thị/sắp xếp:
collation tiếng Việt cho kết quả `exact` hoặc chỉ gộp chữ hoa/thường. Cột đăng
nhập, mã: `utf8mb4_bin`. Ô tìm kiếm không dấu: collation `_ai_ci`, nhưng tuyệt
đối không đặt UNIQUE trên tên người với collation đó. Luôn chuẩn hoá NFC và vị
trí dấu thanh ở phía ứng dụng trước khi ghi.
