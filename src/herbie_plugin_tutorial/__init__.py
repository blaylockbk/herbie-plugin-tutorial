"""
A demonstration of a plugin for Herbie.

The model templates are in these modules:

``v1``
    For ``from herbie import Herbie``.
``v2``
    For ``from herbie.v2 import Herbie``.
``v2_netcdf``
    For ``herbie.v2``, with NetCDF files. This needs a version of Herbie that is not
    released yet.

Herbie finds them through the entry points in ``pyproject.toml``. Nothing is imported
here, so that the templates for v1 also work for people who did not install v2.
"""
