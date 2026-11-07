# Runtime options

There are a number of run-time options which can be set from the code or the command line.

| Command line switch | Argument to `BDSim` |  Default |  Behaviour |
|---------------------|---------------------|----------|-------------------------------------|
| `--graphics`, `+g`|     `graphics` |  True    |  enable graphical display|
| `--no-graphics`, `-g`|     `graphics` | True    |  disable graphical display|
| `--animation`, `+a` |     `animation` | False   |   update graphics at each time step (implies `--graphics`)|
| `--no-animation`, `-a` |     `animation` | False   |   don't update graphics at each time step|
| `--no-progress` |    `progress`  | True    |  do not display simulation progress bar|
| `--no-check` |    `check`  | True    |  do not check block outputs and derivatives during the run (faster), see [Type inference](Type-inference#run-time-checks)|
| `--quiet`, `-q` |    `quiet`  | False    |  suppress reports and the progress bar|
| `--backend BE`, `-b BE`      |   `backend`   | `None` (OS-specific) | Matplotlib backend; give no argument or `list`/`help` to print available backends|
| `--hold`, `+H` / `--no-hold`, `-H` | `hold` | True | hold graphics windows open in `done()` |
| `--altscreen`, `+A` | `altscreen` | True | put scope windows on second screen |
| `--no-altscreen`, `-A` | `altscreen` | True | put scopes on main screen |
| `--tiles RxC`, `-t RxC` | `tiles`   |  `None`  |   window tiling as `RxC` or one of `square`/`wide`/`tall`|
| `--shape WxH` | `shape`   |  `None`  |   window size as `WxH`, defaults to the matplotlib default|
| `--movies DIR`, `-m DIR` / `--no-movies` | `movies` | `None` | record all graphics blocks to MP4 files in `DIR` (default `.` if given with no argument) — see [Animation and movies](Animation-and-movies) |
| `--animation-rate HZ` | `animation_rate` | 20.0 | target animation/debugger update rate, in frames per second of *simulated* time — see [Time stepping](Time-stepping) |
| `--max-frames N` | `max_frames` | 1000 | most frames a live animation shows in one run, `0` for no limit. A longer run is animated more sparsely, one frame every `T/N` of simulated time. Movies, the debugger and stateless diagrams are not limited — see [Animation and movies](Animation-and-movies#long-simulations) |
| `--simtime T`, `-S T` | `simtime` | `None` | simulation time, as `T` or `T,dt` |
| `--set block:param=value`, `-s ...` | `setparam` | `[]` | override a block parameter before the run starts (repeatable). The value is read according to the type of the current value: a number, `true`/`false`, text, a vector `1 2 3` or a matrix `1 2; 3 4`. A block inside a subsystem is `sub/gain.0:K`. `--param` lists what can be set; see [Block parameters](Block-parameters) |
| `--param` | `param` | False | print a table of every block's parameters, as named for `--set`, and their current values, when the diagram has been compiled (also with `-q`); `bd.report_params()` does the same from code |
| `--global var=value` | `setglob` | `[]` | override a global variable used by `.bd`-file parameter expressions (repeatable) |
| `--blocks` | `blocks` | False | display all discovered blocks at startup, then continue |
| `--verbose`, `-v`  |      `verbose` |  False   |  be verbose|
| `--debug F`, `-d F` |     `debug`   |  `""`    |    debug flag string, see [Running](Running#debug-options)|
| `--pickle FILE`, `-p FILE` | `outfile` | `None` | write results as a pickle file (default filename `bd.out` if given with no argument) |
| `--out FILE`, `-o FILE` | `outfile` | `None` | **deprecated**, use `--pickle`/`-p` |
| `--json FILE`, `-j FILE` | `jsonfile` | `None` | write results as JSON (default filename `bd.json` if given with no argument) |
| `--npz FILE` | `npzfile` | `None` | write results as a NumPy `.npz` archive (default filename `bd.npz` if given with no argument), see [Simulation results](Simulation-results#saving-results-to-a-file) |
| `--dt DT` | `dt` | `None` | output sample interval used to build the `solve_ivp` `t_eval` grid |
| `--atol`, `--rtol`, `--max-step DT`, `--method NAME` | `atol`, `rtol`, `max_step`, `method` | solver defaults | passed through to `scipy.integrate.solve_ivp` (method defaults to `RK45`) |

**Note:** `-p` is `--pickle` (write results to a file), *not* a progress-bar toggle — the no-progress
switch has no short form. This is a common trip-up since older versions used `-p` for progress.

## Setting options

Options can be set in the code at constructor time
```
sim = bdsim.BDSim(progress=False) # disable progress bar
```
or later by
```
sim.options.progress = False # disable progress bar
```
(`sim.set_options(...)` still works but is deprecated.)  Either way the setting stays in force for every run that follows.
To change an option for **one run only**, pass it to `run`, see [Options for one run](#options-for-one-run) below.

Options can be set from the command line, and they override any code options
```
% ./eg1.py --no-progress
```

Command line switches are of the form:
* `+X` or `--option` to set True (enable)
* `-X` or `--no-option` to set False disable

To prevent `BDSim` "taking" the command line options pass the option
```
sim = BDSim(sysargs=False, ...)
```
and explicitly set the other options in code instead.

## Options for one run

`run` takes the options that make sense to change from one run to the next as keyword arguments.  Each one
overrides the value given to `BDSim` (or its default) for that run only, and the next `run` starts from the
`BDSim` options again.

``` python
sim = bdsim.BDSim(progress=False)           # every run: no progress bar
bd = sim.blockdiagram()
...
out = sim.run(bd, 10)                       # as constructed: no animation, no progress bar
out = sim.run(bd, 10, animation=True)       # animate this run
out = sim.run(bd, 10, progress=True, quiet=False)
out = sim.run(bd, 10, dt=0.01, atol=1e-9)   # a sample interval and solver tolerance
out = sim.run(bd, 10)                       # back to the constructor's options
```

The options that `run` accepts are these, the same names as in the table above:

| kind | options |
| ---- | ------- |
| graphics | `graphics`, `animation`, `animation_rate`, `max_frames`, `movies`, `hold`, `backend`, `tiles`, `shape`, `altscreen` |
| running | `progress`, `quiet`, `check`, `debug`, `dt`, `max_step`, `atol`, `rtol` |
| results | `outfile`, `jsonfile`, `npzfile` |
| parameters | `setparam`, a dict, see [Block parameters](Block-parameters#from-run) |

`dt`, `max_step`, `check` and `debug` are also named parameters of `run`, and `block` is the same setting as `hold`.
`run(bd, 10, animation=True)` is checked by an IDE and a type checker, which know the names and types of these options.

The options that are fixed when `BDSim` is constructed cannot be given to `run`, which raises `TypeError` rather than
ignoring them:

``` python
sim.run(bd, 10, blocks=True)
# TypeError: run() cannot take the option 'blocks': the block library is loaded when BDSim is constructed
sim.run(bd, 10, animaton=True)
# TypeError: run() got an unexpected keyword argument 'animaton', did you mean 'animation'?
```

These are `blocks`, `verbose`, `param`, `setglob` and `banner`, because the block library, the banner and the
command line are handled when `BDSim` is constructed.  `simtime` and `method` are not accepted either: give the
time as `T` (and `dt`), and the integration method as `solver`, to `run`.

A `backend` that matplotlib cannot switch to raises `RuntimeError` at the start of the run, with the reason.

### The command line still wins

An option given on the command line has the last word, including over the arguments to `run`, so a script can be
steered without editing it:

``` shell
% ./eg1.py --dt 0.5          # eg1.py calls sim.run(bd, 10, dt=0.1)
attempt to programmatically set option dt=0.1 is overriden by command line option dt=0.5, ignored
```

The message is printed for each option that was ignored.  This now includes `dt`, `max_step`, `check` and `block`
(that is `hold`) which, as arguments to `run`, used to override the command line.  `--simtime` has always been
the same, and overrides `T`.

### Threaded runs

`sim.submit(bd, ...)` passes its keyword arguments on to `run`, so the options work there too.  A threaded run has
graphics, animation and hold turned off whatever it is given.

## Precedence

The options can be specified by a number of mechanisms, and in decreasing priority order:

* the [`BDSIM_NO_GRAPHICS` environment variable](Environment-variables#bdsim_no_graphics), which forces graphics off (and so animation and movies) and is intended for tests and CI
* command line options
* options passed to `run`, for that run
* options passed to `BDSim`
* the [`BDSIM` environment variable](Environment-variables), a comma- or semicolon-separated list of `key=value` pairs
* code defaults as per the table above
