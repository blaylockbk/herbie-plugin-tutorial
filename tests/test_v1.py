"""The templates for v1 give the right addresses. Nothing is downloaded."""

import pytest
from herbie import Herbie


@pytest.fixture(autouse=True)
def no_internet(monkeypatch):
    """Do not look for the files; only their addresses are tested."""
    monkeypatch.setattr(Herbie, "find_grib", lambda self, *_, **__: (None, None))
    monkeypatch.setattr(Herbie, "find_idx", lambda self, *_, **__: (None, None))


@pytest.mark.parametrize("model", ["plugin_demo_v1", "PLUGIN_DEMO_V1"])
def test_remote(model):
    H = Herbie("2026-01-01 06:00", model=model, fxx=12, product="prs", member=3)
    assert list(H.SOURCES) == ["main", "backup"]
    path = "demo.20260101/06/demo.t06z.m03.prs.f012.grib2"
    assert H.SOURCES["main"] == f"https://example.com/plugin-demo/{path}"


def test_local():
    H = Herbie("2026-01-01", model="bmw", fxx=6, domain="d02")
    assert H.SOURCES["local_main"].endswith("/2026010100/bmw.t00z.f06_d02.grib2")


def test_hrrr_analysis():
    H = Herbie("2026-01-01", model="hrrr_analysis")
    assert H.SOURCES["aws"].endswith("hrrr.20260101/conus/hrrr.t00z.wrfsfcf00.grib2")
