import statistics
from datetime import datetime

import pytest

from src.aux_tools.file_utils import DATA, save_result_image, save_result_data

TEST_FILE = "test_vision_solver_static.py"
RUN_ID = datetime.now().strftime("%Y%m%d_%H%M%S")
RUN_FOLDER = f"solve_static/{RUN_ID}"


@pytest.fixture(scope="session")
def run_folder():
    """Folder (inside RESULT) shared by all tests of this run."""
    return RUN_FOLDER


def _photo(report):
    return report.nodeid.split("[")[-1].rstrip("]")


def _reason(report):
    if hasattr(report, "wasxfail"):
        return report.wasxfail
    crash = getattr(report.longrepr, "reprcrash", None)
    return crash.message if crash else str(report.longrepr)


def pytest_terminal_summary(terminalreporter):
    stats = terminalreporter.stats
    keys = ("passed", "failed", "xfailed", "xpassed", "skipped")
    groups = {
        k: [r for r in stats.get(k, [])
            if TEST_FILE in r.nodeid and r.when in ("call", "setup")]
        for k in keys
    }

    total = sum(len(g) for g in groups.values())
    if total == 0:
        return
    pct = {k: round(100 * len(g) / total, 1) for k, g in groups.items()}

    # Total time per photo, saved by the test with record_property
    photo_times = {}
    for g in groups.values():
        for r in g:
            t = dict(r.user_properties).get("time_total")
            if t is not None:
                photo_times[_photo(r)] = t

    if photo_times:
        slowest = max(photo_times, key=photo_times.get)
        time_stats = {
            "mean_s": round(statistics.mean(photo_times.values()), 3),
            "max_s": round(photo_times[slowest], 3),
            "max_photo": slowest,
        }
    else:
        time_stats = None

    summary = {
        "run": RUN_ID,
        "total": total,
        "counts": {k: len(g) for k, g in groups.items()},
        "percent": pct,
        "time_total": time_stats,
        "failed": {_photo(r): _reason(r) for r in groups["failed"]},
        "xfailed": {_photo(r): _reason(r) for r in groups["xfailed"]},
        "xpassed": [_photo(r) for r in groups["xpassed"]],
        "times_per_photo": photo_times,
    }

    tr = terminalreporter
    tr.section(f"Resumen solve_static ({RUN_ID})")
    tr.write_line(f"Total: {total}")
    for k in ("passed", "failed", "xfailed", "xpassed"):
        tr.write_line(f"  {k:<8} {len(groups[k]):>3}  ({pct[k]}%)")
    if time_stats:
        tr.write_line(f"  Tiempo medio: {time_stats['mean_s']} s")
        tr.write_line(f"  Tiempo máx:   {time_stats['max_s']} s ({time_stats['max_photo']})")
    for photo, reason in summary["failed"].items():
        tr.write_line(f"  FAILED  {photo}: {reason}")

    out = save_result_data(RUN_FOLDER, "summary", summary)
    tr.write_line(f"Guardado en {out}")