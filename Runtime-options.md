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
sim.set_options(progress=False) # disable progress bar
```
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

## Precedence

The options can be specified by a number of mechanisms, and in decreasing priority order:

* command line options
* code options
* the [`BDSIM` environment variable](Environment-variables), a comma- or semicolon-separated list of `key=value` pairs
* code defaults as per the table above
