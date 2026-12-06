"""The exam year of an academic session, read from its name: the 2025/2026
session sits WAEC / JAMB / BECE in 2026, however the name is written."""
import types

import pytest

from utils.helpers import session_exam_year


@pytest.mark.parametrize('name,year', [
    ('2025/2026', 2026), ('2025-2026', 2026), ('2025 – 2026 Session', 2026),
    ('2025/26', 2026), ('2025-26', 2026), ('25/26', 2026), ('ENR 25/26', 2026),
    ('1999/00', 2000), ('2099/2100', 2100), ('Session 2026', 2026), ('First term', None),
])
def test_session_exam_year_from_name(name, year):
    assert session_exam_year(types.SimpleNamespace(name=name, start_date=None, end_date=None)) == year
