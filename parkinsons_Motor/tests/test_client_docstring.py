"""Every constructor the client's docstring shows must exist (a 'from_url' example once didn't)."""

import re

from parkinsons_Motor import ParkinsonsMotorEnv

DOC = ParkinsonsMotorEnv.__doc__ or ""


def test_docstring_has_examples() -> None:
    assert "Example" in DOC


def test_classmethods_used_in_docstring_exist() -> None:
    used = set(re.findall(r"ParkinsonsMotorEnv\.(\w+)\(", DOC))
    assert used, "expected the docstring to show at least one constructor"
    for name in used:
        assert hasattr(ParkinsonsMotorEnv, name), (
            f"docstring uses missing ParkinsonsMotorEnv.{name}"
        )


def test_instance_methods_used_in_docstring_exist() -> None:
    for name in set(re.findall(r"env\.(\w+)\(", DOC)):
        assert hasattr(ParkinsonsMotorEnv, name), f"docstring uses missing env.{name}"
