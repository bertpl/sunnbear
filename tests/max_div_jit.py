"""`import_max_div_with_jit` keeps max-div compiled in a test run without numba's JIT.

Without JIT, max-div takes far longer, and several tests run it, such as those that let it pick the subset of a recipe's
combinations that the recipe uses. The functions of sunnbear stay plain Python in such a run, so coverage.py sees their
lines.

A compiled max-div cannot call a plain Python function. So without JIT, a solve whose distance metric calls a function
of sunnbear (`DistanceMetric.custom`) crashes the process, and a test that runs one needs the mark
`only_with_numba_jit`.
"""

import os

import numba


def import_max_div_with_jit() -> None:
    """Import max-div and compile its functions with JIT on, also in a run that has numba's JIT disabled.

    numba reads its setting where it compiles a function, not where it calls one. So the functions stay compiled after
    the setting is restored, and every module that is imported later follows the setting of the run.

    max-div must not have been imported before: without JIT, its decorators leave its functions plain Python for good.
    """
    if numba.config.DISABLE_JIT:
        is_jit_disabled = numba.config.DISABLE_JIT
        # numba reads its environment variables again when it compiles a function
        environment_value = os.environ.pop("NUMBA_DISABLE_JIT", None)
        numba.config.DISABLE_JIT = 0
        try:
            import max_div

            max_div.numba_precompile(n_processes=1)
        finally:
            numba.config.DISABLE_JIT = is_jit_disabled
            if environment_value is not None:
                os.environ["NUMBA_DISABLE_JIT"] = environment_value
