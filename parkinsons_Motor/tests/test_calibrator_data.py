"""Tests for loading the Fleming calibration data."""

import pytest

import parkinsons_Motor.brain_calibrator as calibrator

LFS_POINTER = (
    "version https://git-lfs.github.com/spec/v1\n"
    "oid sha256:1ca40573a0aa580c4809000d43417768bf2ab35be35c318b61bf3ff0c94bd2ad\n"
    "size 1742026\n"
)


def test_lfs_pointer_raises_clear_error(tmp_path, monkeypatch):
    (tmp_path / "Force_times.csv").write_text(LFS_POINTER)
    monkeypatch.setattr(calibrator, "_RESULTS", tmp_path)

    with pytest.raises(calibrator.CalibrationDataError, match="git lfs pull"):
        calibrator._csv("Force_times")


def test_real_csv_loads(tmp_path, monkeypatch):
    (tmp_path / "Force_times.csv").write_text("8.0e+03\n8.001e+03\n")
    monkeypatch.setattr(calibrator, "_RESULTS", tmp_path)

    data = calibrator._csv("Force_times")

    assert data is not None
    assert data.tolist() == pytest.approx([8000.0, 8001.0])


def test_shipped_data_is_not_lfs_pointers():
    # Guards against running the test suite on a checkout without LFS data.
    for path in sorted(calibrator._RESULTS.glob("*.csv")):
        calibrator._raise_if_lfs_pointer(path)
