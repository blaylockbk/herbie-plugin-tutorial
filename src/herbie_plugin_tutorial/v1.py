"""
Model templates for Herbie v1.

A template is a class with a method ``template()``. Its name is the name of the model,
and must be in lower case; users can write ``model="PLUGIN_DEMO_V1"`` in any letter case.

``template()`` can use everything that was given to ``Herbie(...)``:

self.date : datetime
    The model run.
self.fxx : int
    The lead time in hours.
self.product : str
    The product. It is the first of ``PRODUCTS`` if the user gave none.
self.model : str
    The name of the model.
self.member, self.domain, self.anything
    Any other argument, such as ``Herbie(..., domain="d02")``. It does not exist if the
    user did not give it, so use ``getattr(self, "domain", "d01")`` for a default.

It must set these:

self.DESCRIPTION : str
    The full name of the model.
self.DETAILS : dict
    Links to pages about the model.
self.PRODUCTS : dict
    ``{product: description}``. The first one is the default.
self.SOURCES : dict
    ``{source: address}`` of ONE file. They are copies of the same file, and Herbie uses
    the first that exists. If the name of a source begins with ``local``, its address is
    a path on this computer.
self.LOCALFILE : str
    The name of the file after a download. ``self.get_remoteFileName`` keeps the name.
    Add what is missing in that name, such as the member, if files would replace each
    other.

These are optional:

self.IDX_SUFFIX : list
    Endings of the index files, such as ``[".grb2.inv", ".inv"]``. Default:
    ``[".grib2.idx"]``.
self.IDX_STYLE : {"wgrib2", "eccodes"}
    Who made the index files: ``"wgrib2"`` for NOAA (the default), ``"eccodes"`` for
    ECMWF.
"""


class plugin_demo_v1:
    """
    A pretend model on two servers.

    There are no files, so Herbie says that it did not find any::

        Herbie("2026-01-01", model="PLUGIN_DEMO_V1", fxx=6, product="prs", member=2)
    """

    def template(self):
        self.DESCRIPTION = "Plugin demo: a pretend ensemble on two servers"
        self.DETAILS = {
            "tutorial": "https://github.com/blaylockbk/herbie-plugin-tutorial",
        }
        self.PRODUCTS = {
            "sfc": "Surface fields",
            "prs": "Pressure levels",
        }

        member = getattr(self, "member", 0)
        path = (
            f"demo.{self.date:%Y%m%d}/{self.date:%H}/"
            f"demo.t{self.date:%H}z.m{member:02d}.{self.product}.f{self.fxx:03d}.grib2"
        )
        self.SOURCES = {
            "main": f"https://example.com/plugin-demo/{path}",
            "backup": f"https://example.com/plugin-demo-backup/{path}",
        }
        self.LOCALFILE = f"{self.get_remoteFileName}"


class bmw:
    """
    Pretend files on this computer, of "Brian's Model of Weather".

    Edit the paths to use your own files::

        Herbie("2026-01-01", model="bmw", fxx=6, domain="d02")
    """

    def template(self):
        self.DESCRIPTION = "Plugin demo: Brian's Model of Weather, on this computer"
        self.DETAILS = {
            "local": "These GRIB2 files are the output of a local run of the BMW model.",
        }
        self.PRODUCTS = {
            "default": "The only product",
        }

        domain = getattr(self, "domain", "d01")
        path = (
            f"{self.date:%Y%m%d%H}/bmw.t{self.date:%H}z.f{self.fxx:02d}_{domain}.grib2"
        )
        # The names must begin with "local".
        self.SOURCES = {
            "local_main": f"/path/to/bmw/model/output/{path}",
            "local_archive": f"/path/to/bmw/archive/{path}",
        }
        self.LOCALFILE = f"{self.get_remoteFileName}"


class hrrr_analysis:
    """
    Analyses of the HRRR on AWS.

    These files are real::

        Herbie("2026-01-01", model="hrrr_analysis").xarray("TMP:2 m")
    """

    def template(self):
        self.DESCRIPTION = "High-Resolution Rapid Refresh - CONUS: ANALYSIS ONLY"
        self.DETAILS = {
            "tutorial": "https://github.com/blaylockbk/herbie-plugin-tutorial",
        }
        self.PRODUCTS = {
            "sfc": "2D surface level fields; 3-km resolution",
            "prs": "3D pressure level fields; 3-km resolution",
            "nat": "Native level fields; 3-km resolution",
            "subh": "Subhourly grids; 3-km resolution",
        }
        self.SOURCES = {
            "aws": (
                "https://noaa-hrrr-bdp-pds.s3.amazonaws.com/"
                f"hrrr.{self.date:%Y%m%d}/conus/"
                f"hrrr.t{self.date:%H}z.wrf{self.product}f00.grib2"
            ),
        }
        self.LOCALFILE = f"{self.get_remoteFileName}"
