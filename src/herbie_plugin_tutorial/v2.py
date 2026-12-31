"""
Model templates for Herbie v2.

A template is a subclass of ``HerbieModel``. Its name is the name of the model, for
example ``Herbie.PLUGIN_DEMO_V2``. It needs:

MODEL_NAME, MODEL_DESCRIPTION
    The name of the class, and one line about the model.
PARAMS
    The options of the model, with their defaults and possible values.
_build_sources()
    The places of ONE file, best first. ``self.date``, ``self.step`` and ``self.params``
    are already checked: the date is in UTC, the step is a whole number of hours, and
    aliases are replaced by their values.

Everything else is optional. Import what you need from ``herbie.v2.templates``; its names
are stable. The full guide is at
https://herbie.readthedocs.io/en/latest/v2/add-a-model.html
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import Literal, Unpack

from herbie.v2 import HRRR
from herbie.v2.templates import (
    Common,
    DateLike,
    GribSource,
    HerbieModel,
    LocalSource,
    Source,
    StepLike,
    mirrors,
)


class PLUGIN_DEMO_V2(HerbieModel):
    """
    A pretend ensemble on two servers.

    There are no files, so asking for data raises ``DataNotFoundError``.

    Parameters
    ----------
    date : str or datetime
        Model run (UTC), at 00, 06, 12 or 18.
    step : int, default 0
        Lead time in hours, 0 to 48.
    product : {'sfc', 'prs'}, default 'sfc'
        ``'sfc'`` has surface fields, ``'prs'`` pressure levels.
    member : int, default 0
        0 is the control, 1 to 10 are the perturbed members.

    Examples
    --------
    >>> H = PLUGIN_DEMO_V2("2026-01-01", step=6, product="pressure", member=2)
    >>> H.status()
    """

    MODEL_NAME = "PLUGIN_DEMO_V2"
    MODEL_DESCRIPTION = "Plugin demo: a pretend ensemble on two servers"
    MODEL_ORIGIN = "Herbie Plugin Tutorial"
    MODEL_WEBSITES = {
        "Tutorial": "https://github.com/blaylockbk/herbie-plugin-tutorial",
    }

    # What is known about the schedule. It explains why a file is missing, and makes
    # latest() faster, but never stops anyone from trying.
    CYCLES = (0, 6, 12, 18)
    STEPS = range(49)
    FIRST_RUN = datetime(2025, 1, 1)

    PARAMS = {
        "product": {
            "default": "sfc",
            "valid": ["sfc", "prs"],
            "aliases": {"surface": "sfc", "pressure": "prs"},
            "descriptions": {"sfc": "Surface fields", "prs": "Pressure levels"},
        },
        "member": {
            "default": 0,
            "valid": list(range(11)),
            "help": "Member of the ensemble; 0 is the control",
        },
    }

    # This method is optional. It lets editors suggest the options and their values.
    def __init__(
        self,
        date: DateLike,
        step: StepLike = None,
        *,
        product: Literal["sfc", "prs", "surface", "pressure"] | None = None,
        member: int | None = None,
        **common: Unpack[Common],
    ) -> None:
        super().__init__(date, step, product=product, member=member, **common)

    def _validate_params(self) -> None:
        """Refuse combinations that never exist. This method is optional too."""
        if self.params["product"] == "prs" and self.params["member"] > 5:
            raise ValueError("Only members 0 to 5 have pressure levels.")

    def _build_sources(self) -> Mapping[str, Source]:
        date, product, member = self.date, self.params["product"], self.params["member"]
        # mirrors() makes a GribSource for each server that has the same path. Herbie
        # expects an index at the address + ".idx". Use index=[] if there is none.
        return mirrors(
            f"demo.{date:%Y%m%d}/{date:%H}/"
            f"demo.t{date:%H}z.m{member:02d}.{product}.f{self.step:03d}.grib2",
            {
                "main": "https://example.com/plugin-demo",
                "backup": "https://example.com/plugin-demo-backup",
            },
        )


class PLUGIN_DEMO_V2_LOCAL(HerbieModel):
    """
    Files on this computer, and on a pretend server for those that are missing.

    The files are looked up in the folder of the environment variable
    ``HERBIE_PLUGIN_DEMO``, or in ``~/herbie-plugin-demo``.

    ``LocalSource`` uses a file where it is. Herbie never changes it or writes next to
    it. An index (``.idx`` or ``.index``) is used if there is one; if not, Herbie reads the
    file itself.

    Parameters
    ----------
    date : str or datetime
        Model run (UTC), at 00 or 12.
    step : int, default 0
        Lead time in hours.
    domain : {'d01', 'd02'}, default 'd01'
        ``'d01'`` is the large area, ``'d02'`` the small one.

    Examples
    --------
    >>> H = PLUGIN_DEMO_V2_LOCAL("2026-01-01", step=6, domain="d02")
    >>> H.SOURCES["disk"].path
    """

    MODEL_NAME = "PLUGIN_DEMO_V2_LOCAL"
    MODEL_DESCRIPTION = "Plugin demo: files on this computer"
    MODEL_ORIGIN = "Herbie Plugin Tutorial"

    CYCLES = (0, 12)

    PARAMS = {
        "domain": {
            "default": "d01",
            "valid": ["d01", "d02"],
            "descriptions": {"d01": "The large area", "d02": "The small area"},
        },
    }

    def _build_sources(self) -> Mapping[str, Source]:
        folder = Path(os.getenv("HERBIE_PLUGIN_DEMO", "~/herbie-plugin-demo"))
        path = (
            f"{self.date:%Y%m%d%H}/wrf_{self.params['domain']}_f{self.step:02d}.grib2"
        )
        return {
            "disk": LocalSource(folder / path),
            # Leave this out if the files are only on this computer.
            "server": GribSource(f"https://example.com/plugin-demo/wrf/{path}"),
        }


class PLUGIN_DEMO_V2_HRRR(HRRR):
    """
    Analyses of the HRRR on AWS. These files are real.

    A plugin cannot replace a model of Herbie, but it can change a copy with another
    name. This one has all products and options of ``HRRR``, only the analysis, and only
    one source.

    Examples
    --------
    >>> PLUGIN_DEMO_V2_HRRR("2026-01-01").xarray("TMP:2 m above ground")
    """

    MODEL_NAME = "PLUGIN_DEMO_V2_HRRR"
    MODEL_DESCRIPTION = "Plugin demo: analyses of the HRRR on AWS"

    def _steps(self) -> list[int]:
        """Return the lead times. With only 0, Herbie knows that it is an analysis."""
        return [0]

    def _build_sources(self) -> Mapping[str, Source]:
        return {"aws": super()._build_sources()["aws"]}
