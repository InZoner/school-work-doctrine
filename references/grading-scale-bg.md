# Bulgarian school grading scale (оценяване → 2–6)

## The rule

Наредба № 11 (чл. 9) fixes ONLY the six verbal grades and their qualitative descriptors
(отличен 6 … слаб 2). It does **not** prescribe percentages — the bands are set by the
teacher/school and must be announced to students in advance (чл. 3, ал. 5). The near-universal
school scale, plus the numeric formula, are:

| Оценка | Процент | Формула |
|---|---|---|
| 6 отличен | ≥ 90 % | |
| 5 много добър | 75 – 89 % | Оценка = 2 + 4·(K / N) |
| 4 добър | 50 – 74 % | |
| 3 среден | 25 – 49 % | |
| 2 слаб | < 25 % | |

K = спечелени точки, N = максимум точки. **Ask the teacher for their school's bands** if they
might differ — never invent them, and say which scale you used.

## Points → grade for a max of N

Convert the band edges to integer points by rounding UP at the lower edge; e.g. N=26:
6 → 24–26 · 5 → 20–23 · 4 → 13–19 · 3 → 7–12 · 2 → 0–6.
(25 % of 26 = 6,5 → first integer at grade 3 is 7; 90 % of 26 = 23,4 → grade 6 from 24.)
**Compute the cut points with a script — never eyeball them.**

## Student-facing scale card (printable PNG)

Students need to SEE the scale, not just be told it. A clean card = PIL (present) + DejaVu fonts:

- **Fonts:** `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf` (+ `-Bold`). PIL's default bitmap
  font and reportlab's Type1 fonts render Cyrillic as **boxes** — always register a DejaVu TTF.
- **Layout:** dark header band (title + „Максимум: N точки"), one colour-coded row per grade
  (badge with the number, grade name, points range, %), footer carrying the formula
  `Оценка = 2 + 4 · (точки ÷ N)`.
- **Verify before shipping:** load the rendered PNG with `vision_analyze` and ask whether the
  Cyrillic is legible and nothing is clipped/overlapping — never hand over a text image you have
  not looked at.

For a printed handout of the same material, the `google-workspace` QR-flyer recipe (reportlab +
QR decode check) is the sibling pattern.
