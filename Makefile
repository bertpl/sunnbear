file_path=
BASE=main
FIDELITY=low
N_WORKERS=

help:
	@echo 'Commands:'
	@echo ''
	@echo '  help		                    Show this help message.'
	@echo ''
	@echo '  build		                    (Re)build package using uv.'
	@echo ''
	@echo '  dev-setup                      One-time: sync dev deps & install pre-commit hooks.'
	@echo '  test		                    Run pytest unit tests, in parallel over all cores.'
	@echo '  coverage                       Run unit tests with coverage; HTML report in htmlcov/.'
	@echo '  lint		                    Run all pre-commit hooks on all files.'
	@echo '  format		                    Format source code using ruff.'
	@echo '  format-single-file             Format single file using ruff. Useful in e.g. PyCharm to automatically trigger formatting on file save.'
	@echo ''
	@echo '  splash       			        Build splash screen using current version of package.'
	@echo '  benchmark-suites-build-details Run the benchmark suite pipeline; save and publish its build details artifact.'
	@echo ''
	@echo '  precomputed-data               Update the precomputed data of the shipped formulas and of their tests.'
	@echo '  pre-check-formulas             Find the formulas that changed since a base version, and run every check on their test problems.'
	@echo ''
	@echo '  release       		            Release a version: make release VERSION=X.Y.Z (validates, stamps, tags, pushes).'
	@echo ''
	@echo 'Options:'
	@echo ''
	@echo '  format-single-file             - accepts `file_path=<path>` to pass the relative path of the file to be formatted.'
	@echo '  benchmark-suites-build-details - accepts `FIDELITY=<fidelity>`, a `PipelineFidelity` member name in lower case (default: low), to set how much work the pipeline does.'
	@echo '                                 - accepts `N_WORKERS=<n>` to set the number of worker processes (default: 1 per logical CPU).'
	@echo '                                 - accepts `DRAFT_SELECTION=1` to cut the fidelity'"'"'s hours of suite selection to a tenth, for a run whose benchmark suites are not used.'
	@echo '  precomputed-data               - accepts `RECOMPUTE_ALL=1` to compute all tuples and mpmath values, also those that are up to date.'
	@echo '  pre-check-formulas             - accepts `BASE=<version>`, a git tag, branch or commit (default: main), to set the version to compare with.'
	@echo '                                 - accepts `FORMULAS="<numbers>"`, such as "2.7.1.4 3.2", to also check all test problems of these formulas or families.'

build:
	uv build;

dev-setup:
	uv sync
	uv run pre-commit install

test:
	# --dist worksteal lets an idle worker take queued tests from a busy one. The default scheduling hands each worker batches of consecutive tests ahead of time, so the slowest tests, which sit close together in file order, would all land on 1 worker.
	uv run pytest ./tests -n auto --dist worksteal

coverage:
	# Run the suite in both modes, as CI does: first with JIT off, so coverage measures the bodies of
	# the numba-compiled functions, then with JIT on, for the tests that skip without JIT; the HTML
	# report and the fail_under check in pyproject.toml apply to the combined data.
	NUMBA_DISABLE_JIT=1 uv run pytest ./tests -n auto --dist worksteal --cov --cov-report= --cov-fail-under=0
	uv run pytest ./tests -n auto --dist worksteal --cov --cov-append --cov-report=html

lint:
	uv run pre-commit run --all-files

format:
	uv run ruff format .;
	uv run ruff check --fix .;

format-single-file:
	uv run ruff format ${file_path};
	uv run ruff check --fix ${file_path};

splash:
	./.github/scripts/create_splash.sh "$$(uv version --short)-dev";

benchmark-suites-build-details:
	uv run python scripts/generate_benchmark_suites_build_details.py --workspace script_outputs/benchmark_suites_build_details --fidelity $(FIDELITY) $(if $(N_WORKERS),--n-workers $(N_WORKERS)) $(if $(filter 1,$(DRAFT_SELECTION)),--draft-selection)

precomputed-data:
	uv run python -m scripts.update_precomputed_data $(if $(filter 1,$(RECOMPUTE_ALL)),--recompute-all)

pre-check-formulas:
	uv run python -m scripts.pre_check_formulas --base $(BASE) $(if $(FORMULAS),--formulas $(FORMULAS))

release:
	@test -n "$(VERSION)" || (echo "Usage: make release VERSION=X.Y.Z" && exit 1)
	# Run release.py's checks first with --dry-run: they take seconds, plus any wait for the CI run
	# on main for HEAD to finish, so a bad changelog or a failed CI run aborts the release before
	# the test suite spends minutes running.
	uv run python scripts/release.py $(VERSION) --dry-run
	$(MAKE) test
	uv run python scripts/release.py $(VERSION)
