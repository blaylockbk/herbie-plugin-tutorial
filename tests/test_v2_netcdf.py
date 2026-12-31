"""The template with NetCDF files gives the right addresses. Nothing is downloaded."""

import pytest

templates = pytest.importorskip(
    "herbie.v2.templates", reason="needs herbie-data[v2]", exc_type=ImportError
)
if not hasattr(templates, "NetCDFModel"):
    pytest.skip("needs a Herbie with support for NetCDF", allow_module_level=True)

from herbie.v2 import Herbie

from herbie_plugin_tutorial.v2_netcdf import PLUGIN_DEMO_V2_NETCDF


def test_herbie_knows_the_model():
    assert Herbie.PLUGIN_DEMO_V2_NETCDF is PLUGIN_DEMO_V2_NETCDF


def test_netcdf():
    (source,) = PLUGIN_DEMO_V2_NETCDF("2026-01-01", step=6).SOURCES.values()
    assert source.prefix == "2026010100/demo_f006_"
    assert source.read_name("2026010100/demo_f006_wind_speed.nc") == {
        "variable": "wind_speed"
    }
