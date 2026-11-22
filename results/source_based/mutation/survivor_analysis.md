# Surviving mutants and timeouts

[Mutmut's source diffs](surviving_diffs.txt) list every distinct survivor,
with the suites in which it survived. The IDs below use the function name
and the numeric suffix from Mutmut's full ID.

## Quadratic solver

The same seven mutants survived category-partition and the complete
functional suite.

| Mutant | Change | Why it survives |
|---|---|---|
| `sqrt_by_newton_5`, `_7` | Start Newton iteration with `(1 + value) * 2` or `(2 + value) / 2` | The observed roots converge within the asserted tolerances. Tests check the returned roots and do not observe the starting estimate or iteration count. |
| `sqrt_by_newton_16` | Stop on a change of `<= 1e-8` instead of `< 1e-8` | The change affects the equality boundary. The tested roots and tolerances expose no difference there. |
| `solve_quadratic_22`, `_45`, `_83` | Surround a precision or root-overflow message with `XX` | The precision and overflow assertions search for the expected message as a substring or check the exception type alone. |
| `solve_quadratic_64` | Change the sign threshold from `b > 0` to `b > 1` | Existing cases do not expose a changed successful result for `0 < b <= 1`. For example, `(a, b, c) = (1, 1, -2)` would reverse the ordered result from `(-2, 1)` to `(1, -2)`. The root set is the same for this example. |

Pairwise had 36 survivors. Its successful cases have `a = ±1`, so
mutations such as replacing division by `a` with multiplication by `a`
are masked. Its generated rows contain no repeated root or root overflow.
The order-insensitive root comparison accepts swaps caused by several
sign-selection changes, and the precision check asserts only the
exception type.

Metamorphic testing had 31 survivors. Its inputs stay within moderate,
valid coefficient choices, leaving rejection messages, overflow
handling, and precision boundaries unverified. Some systematic changes
also preserve the relations themselves. For example, negating both real
roots by changing the sign of `q` can still satisfy coefficient scaling,
reflection, and reciprocal checks. The relations therefore allow some
incorrect absolute roots that the direct and category-partition oracles
detect.

## Date converter

All date mutants were killed by category-partition and by the complete
suite. Every date survivor from an individual technique changes an error
message to `None`, changes its case, or surrounds it with `XX`.

- Pairwise had eight survivors. Its fixed-width strings exercise calendar
  acceptance and rejection, leaving the non-string and malformed-format
  error messages unobserved.
- Metamorphic testing had twelve survivors. Its transformations stay
  within valid Gregorian dates and leave all three error messages
  unobserved, including the invalid-calendar message.

## Timeouts and interpretation

All timeouts came from the quadratic module. Newton mutant
`sqrt_by_newton_15` replaces the difference of successive estimates with
their sum and timed out in every suite. Solver mutants
`solve_quadratic_17` and `_18` change the discriminant guard and can
allow nonfinite intermediates to reach Newton iteration. Mutant 17
timed out in category-partition, survived metamorphic, and was killed
by pairwise and the complete suite. Mutant 18 timed out in
category-partition and the complete suite. Mutmut runs associated tests
with pytest's fail-fast option, so a failing case can end a run before
a later case reaches a nonterminating path.

The score uses killed divided by all generated mutants. Timeouts and
survivors receive no kill credit. The experiment did not try to prove
mutants equivalent or remove them from the denominator. Test selections
differ in size and input domain. Results reflect these specific suites,
Mutmut 3.8.0's operators and per-function test association, and its
timeout behavior on this machine.
