"""
Model templates for Herbie v2 with NetCDF files.

Support for NetCDF is being developed in the branch ``netcdf-support`` of Herbie, and may
still change. This template therefore is not registered yet; see ``pyproject.toml``.

It is for files in a public Amazon S3 bucket that have one variable each. Herbie lists the
bucket, and the names of the files become the inventory.
"""

from __future__ import annotations

from collections.abc import Mapping

from herbie.v2.templates import BucketSource, NetCDFModel, Source


class PLUGIN_DEMO_V2_NETCDF(NetCDFModel):
    """
    A pretend model with one NetCDF file for each variable.

    There are no files, so asking for data raises ``DataNotFoundError``.

    Examples
    --------
    >>> H = PLUGIN_DEMO_V2_NETCDF("2026-01-01", step=6)
    >>> H.xarray(":temperature:", sel={"level": 500})
    """

    MODEL_NAME = "PLUGIN_DEMO_V2_NETCDF"
    MODEL_DESCRIPTION = "Plugin demo: a pretend model with NetCDF files"
    MODEL_ORIGIN = "Herbie Plugin Tutorial"

    CYCLES = (0, 12)
    STEPS = range(0, 121, 6)

    def _build_sources(self) -> Mapping[str, Source]:
        # The files of this run and step are named like
        # 2026010100/demo_f006_temperature.nc
        return {
            "aws": BucketSource(
                # For a real bucket: aws("name-of-the-bucket"), which is also in
                # herbie.v2.templates.
                bucket="https://example.com/plugin-demo-netcdf",
                prefix=f"{self.date:%Y%m%d%H}/demo_f{self.step:03d}_",
                # The named groups are the columns of the inventory.
                file_pattern=r"demo_f\d{3}_(?P<variable>\w+)\.nc",
            ),
        }
