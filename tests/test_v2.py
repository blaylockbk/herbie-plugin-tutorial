"""The templates for v2 give the right addresses. Nothing is downloaded."""

import pytest

templates = pytest.importorskip(
    "herbie.v2.templates", reason="needs herbie-data[v2]", exc_type=ImportError
)
if not hasattr(templates, "LocalSource"):
    pytest.skip("needs a newer Herbie, with LocalSource", allow_module_level=True)

from herbie.v2 import Herbie

from herbie_plugin_tutorial import v2

RUN = "2026-01-01 06:00"


def test_herbie_knows_the_models():
    for name in ("PLUGIN_DEMO_V2", "PLUGIN_DEMO_V2_LOCAL", "PLUGIN_DEMO_V2_HRRR"):
        assert name in Herbie.available_models()
        assert Herbie[name] is getattr(v2, name)


def test_remote():
    H = Herbie.PLUGIN_DEMO_V2(RUN, step=12, product="pressure", member=3)
    assert list(H.SOURCES) == ["main", "backup"]
    path = "demo.20260101/06/demo.t06z.m03.prs.f012.grib2"
    assert H.SOURCES["main"].url == f"https://example.com/plugin-demo/{path}"
    assert H.SOURCES["main"].index_urls == [f"{H.SOURCES['main'].url}.idx"]


def test_impossible_options():
    with pytest.raises(ValueError, match="members 0 to 5"):
        Herbie.PLUGIN_DEMO_V2(RUN, product="prs", member=9)


def test_local(tmp_path, monkeypatch):
    monkeypatch.setenv("HERBIE_PLUGIN_DEMO", str(tmp_path))
    H = Herbie.PLUGIN_DEMO_V2_LOCAL("2026-01-01", step=6, domain="d02")
    file = tmp_path / "2026010100" / "wrf_d02_f06.grib2"
    assert H.SOURCES["disk"].path == file

    file.parent.mkdir()
    file.write_bytes(b"GRIB")
    assert H
    assert H.grib_source == "disk"
    assert H.download() == file


def test_hrrr_analysis():
    H = Herbie.PLUGIN_DEMO_V2_HRRR("2026-01-01")
    assert list(H.SOURCES) == ["aws"]
    assert H.SOURCES["aws"].url.endswith("conus/hrrr.t00z.wrfsfcf00.grib2")
    with pytest.raises(ValueError, match="analysis"):
        Herbie.PLUGIN_DEMO_V2_HRRR("2026-01-01", step=6)
