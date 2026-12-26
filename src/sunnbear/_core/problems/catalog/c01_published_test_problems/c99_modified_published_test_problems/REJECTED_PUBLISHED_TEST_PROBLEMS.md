# Published test problems that the benchmark suite pipeline rejects

The validation stage of the benchmark suite pipeline, `sunnbear._core.benchmark.suites.pipeline`, rejects every test problem that does not satisfy the benchmark suite inclusion conditions. This file lists each published test problem that the validation stage rejects, from the formulas of category 1 outside subcategory 1.99, with the decision taken for it:

- **all parameter tuples modified:** formula 1.99.x.y.z modifies every parameter tuple of formula 1.x.y.z;
- **some parameter tuples modified:** formula 1.99.x.y.z holds only some parameter tuples of formula 1.x.y.z, the ones that need the modification;
- **no action:** the published test problem keeps its rejection, for the reason in its table row.

`ModifiedPublishedTestProblems` states the rules of subcategory 1.99, and the docstring of each formula of subcategory 1.99 describes the formula's modification in full. The table names the modification in short, and marks the modifications that change what the test problem tests.

The column "Rejection reason" holds the reason with which the validation stage rejects the candidate.

Which test problems the validation stage rejects depends on:

- the formulas;
- the stage's checks;
- the installed version of snuffled, whose diagnostics the validation stage uses to reject test problems;
- the shipped Monte Carlo tuple set, which supplies the values of each formula's parameter `c` for every check after c-range calibration.

After a change of any of them, running the pipeline, as `python -m sunnbear._core.benchmark.suites.pipeline --workspace <dir>`, shows whether this file needs an update.

For some values of `c` of the shipped Monte Carlo tuple set, bisection can evaluate f at a float where f is exactly 0, and then stops before its fixed number of evaluations, so the validation stage rejects the test problem with `bisection_count_not_exact`.

Where f is exactly 0 only at a few floats next to the root, bisection stops at the float nearest the root. Neither an equivalent form without cancellation nor a tiny linear term changes where bisection stops:

- each removes the exact zeros on a range of floats around the root;
- a tiny linear term is 0 at the float nearest the root too.

The row of an unmodified test problem whose f is exactly 0 only at a few floats next to the root gives the reason "f is exactly 0 at a few floats next to the root".

Where f is exactly 0 only at a few floats next to the root, a shift of x that moves the root to 0 can help, because floats lie closer together next to 0, so a midpoint of bisection rarely lands on the float nearest the root.

For `f1.1.12.3`, whose interval holds 3 roots, the shift moves the middle root to 0. Bisection never converges to that root; the shift helps because it moves the largest root from 3 to 1, where floats lie closer together.

Subcategory 1.99 makes this shift only where the root is a whole number and the shifted test problem passes the validation stage. For another root, the shifted function would need rounded constants that the published function does not have.

| Published test problem | Rejection reason | Decision | Modified test problem | Modification, or reason for no action | Changes what the test problem tests |
|---|---|---|---|---|---|
| `f1.1.1.4[n=2]` | `function_linear` | no action |  | f is a straight line; a modification that bends it would change what the test problem tests |  |
| `f1.1.4.3[a=0,b=1.5,c_scale=1]` | `calibration_fails_at_first_probe` | some parameter tuples modified | `f1.99.1.4.3` | interval changed to `[0.02, 1.5]` |  |
| `f1.1.6.2[n=27]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.6.2[n=27]` | f in an equivalent form without cancellation |  |
| `f1.1.6.2[n=31]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.6.2[n=31]` | f in an equivalent form without cancellation |  |
| `f1.1.7.7[a=-1,b=4,c_scale=10]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.7.7[a=-1,b=4,c_scale=10]` | a tiny linear term added to f | yes |
| `f1.1.7.7[a=-2,b=5,c_scale=10]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.7.7[a=-2,b=5,c_scale=10]` | a tiny linear term added to f | yes |
| `f1.1.7.7[a=-1,b=10,c_scale=10]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.7.7[a=-1,b=10,c_scale=10]` | a tiny linear term added to f | yes |
| `f1.1.7.7[a=-5,b=50,c_scale=100]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.7.7[a=-5,b=50,c_scale=100]` | a tiny linear term added to f | yes |
| `f1.1.7.7[a=-10,b=100,c_scale=100]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.7.7[a=-10,b=100,c_scale=100]` | a tiny linear term added to f | yes |
| `f1.1.9.3` | `function_linear` | no action |  | f is a straight line; a modification that bends it would change what the test problem tests |  |
| `f1.1.10.15` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.10.15` | f in an equivalent form without cancellation |  |
| `f1.1.12.2[a=2.6,b=4.6,c_scale=1]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.12.2[a=2.6,b=4.6,c_scale=1]` | f in an equivalent form without cancellation |  |
| `f1.1.12.2[a=2.6,b=3.6,c_scale=1]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.12.2[a=2.6,b=3.6,c_scale=1]` | f in an equivalent form without cancellation |  |
| `f1.1.12.3[a=0,b=3.14159265359,c_scale=1]` | `bisection_count_not_exact` | some parameter tuples modified | `f1.99.1.12.3` | x shifted so that the interval becomes `[-2, pi - 2]`; f in an equivalent form without cancellation |  |
| `f1.1.12.4` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.12.4` | f in an equivalent form without cancellation |  |
| `f1.1.12.6` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.1.12.6` | interval changed to `[-1.02, 1]` |  |
| `f1.1.13.5[a=-1,b=4,c_scale=10]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.13.5[a=-1,b=4,c_scale=10]` | a tiny linear term added to f | yes |
| `f1.1.13.5[a=-2,b=5,c_scale=10]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.13.5[a=-2,b=5,c_scale=10]` | a tiny linear term added to f | yes |
| `f1.1.13.5[a=-1,b=10,c_scale=10]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.13.5[a=-1,b=10,c_scale=10]` | a tiny linear term added to f | yes |
| `f1.1.13.5[a=-5,b=50,c_scale=100]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.13.5[a=-5,b=50,c_scale=100]` | a tiny linear term added to f | yes |
| `f1.1.13.5[a=-10,b=100,c_scale=100]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.1.13.5[a=-10,b=100,c_scale=100]` | a tiny linear term added to f | yes |
| `f1.1.14.2` | `calibration_no_sign_change_within_limit_at_0` | no action |  | f is exactly 0 at `a`, and the interval holds no other root |  |
| `f1.1.14.3` | `function_linear` | no action |  | f is a straight line; a modification that bends it would change what the test problem tests |  |
| `f1.1.15.5[k=1.2,a=0,b=2,c_scale=1]` | `calibration_no_sign_change_within_limit_at_0` | some parameter tuples modified | `f1.99.1.15.5[k=1.2]` | interval changed to `[0.02, 2]` |  |
| `f1.1.15.6` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.1.15.6` | interval changed to `[0, 1.98]` |  |
| `f1.1.15.9` | `function_linear` | no action |  | f is a straight line; a modification that bends it would change what the test problem tests |  |
| `f1.1.15.14[a=19,b=21,c_scale=1]` | `calibration_no_sign_change_within_limit_at_0` | some parameter tuples modified | `f1.99.1.15.14` | interval changed to `[19.02, 21]`; the modified test problem is rejected by `bisection_count_not_exact` |  |
| `f1.1.15.20` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.1.15.20` | interval changed to `[-3, 0.96]`; the modified test problem is rejected by `bisection_count_not_exact` |  |
| `f1.1.15.23` | `calibration_no_sign_change_within_limit_at_0` | no action |  | the root has even multiplicity, so f does not change sign |  |
| `f1.2.1.5[n=25]` | `bisection_count_not_exact` | some parameter tuples modified | `f1.99.2.1.5[n=25]` | a tiny linear term added to f |  |
| `f1.2.1.6` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.2.1.6` | a tiny linear term added to f | yes |
| `f1.2.3.4[w1=1,w2=0,n=9]` | `bisection_count_not_exact` | no action |  | f is exactly 0 at a few floats next to the root |  |
| `f1.2.8.3` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.2.8.3` | x shifted so that the interval becomes `[-0.2, 0.1]`; f in an equivalent form without cancellation |  |
| `f1.2.9.3` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.2.9.3` | x shifted so that the interval becomes `[-0.5, 1]`; f in an equivalent form without cancellation |  |
| `f1.2.10.2` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.2.10.2` | x shifted so that the interval becomes `[-0.5, 0.5]`; f in an equivalent form without cancellation |  |
| `f1.2.10.4` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.2.10.4` | f in an equivalent form without cancellation |  |
| `f1.2.10.6` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.2.10.6` | f in an equivalent form without cancellation |  |
| `f1.2.12.3` | `bisection_count_not_exact` | no action |  | f is exactly 0 at a few floats next to the root |  |
| `f1.2.12.6` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.2.12.6` | x shifted so that the interval becomes `[-0.5, 1]`; f in an equivalent form without cancellation |  |
| `f1.2.12.10` | `bisection_count_not_exact` | no action |  | f is exactly 0 at a few floats next to the root |  |
| `f1.2.13.8` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.2.13.8` | interval changed to `[-6, -0.9]` |  |
| `f1.2.13.9` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.2.13.9` | interval changed to `[-1, 2]` |  |
| `f1.2.13.11` | `calibration_no_sign_change_within_limit_at_0` | no action |  | f has no real root |  |
| `f1.3.1.5` | `bound_to_width_ratio` | all parameter tuples modified | `f1.99.3.1.5` | x shifted so that the interval becomes `[-0.0005, 0.0002]`; f in an equivalent form without cancellation |  |
| `f1.3.2.6[a=1e-05,b=20]` | `calibration_no_sign_change_within_limit_at_0` | some parameter tuples modified | `f1.99.3.2.6` | interval changed to `[0.08, 20]` |  |
| `f1.3.2.12[k=1000,a=-4,b=4.1,c_scale=10]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.3.2.12[k=1000,a=-4,b=4.1,c_scale=10]` | a tiny linear term added to f | yes |
| `f1.3.2.12[k=1000,a=0.5,b=2,c_scale=1]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.3.2.12[k=1000,a=0.5,b=2,c_scale=1]` | a tiny linear term added to f | yes |
| `f1.3.2.13[m=1e-11,a=-10^13,b=10^13,c_scale=10^13]` | `function_linear` | no action |  | f is a straight line; a modification that bends it would change what the test problem tests |  |
| `f1.3.2.13[m=1e-11,a=-10^11,b=10^8,c_scale=10^11]` | `function_linear` | no action |  | f is a straight line; a modification that bends it would change what the test problem tests |  |
| `f1.3.2.17[a=0.988,b=1.012,c_scale=0.01]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.3.2.17[a=0.988,b=1.012,c_scale=0.01]` | f in an equivalent form without cancellation; the modified test problem is rejected by `bisection_count_not_exact` | yes |
| `f1.3.2.17[a=0.99,b=1.013,c_scale=0.01]` | `calibration_fails_at_benchmark_c_values` | all parameter tuples modified | `f1.99.3.2.17[a=0.99,b=1.013,c_scale=0.01]` | f in an equivalent form without cancellation; the modified test problem is rejected by `bisection_count_not_exact` | yes |
| `f1.3.3.2[a=5,b=12,c_scale=10]` | `calibration_no_sign_change_within_limit_at_0` | some parameter tuples modified | `f1.99.3.3.2` | interval changed to `[5, 7.7]` | yes |
| `f1.3.3.3` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.3.3.3` | interval changed to `[-0.2, 1]` | yes |
| `f1.3.3.4` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.3.3.4` | interval changed to `[-2, 1]` | yes |
| `f1.3.4.4` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.3.4.4` | f in an equivalent form without cancellation |  |
| `f1.3.4.6` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.3.4.6` | f in an equivalent form without cancellation |  |
| `f1.3.4.14` | `snuffled_f_raises` | all parameter tuples modified | `f1.99.3.4.14` | f returns 0 at the pole |  |
| `f1.3.5.6` | `calibration_fails_at_first_probe` | no action |  | rounding noise: the first value of `c` that the validation stage tries, a shift along x, takes `f(a)` from about -0.95 to about -0.008 |  |
| `f1.3.5.7` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.3.5.7` | a tiny linear term added to f | yes |
| `f1.3.6.1[n=2]` | `function_linear` | no action |  | f is a straight line; a modification that bends it would change what the test problem tests |  |
| `f1.3.6.2[a=-1,b=4,c_scale=10]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.3.6.2[a=-1,b=4,c_scale=10]` | a tiny linear term added to f | yes |
| `f1.3.6.2[a=-1.1234,b=4.4567,c_scale=10]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.3.6.2[a=-1.1234,b=4.4567,c_scale=10]` | a tiny linear term added to f | yes |
| `f1.3.6.21[a=-2.0001,b=1.0001,c_scale=1]` | `function_linear` | no action |  | f is a straight line; a modification that bends it would change what the test problem tests |  |
| `f1.3.6.21[a=-10^-4,b=1.0001,c_scale=1]` | `function_linear` | no action |  | f is a straight line; a modification that bends it would change what the test problem tests |  |
| `f1.3.6.21[a=-1000,b=1,c_scale=1000]` | `function_linear` | no action |  | f is a straight line; a modification that bends it would change what the test problem tests |  |
| `f1.3.6.25[x1=0,x2=157.08,y1=1012,y2=-1114]` | `function_linear` | no action |  | f is a straight line; a modification that bends it would change what the test problem tests |  |
| `f1.3.6.27` | `bisection_count_not_exact` | no action |  | f is exactly 0 at a few floats next to the root |  |
| `f1.3.6.28[a=1.001,b=2.001,c_scale=1]` | `bisection_count_not_exact` | no action |  | f is exactly 0 at a few floats next to the root |  |
| `f1.3.6.28[a=2.5,b=10,c_scale=10]` | `bisection_count_not_exact` | some parameter tuples modified | `f1.99.3.6.28` | x shifted so that the interval becomes `[-0.5, 7]`; f in an equivalent form without cancellation |  |
| `f1.3.7.4` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.3.7.4` | x shifted so that the interval becomes `[-0.1, 0.1]`; f in an equivalent form without cancellation |  |
| `f1.3.9.2` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.3.9.2` | interval changed to `[0.03, 2.718281828459045]` |  |
| `f1.3.10.12[a=1,b=3.4,c_scale=1]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.3.10.12[a=1,b=3.4,c_scale=1]` | f in an equivalent form without cancellation | yes |
| `f1.3.10.12[a=1,b=2.5,c_scale=1]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.3.10.12[a=1,b=2.5,c_scale=1]` | f in an equivalent form without cancellation | yes |
| `f1.3.10.13` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.3.10.13` | interval changed to `[-2.04, 1.96]` | yes |
| `f1.4.1.3` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.4.1.3` | a tiny linear term added to f | yes |
| `f1.4.1.4` | `bisection_count_not_exact` | no action |  | f is exactly 0, by underflow, on most of the interval; the test problem tests that flat 0 |  |
| `f1.4.1.5[a=1.000000001,b=3.999999999,c_scale=1]` | `calibration_c_range_too_narrow` | all parameter tuples modified | `f1.99.4.1.5[a=1.03,b=3.97,c_scale=1]` | interval changed to `[1.03, 3.97]` | yes |
| `f1.4.1.5[a=4.000000001,b=8.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=4.05,b=8.95,c_scale=10]` | interval changed to `[4.05, 8.95]` | yes |
| `f1.4.1.5[a=9.000000001,b=15.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=9.07,b=15.93,c_scale=10]` | interval changed to `[9.07, 15.93]` | yes |
| `f1.4.1.5[a=16.000000001,b=24.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=16.09,b=24.91,c_scale=10]` | interval changed to `[16.09, 24.91]` | yes |
| `f1.4.1.5[a=25.000000001,b=35.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=25.1,b=35.9,c_scale=10]` | interval changed to `[25.1, 35.9]` | yes |
| `f1.4.1.5[a=36.000000001,b=48.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=36.1,b=48.9,c_scale=10]` | interval changed to `[36.1, 48.9]` | yes |
| `f1.4.1.5[a=49.000000001,b=63.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=49.2,b=63.8,c_scale=10]` | interval changed to `[49.2, 63.8]` | yes |
| `f1.4.1.5[a=64.000000001,b=80.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=64.2,b=80.8,c_scale=10]` | interval changed to `[64.2, 80.8]` | yes |
| `f1.4.1.5[a=81.000000001,b=99.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=81.2,b=99.8,c_scale=10]` | interval changed to `[81.2, 99.8]` | yes |
| `f1.4.1.5[a=100.000000001,b=120.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=100.2,b=120.8,c_scale=10]` | interval changed to `[100.2, 120.8]` | yes |
| `f1.4.1.5[a=121.000000001,b=143.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=121.2,b=143.8,c_scale=10]` | interval changed to `[121.2, 143.8]` | yes |
| `f1.4.1.5[a=144.000000001,b=168.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=144.3,b=168.7,c_scale=10]` | interval changed to `[144.3, 168.7]` | yes |
| `f1.4.1.5[a=169.000000001,b=195.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=169.3,b=195.7,c_scale=10]` | interval changed to `[169.3, 195.7]` | yes |
| `f1.4.1.5[a=196.000000001,b=224.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=196.3,b=224.7,c_scale=10]` | interval changed to `[196.3, 224.7]` | yes |
| `f1.4.1.5[a=225.000000001,b=255.999999999,c_scale=10]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=225.3,b=255.7,c_scale=10]` | interval changed to `[225.3, 255.7]` | yes |
| `f1.4.1.5[a=256.000000001,b=288.999999999,c_scale=100]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=256.3,b=288.7,c_scale=100]` | interval changed to `[256.3, 288.7]` | yes |
| `f1.4.1.5[a=289.000000001,b=323.999999999,c_scale=100]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=289.4,b=323.6,c_scale=100]` | interval changed to `[289.4, 323.6]` | yes |
| `f1.4.1.5[a=324.000000001,b=360.999999999,c_scale=100]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=324.4,b=360.6,c_scale=100]` | interval changed to `[324.4, 360.6]` | yes |
| `f1.4.1.5[a=361.000000001,b=399.999999999,c_scale=100]` | `calibration_fails_at_first_probe` | all parameter tuples modified | `f1.99.4.1.5[a=361.4,b=399.6,c_scale=100]` | interval changed to `[361.4, 399.6]` | yes |
| `f1.4.2.2[a=0,b=2,c_scale=1]` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.4.2.2[a=-1,b=1,c_scale=1]` | x shifted so that the interval becomes `[-1, 1]`; f in an equivalent form without cancellation |  |
| `f1.4.2.2[a=0.998,b=1.002,c_scale=0.01]` | `bound_to_width_ratio` | all parameter tuples modified | `f1.99.4.2.2[a=-0.002,b=0.002,c_scale=0.01]` | x shifted so that the interval becomes `[-0.002, 0.002]`; f in an equivalent form without cancellation | yes |
| `f1.4.2.6` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.4.2.6` | f in an equivalent form without cancellation |  |
| `f1.4.2.7` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.4.2.7` | a tiny linear term added to f | yes |
| `f1.4.2.8` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.2.8` | interval changed to `[-3, 4]` |  |
| `f1.4.3.1[M=200,a=0.8,b=1.8,c_scale=1]` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.3.1[M=200,a=-0.01,b=0,c_scale=0.01]` | x shifted so that the interval becomes `[-0.01, 0]` | yes |
| `f1.4.3.1[M=2000,a=0.8,b=1.8,c_scale=1]` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.3.1[M=2000,a=-0.001,b=0,c_scale=0.001]` | x shifted so that the interval becomes `[-0.001, 0]` | yes |
| `f1.4.3.1[M=20000,a=0.8,b=1.8,c_scale=1]` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.3.1[M=20000,a=-10^-4,b=0,c_scale=10^-4]` | x shifted so that the interval becomes `[-0.0001, 0]` | yes |
| `f1.4.3.1[M=2e+05,a=0.8,b=1.8,c_scale=1]` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.3.1[M=2e+05,a=-1e-05,b=0,c_scale=1e-05]` | x shifted so that the interval becomes `[-1e-05, 0]` | yes |
| `f1.4.3.1[M=2e+06,a=0.8,b=1.8,c_scale=1]` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.3.1[M=2e+06,a=-1e-06,b=0,c_scale=1e-06]` | x shifted so that the interval becomes `[-1e-06, 0]` | yes |
| `f1.4.3.1[M=2e+07,a=0.8,b=1.8,c_scale=1]` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.3.1[M=2e+07,a=-1e-07,b=0,c_scale=1e-07]` | x shifted so that the interval becomes `[-1e-07, 0]` | yes |
| `f1.4.3.1[M=2e+06,a=1.04999,b=1.05001,c_scale=1e-05]` | `bound_to_width_ratio` | all parameter tuples modified | `f1.99.4.3.1[M=2e+06,a=-1e-05,b=0,c_scale=1e-05]` | x shifted so that the interval becomes `[-1e-05, 0]` | yes |
| `f1.4.3.1[M=2e+07,a=1.04999,b=1.05001,c_scale=1e-05]` | `bound_to_width_ratio` | all parameter tuples modified | `f1.99.4.3.1[M=2e+07,a=-1e-05,b=0,c_scale=1e-05]` | x shifted so that the interval becomes `[-1e-05, 0]` | yes |
| `f1.4.3.3[alpha=0.5]` | `calibration_no_sign_change_within_limit_at_0` | no action |  | f is exactly 0 at `a`, and the interval holds no other root |  |
| `f1.4.3.3[alpha=1]` | `calibration_no_sign_change_within_limit_at_0` | no action |  | f is exactly 0 at `a`, and the interval holds no other root |  |
| `f1.4.3.3[alpha=2]` | `calibration_no_sign_change_within_limit_at_0` | no action |  | f is exactly 0 at `a`, and the interval holds no other root |  |
| `f1.4.3.5[mu=3.4]` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.3.5[mu=3.4,a=0.01,b=1,c_scale=1]` | interval changed to `[0.01, 1]` |  |
| `f1.4.3.5[mu=3.5]` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.3.5[mu=3.5,a=0.01,b=1,c_scale=1]` | interval changed to `[0.01, 1]` |  |
| `f1.4.3.5[mu=3.99]` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.3.5[mu=3.99,a=0.01,b=1,c_scale=1]` | interval changed to `[0.01, 1]` |  |
| `f1.4.3.6` | `calibration_no_sign_change_within_limit_at_0` | no action |  | f is exactly 0 at `a`, and the interval holds no other root |  |
| `f1.4.4.1` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.4.1` | interval changed to `[0.04, 4]` |  |
| `f1.4.4.2` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.4.4.2` | f in an equivalent form without cancellation; the modified test problem is rejected by `bisection_count_not_exact` | yes |
| `f1.4.4.5[a=0,b=31.4159265359,c_scale=10]` | `calibration_no_sign_change_within_limit_at_0` | some parameter tuples modified | `f1.99.4.4.5` | interval changed to `[0, 30]` |  |
| `f1.4.4.6` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.4.6` | interval changed to `[-1, 1]` |  |
| `f1.4.4.13` | `snuffled_f_raises` | all parameter tuples modified | `f1.99.4.4.13` | f returns 0 at the pole |  |
| `f1.4.4.14` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.4.4.14` | f in an equivalent form without cancellation |  |
| `f1.4.4.15` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.4.15` | interval changed to `[2, 31.41592653589793]` | yes |
| `f1.4.5.2[a=2.14159265359,b=3.14159265359,c_scale=1]` | `calibration_no_sign_change_within_limit_at_0` | no action |  | the roots lie too close to `pi` for float64: f has the same sign at both bounds |  |
| `f1.4.5.2[a=3.14159265359,b=4.14159265359,c_scale=1]` | `calibration_no_sign_change_within_limit_at_0` | no action |  | the roots lie too close to `pi` for float64: f has the same sign at both bounds |  |
| `f1.4.5.6[a=0,b=0.5,c_scale=1]` | `calibration_fails_at_first_probe` | some parameter tuples modified | `f1.99.4.5.6` | interval changed to `[0, 0.495]` |  |
| `f1.4.5.28` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.4.5.28` | f in an equivalent form without cancellation |  |
| `f1.4.6.8` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.6.8` | interval changed to `[0.03, 3.141592653589793]` |  |
| `f1.4.6.10` | `calibration_no_sign_change_within_limit_at_0` | no action |  | f has no real root |  |
| `f1.4.6.11` | `snuffled_f_raises` | all parameter tuples modified | `f1.99.4.6.11` | f returns 0 at the pole |  |
| `f1.4.6.14` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.6.14` | interval changed to `[0.08, 8]` |  |
| `f1.4.6.15[a=-0.2,b=0.2,c_scale=1]` | `calibration_no_sign_change_within_limit_at_0` | some parameter tuples modified | `f1.99.4.6.15` | interval changed to `[0.01, 0.2]` |  |
| `f1.4.6.20` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.6.20` | interval changed to `[1.3, 2]` |  |
| `f1.4.6.21` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.6.21` | interval changed to `[-2, 1]` |  |
| `f1.4.6.22` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.4.6.22` | f in an equivalent form without cancellation | yes |
| `f1.4.6.23` | `bound_to_width_ratio` | all parameter tuples modified | `f1.99.4.6.23` | x shifted so that the interval becomes `[-0.002, 0.002]`; f in an equivalent form without cancellation |  |
| `f1.4.7.4` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.7.4` | interval changed to `[-3, 1]` |  |
| `f1.4.7.6[k=2,a=0.333333333333,b=1,c_scale=1]` | `bisection_count_not_exact` | no action |  | f is exactly 0 at a few floats next to the root |  |
| `f1.4.7.8` | `calibration_no_sign_change_within_limit_at_0` | no action |  | the root has even multiplicity, so f does not change sign |  |
| `f1.4.7.11[a=3.2,b=4,c_scale=1]` | `bisection_count_not_exact` | some parameter tuples modified | `f1.99.4.7.11` | f in an equivalent form without cancellation |  |
| `f1.4.7.19` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.4.7.19` | interval changed to `[4, 4.6]` |  |
| `f1.4.7.41` | `calibration_no_sign_change_within_limit_at_0` | no action |  | the root has even multiplicity, so f does not change sign |  |
| `f1.4.7.42` | `calibration_no_sign_change_within_limit_at_0` | no action |  | the root has even multiplicity, so f does not change sign |  |
| `f1.4.7.43` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.4.7.43` | f in an equivalent form without cancellation |  |
| `f1.4.7.45` | `calibration_no_sign_change_within_limit_at_0` | no action |  | the root has even multiplicity, so f does not change sign |  |
| `f1.4.7.46` | `calibration_no_sign_change_within_limit_at_0` | no action |  | the root has even multiplicity, so f does not change sign |  |
| `f1.4.7.47` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.4.7.47` | f in an equivalent form without cancellation |  |
| `f1.4.7.48` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.4.7.48` | f in an equivalent form without cancellation |  |
| `f1.4.8.1[g=9.81,m=82,v=36,t=4,a=3,b=5,c_scale=1]` | `bisection_count_not_exact` | some parameter tuples modified | `f1.99.4.8.1[g=9.81,m=82,v=36,t=4]` | f in an equivalent form with less cancellation; the modified test problem is rejected by `bisection_count_not_exact` |  |
| `f1.4.8.1[g=9.81,m=68.1,v=40,t=10,a=12,b=16,c_scale=10]` | `bisection_count_not_exact` | no action |  | f is exactly 0 at a few floats next to the root |  |
| `f1.4.8.2[a=3,b=5,c_scale=1]` | `calibration_no_sign_change_within_limit_at_0` | some parameter tuples modified | `f1.99.4.8.2[a=3.3,b=5,c_scale=1]` | interval changed to `[3.3, 5]` |  |
| `f1.4.8.2[a=4.2,b=4.3,c_scale=0.1]` | `calibration_no_sign_change_within_limit_at_0` | some parameter tuples modified | `f1.99.4.8.2[a=4.2,b=4.26,c_scale=0.1]` | interval changed to `[4.2, 4.26]` | yes |
| `f1.4.8.19` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.4.8.19` | f in an equivalent form without cancellation |  |
| `f1.5.2.1[a=-2.5,b=3,c_scale=10]` | `calibration_no_sign_change_within_limit_at_0` | some parameter tuples modified | `f1.99.5.2.1` | interval changed to `[-2.5, 3.06]` |  |
| `f1.5.2.2` | `calibration_no_sign_change_within_limit_at_0` | all parameter tuples modified | `f1.99.5.2.2` | interval changed to `[0.02, 2]` |  |
| `f1.5.2.4` | `bisection_count_not_exact` | all parameter tuples modified | `f1.99.5.2.4` | f in an equivalent form without cancellation |  |
