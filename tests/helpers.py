import os

import pytest

DEFECTS_ON = os.environ.get("SHOPLITE_DEFECTS", "1") == "1"


def known_bug(bug_id):
    """Mark a test that asserts the CORRECT behaviour while a documented defect is still open.

    strict=True: if the defect gets fixed the test XPASSes and fails the run, which forces us to remove the marker.
    """
    return pytest.mark.xfail(DEFECTS_ON, reason=f"{bug_id} (see docs/BUG_REPORTS.md)", strict=True)
