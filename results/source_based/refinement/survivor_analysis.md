# Quadratic refinement and remaining mutants

## Added checks

- Three cancellation-sensitive cases use a non-unit leading coefficient
  and positive middle coefficients of 0.5, 1, and the next representable
  value above 1. A 70-digit Decimal oracle checks both roots with a
  relative tolerance and zero absolute tolerance, so a near-zero root
  cannot pass by default. Comparing sorted roots allows either order.
  Moving the sign threshold to 1 causes substantial numerical error
  when the mixed formula starts from the cancellation-prone root.
- A non-unit quadratic with irrational complex roots checks both
  conjugates against the result of completing the square.
- Three error cases check the complete exception message for a
  discriminant term lost to rounding and for real and complex root
  overflow. The diagnostic strings are `Insufficient numerical precision`
  and `Root exceeds floating-point range`. The baseline checked these as
  substrings or checked only the exception type.

## Remaining survivors

The three Newton mutants can change binary64 outputs. An isolated
comparison of the original iteration with each mutation gave the
following witnesses. Hexadecimal literals give the exact input and
returned floating-point values.

| Mutant | Square-root input | Original | Mutant |
|---|---|---|---|
| `sqrt_by_newton_5` | `0x1.999999999999ap-4` | `0x1.43d136248490fp-2` | `0x1.43d1362484910p-2` |
| `sqrt_by_newton_7` | `0x1.3d70a3d70a3d7p-2` | `0x1.1d11cd1209b03p-1` | `0x1.1d11cd1209b02p-1` |
| `sqrt_by_newton_16` | `0x1.4ae810a817d52p-51` | `0x1.9cf074116f704p-26` | `0x1.be0693f3755a3p-26` |

The starting-estimate changes in mutants 5 and 7 differ by one ULP in
these examples, which falls within the numerical tolerances used for
ordinary roots. For mutant 16, one iteration produces a change exactly
equal to the floating-point value of `1e-8`. The original performs
another iteration while the mutant exits. This occurs in the tiny-input
region where the source's absolute stopping threshold already limits
relative accuracy. The tests do not assert exact binary64 rounding,
internal iteration counts, or the original approximation error. All
three mutants remain in the denominator.

## Timeouts and limits

- `sqrt_by_newton_15` and `solve_quadratic_18` timed out in both complete runs.
  The former changes the stopping expression from a difference to a
  sum. The latter changes which nonfinite discriminants can reach Newton.
- `solve_quadratic_17` changed from killed to timeout. Its weaker guard
  can send a nonfinite value into Newton. With fail-fast execution, a
  mutant that can both fail an assertion and enter a nonterminating
  path may receive different statuses depending on which test reaches
  it first. The raw result establishes the status change, and does not
  identify the individual test that hit the timeout.

Four former survivors were killed. The extra timeout reduced the net
increase to three kills. Both scores use the same generated inventory
and give timeouts zero credit. The baseline category-partition,
pairwise, and metamorphic selections still address their original
files. The archived complete baseline used the test tree before
`test_quadratic_refinement.py` was added.
