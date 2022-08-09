# Runtime options

The runtime behaviour is controlled by a number of options:

| Option | Default | Switch | Description |
| ------ | ------- |--------| ----------- |
| `backend` | None | `b` | Matplotlib backend to use, default is OS specific |
| `tiles` | '3x4' | `t` | Size of grid to tile plots |
| `graphics` | True | `g` | Plots are enabled |
| `animation` | False | `a` | Animations are enabled, otherwise only final value is displayed |
| `hold` |  True | `H` | Hold all plots at end of run |
| `shape` | None | | Shape of each plot |
| `altscreen` | True | `A` | Place grid of plots on second monitor |
| `progress` | True | `p` | Show progress bar in terminal |
| `verbose` | False |`v` |  Display additional information |
| `debug` | '' | `d` | Specify debug functionality by string of single-letter codes |
| `simtime` | None | `S` | Maximum simulation time |

The options can be specified by a number of mechanisms, and in decreasing priority order:

* command line options
* code options
* environment variable `BDSIM` is a comma or semi-color separated list of `key=value` pairs
* code defaults as per the table above

Command line switches are of the form:
* `+X` or `--option` to set True (enable)
* `-X` or `--no-option` to set False disable

Code options are of the form:
```
bd.options.set(option=value)
bd.options.set(option1=value1, option2=value2, ...)
```



