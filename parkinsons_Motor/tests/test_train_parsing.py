"""Extracting the JSON action from LLM output (train._find_balanced_json)."""

import pytest

from parkinsons_Motor.train import _find_balanced_json


@pytest.mark.parametrize(
    "text, expected",
    [
        ('{"dbs_amplitude": 1.2}', '{"dbs_amplitude": 1.2}'),
        ('Thinking... {"a": 1} then {"b": 2}', '{"b": 2}'),  # last complete object wins
        ('prefix {"a": {"b": 1}} suffix', '{"a": {"b": 1}}'),  # nested braces
        ('} stray close {"a": 1}', '{"a": 1}'),  # unmatched close brace is ignored
        ('{"a": 1} {"unterminated": ', '{"a": 1}'),  # trailing incomplete object ignored
        ("no json here", None),
        ("", None),
    ],
)
def test_find_balanced_json(text: str, expected: str | None) -> None:
    assert _find_balanced_json(text) == expected
