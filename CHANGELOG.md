# Changelog

## 0.1.1 — 2026-12-29

* Equality checks `pho = phở` and `dao = Đào`; docs and README now state that
  the Vietnamese `_ai_` collations ignore only tone marks (and case with
  `_ci`), while `ă â ê ô ơ ư đ` stay distinct — fully mark-free matching needs
  `utf8mb4_uca1400_ai_ci` or a folded column.

## 0.1.0 — 2026-12-29

* `collvi probe`: discover Vietnamese/baseline `utf8mb4` collations, compare
  ordering with the reference Vietnamese order, equality pitfalls, UNIQUE
  collisions; `collvi matrix` multi-version Markdown; CI on MariaDB 10.11,
  11.4 and 11.8.
