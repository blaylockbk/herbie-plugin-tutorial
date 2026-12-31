<div align=center>
<img src="https://raw.githubusercontent.com/blaylockbk/herbie-plugin-tutorial/refs/heads/main/images/herbie-tires.png" width=250>

# Herbie Plugin Tutorial

</div>

This is a complete plugin for [Herbie](https://github.com/blaylockbk/Herbie). It adds custom model templates—like giving Herbie a new set of tires. Install it to see how plugins work, then copy it to make your own.

You might need your own model template when:

- You have local GRIB2 files (e.g., WRF/MPAS output) you'd like to access with Herbie.
- You have access to GRIB2 data on a private network.
- You want to override the behavior of an existing model template.
- You want to iterate on a new model template before contributing upstream.

## The demo models

Herbie has two APIs, and a plugin can have models for one or both of them.

| | Model | Shows how to use | Data |
|---|---|---|---|
| **v1** | [`plugin_demo_v1`](src/herbie_plugin_tutorial/v1.py) | Files on two servers; products and members | pretend |
| `from herbie import Herbie` | [`bmw`](src/herbie_plugin_tutorial/v1.py) | Files on your computer: "Brian's Model of Weather" | pretend |
| | [`hrrr_analysis`](src/herbie_plugin_tutorial/v1.py) | A changed copy of a model that Herbie has | real |
| **v2** | [`PLUGIN_DEMO_V2`](src/herbie_plugin_tutorial/v2.py) | Files on two servers; options with checks and aliases | pretend |
| `from herbie.v2 import Herbie` | [`PLUGIN_DEMO_V2_LOCAL`](src/herbie_plugin_tutorial/v2.py) | Files on your computer, and on a server if they are missing | your own |
| | [`PLUGIN_DEMO_V2_HRRR`](src/herbie_plugin_tutorial/v2.py) | A changed copy of a model that Herbie has | real |
| | [`PLUGIN_DEMO_V2_NETCDF`](src/herbie_plugin_tutorial/v2_netcdf.py) | NetCDF files in a cloud bucket | pretend |

The files of the pretend models do not exist. Herbie knows the models, their options and where their files should be, but tells you that it did not find any.

## Install it

```bash
git clone https://github.com/blaylockbk/herbie-plugin-tutorial
cd herbie-plugin-tutorial
```

For the v1 models:

```bash
pip install -e . "herbie-data[extras]"
```

For the v1 and v2 models:

```bash
pip install -e ".[v2]"
```

> [!NOTE]
> The v2 models need a version of Herbie that is newer than 2026.12.0. Until it is released, install Herbie from GitHub first:
>
> ```bash
> pip install "herbie-data[v2,extras] @ git+https://github.com/blaylockbk/Herbie"
> ```

With `-e`, changes you make to the templates work without installing again. Only a change to `pyproject.toml` needs a new install.

## Try the v1 models

Herbie tells you about the models it gets from plugins:

```python
>>> from herbie import Herbie
Herbie: Added model "bmw" from herbie-plugin-tutorial.
Herbie: Added model "hrrr_analysis" from herbie-plugin-tutorial.
Herbie: Added model "plugin_demo_v1" from herbie-plugin-tutorial.
```

The pretend model finds nothing, but shows where it looked:

```python
>>> H = Herbie("2026-01-01", model="PLUGIN_DEMO_V1", fxx=6, product="prs", member=2)
💔 Did not find ┊ model=plugin_demo_v1 ┊ product=prs ┊ 2026-Jan-01 00:00 UTC F06
>>> H.SOURCES
{'main': 'https://example.com/plugin-demo/demo.20260101/00/demo.t00z.m02.prs.f006.grib2',
 'backup': 'https://example.com/plugin-demo-backup/demo.20260101/00/demo.t00z.m02.prs.f006.grib2'}
```

This one is real:

```python
Herbie("2026-01-01", model="hrrr_analysis").xarray("TMP:2 m")
```

## Try the v2 models

```python
>>> from herbie.v2 import Herbie
>>> H = Herbie.PLUGIN_DEMO_V2("2026-01-01", step=6, product="pressure", member=2)
>>> H.SOURCES["main"].url
'https://example.com/plugin-demo/demo.20260101/00/demo.t00z.m02.prs.f006.grib2'
>>> H.status()  # Shows the options, and looks for the file on every server
>>> H.download()
DataNotFoundError: ...
```

Options are checked. `product="pressure"` is an alias of `prs`, and `member=9` raises an error, because only members 0 to 5 have pressure levels.

This one is real:

```python
Herbie.PLUGIN_DEMO_V2_HRRR("2026-01-01").xarray("TMP:2 m")
```

The `herbie` command knows the models too:

```bash
herbie list PLUGIN_DEMO_V2
herbie status -m plugin_demo_v2 -d 2026-01-01 -f 6 --member 2
```

### Files on your computer

`PLUGIN_DEMO_V2_LOCAL` looks in the folder `~/herbie-plugin-demo`, or the one in the environment variable `HERBIE_PLUGIN_DEMO`. Give it a file, and it works. This one is a piece of the HRRR:

```python
from herbie.v2 import HRRR, Herbie

H = Herbie.PLUGIN_DEMO_V2_LOCAL("2026-01-01", step=6)
file = H.SOURCES["disk"].path  # .../herbie-plugin-demo/2026010100/wrf_d01_f06.grib2

file.parent.mkdir(parents=True, exist_ok=True)
HRRR("2026-01-01", step=6).write_grib(file, "TMP:(2 m|500 mb)")

H = Herbie.PLUGIN_DEMO_V2_LOCAL("2026-01-01", step=6)
H.inventory()
H.xarray("TMP:2 m")
```

Herbie reads the file where it is, and never changes it or writes next to it. It does not need an index file.

### NetCDF files

`PLUGIN_DEMO_V2_NETCDF` is for models with NetCDF files in a public Amazon S3 bucket, with one variable in each file. Herbie lists the bucket, and makes the inventory from the names of the files. There is no such bucket here, so nothing is found:

```python
>>> H = Herbie.PLUGIN_DEMO_V2_NETCDF("2026-01-01", step=6)
>>> H.inventory()
DataNotFoundError: ...
```

With real files, `H.xarray(":temperature:")` opens a variable. Read more about [NetCDF models](https://herbie.readthedocs.io/en/latest/v2/netcdf.html).

## How it works

```
herbie-plugin-tutorial/
├── pyproject.toml          # tells Herbie which models there are
├── src/
│   └── herbie_plugin_tutorial/
│       ├── __init__.py     # empty, except for a description
│       ├── v1.py           # templates for v1
│       ├── v2.py           # templates for v2
│       └── v2_netcdf.py    # a template for v2 with NetCDF files
└── tests/                  # check the addresses without the internet
```

A _model template_ is a Python class that tells Herbie where the files of a model are. Python packages can announce such classes with _entry points_ in `pyproject.toml`, and Herbie loads them when you import it. There is one group for each API:

```toml
# Models for `from herbie import Herbie`
[project.entry-points."herbie.plugins"]
plugin_demo_v1 = "herbie_plugin_tutorial.v1:plugin_demo_v1"

# Models for `from herbie.v2 import Herbie`
[project.entry-points."herbie.v2.models"]
PLUGIN_DEMO_V2 = "herbie_plugin_tutorial.v2:PLUGIN_DEMO_V2"
```

Each line is `name = "module:class"`. The name should be that of the class.

Keep v1 and v2 templates in separate modules, and do not import them in `__init__.py`. The v2 templates need packages that v1 users may not have.

### A template for v1

```python
class my_model:
    def template(self):
        self.DESCRIPTION = "My model"
        self.DETAILS = {"about": "https://..."}
        self.PRODUCTS = {"sfc": "Surface fields"}
        self.SOURCES = {
            "main": f"https://.../{self.date:%Y%m%d}/{self.product}.f{self.fxx:03d}.grib2",
        }
        self.LOCALFILE = f"{self.get_remoteFileName}"
```

> [!TIP]
>
> 1. Class names must be lowercase! Herbie lowercases the `model=` input, so `model="HRRR"` becomes `model="hrrr"`.
>
> 1. `self.PRODUCTS` must have at least one entry. If the user doesn't provide a `product=`, Herbie uses the first one.
>
> 1. Herbie tries each of `self.SOURCES` in order until it finds a file. Begin the name of a source with `local` if the file is on disk instead of on a server.
>
> 1. `self.LOCALFILE` is the name of the file after it is downloaded. `f"{self.get_remoteFileName}"` keeps the original name.

The top of [`v1.py`](src/herbie_plugin_tutorial/v1.py) describes everything a template can use and set. Herbie's own [v1 templates](https://github.com/blaylockbk/Herbie/tree/main/src/herbie/models) are more examples.

### A template for v2

```python
from herbie.v2.templates import GribSource, HerbieModel, LocalSource


class MY_MODEL(HerbieModel):
    MODEL_NAME = "MY_MODEL"
    MODEL_DESCRIPTION = "My model"
    PARAMS = {"product": {"default": "sfc", "valid": ["sfc", "prs"]}}

    def _build_sources(self):
        path = f"{self.date:%Y%m%d}/{self.params['product']}.f{self.step:03d}.grib2"
        return {
            "disk": LocalSource(f"~/my-model/{path}"),
            "main": GribSource(f"https://.../{path}"),
        }
```

> [!TIP]
>
> 1. `MODEL_NAME` must be the name of the class. Pick one that Herbie does not have yet, as a plugin cannot replace a model of Herbie. To change one, make a subclass with a new name, like `PLUGIN_DEMO_V2_HRRR`.
>
> 1. All sources must be copies of the same file. Files with other contents need an option in `PARAMS`.
>
> 1. Import from `herbie.v2.templates` only. These names are stable.

[Add a model](https://herbie.readthedocs.io/en/latest/v2/add-a-model.html) in Herbie's documentation is the full guide.

## Make your own

1. Copy this repository, or start with [uv](https://docs.astral.sh/uv/):

   ```bash
   uv init --lib my-herbie-plugin --python 3.11
   cd my-herbie-plugin
   uv add "herbie-data[v2]"
   ```

2. Change the lines with `EDIT ME` in `pyproject.toml`, and rename the folder in `src/`.
3. Write your templates, and register them in `pyproject.toml`. You only need the group of the API you use.
4. Install your plugin where you use Herbie: `pip install -e .`, or `uv add --editable ../my-herbie-plugin`.
5. Check the addresses with `H.SOURCES`, and test them like in [`tests/`](tests): `uv run pytest`.

## If Herbie does not find your model

- Install the plugin again after each change to `pyproject.toml`.
- Read the warnings when you import Herbie. If a template has an error, Herbie skips it and says why.
- Check the group: v1 only looks in `herbie.plugins`, and v2 only in `herbie.v2.models`.
- See what Python has registered:

  ```bash
  python -c "from importlib.metadata import entry_points as e; print(*e(group='herbie.plugins'), *e(group='herbie.v2.models'), sep='\n')"
  ```

## Fin

Please [tell me](https://github.com/blaylockbk/Herbie/discussions/categories/show-and-tell) if you made a useful plugin. Consider publishing it on GitHub or PyPI if you think others would like it too.
