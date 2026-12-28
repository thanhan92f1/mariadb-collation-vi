> **English** | [Tiếng Việt](README.vi.md)

# mariadb-collation-vi

How do MariaDB collations sort and compare **Vietnamese**? `collvi` asks a
live server instead of guessing:

* lists the `utf8mb4` Vietnamese collations the server actually has
  (`information_schema.COLLATIONS`) plus a few common baselines
  (`utf8mb4_bin`, `utf8mb4_general_ci`, `utf8mb4_unicode_ci`,
  `utf8mb4_unicode_520_ci`, `utf8mb4_uca1400_ai_ci`);
* sorts ~140 test words with each collation and compares the result with a
  reference Vietnamese order (letters `a ă â b c d đ e ê … ư v x y`, tones
  ngang < huyền < hỏi < ngã < sắc < nặng, then case), reporting
  **inversions** and **merges** (pairs treated as equal), grouped by level;
* checks **equality pitfalls**: `a = á`, `a = ă`, `d = đ`, `Nguyễn = Nguyen`,
  `hoà = hòa` (tone placement), NFC vs NFD, trailing spaces;
* inserts name variants into a **UNIQUE** column to show which ones collide;
* builds a Markdown **compatibility matrix** across server versions.

> An independent personal project. Not an official product of, and not
> endorsed by, the MariaDB Foundation or MariaDB plc. MariaDB is a trademark
> of MariaDB plc / MariaDB Foundation.

## Quick start

```bash
pip install git+https://github.com/thanhan92f1/mariadb-collation-vi@v0.1.0
export MARIADB_HOST=127.0.0.1 MARIADB_USER=root MARIADB_PASSWORD=... MARIADB_DATABASE=test
collvi probe --out my-server.json --details my-server.md   # prints a one-server matrix
collvi matrix a.json b.json c.json > matrix.md            # combine servers
collvi expected                                            # reference order of the test words
```

The probe only creates `TEMPORARY` tables; it needs `CREATE TEMPORARY TABLES`
on the database given in `MARIADB_DATABASE`.

## CI matrix

CI probes **MariaDB 10.11, 11.4 and 11.8** containers on every push, then
builds `collation-matrix.md` (job summary + `collation-matrix` artifact, with
the raw JSON and per-version details). A snapshot is kept in
[docs/matrix.md](docs/matrix.md).

## Reading the results

* `exact`: same order as the reference at every level.
* `merges: N tone`: N pairs that differ only by tone compare equal — expected
  for accent-insensitive (`_ai_`) collations, but it also means a UNIQUE index
  rejects `Hà` once `Ha` exists. Note that the *Vietnamese* `_ai_` collations
  ignore only tone marks: `ă â ê ô ơ ư đ` remain distinct letters
  (`pho` ≠ `phở`, `dao` ≠ `Đào`); fully mark-free matching needs
  `utf8mb4_uca1400_ai_ci` or a folded column.
* `merges: N letter`: letters that Vietnamese treats as different
  (`a`/`ă`/`â`, `d`/`đ`, `o`/`ô`/`ơ`, `u`/`ư`) compare equal.
* `inversions`: the collation orders some pairs differently from the reference
  (for example tone order or `đ` placement). Check the details file before
  relying on `ORDER BY` for Vietnamese lists.

Choosing a collation is a product decision; see
[docs/choosing.md](docs/choosing.md) for the trade-offs.

## License

MIT — see [LICENSE](LICENSE).
