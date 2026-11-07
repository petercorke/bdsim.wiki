# Running a block diagram

There is a distinction between the block diagram model, and the execution environment for the model.  A simulation
environment object is created by
```
#!/usr/bin/env python3

import bdsim

sim = bdsim.BDSim()
```
which parses all command line options, searches for and dynamically loads block definitions, and manages UI windows for
all graphical sink blocks.
A block diagram instance is created by a factory method
```
bd = sim.blockdiagram()
```
and is itself a factory object with upper-case-named methods which are constructors for each block class, for example
```
gain = bd.GAIN(10)
```
invokes the constructor for the class `Gain` which was found in the block path, by default `bdsim/blocks/*.py`.

A block diagram object is executed by the `BDSim` object
```
out = sim.run(bd, 10)
```
See [Simulation results](Simulation-results) for what's in `out` — state trajectories, watched
signals, and run statistics.

The `run` method has lots of options (see the online documentation).  Any signal in the model can be added to the simulation results object by [[Watching-a-simulation-variable]].

The separation is designed to make it possible to execute a block diagram on a low-end platform, with no graphics, or perhaps even no operating system (eg. MicroPython).

# Ways to invoke a bdsim script

A script that builds and runs its own diagram (like the snippet above) is executed just like any other Python
script/executable — `python myscript.py` or, with a `#!/usr/bin/env python3` hash-bang line and the execute bit
set, `./myscript.py`.  Command line options below are consumed by `BDSim()` when it's constructed.

Two console scripts are also installed with the package:

* `bdsim` (equivalently `python -m bdsim`) builds no diagram — it exists for introspection flags handled during
  `BDSim` construction, eg. `bdsim --blocks` to list all discovered block classes and exit.
* `bdrun model.bd` loads and runs a previously saved `.bd` file (see [.bd files](.bd-files)), eg.
  `bdrun model.bd --no-graphics --simtime 5`.  Run `bdrun --help` for its own options plus everything below,
  which it passes through to `BDSim`.

## From a Jupyter notebook

See [Notebook animation](Notebook-animation) for how graphics backend selection and animated blocks behave
inside a notebook.

# Options
There are a number of run-time options which can be set from the code or the command line — see
[Runtime options](Runtime-options) for the full table of every option, its command-line switch(es),
and default value, plus how to set options in code vs. CLI vs. the `BDSIM` environment variable.

## Where to set an option

An option can be given in three places, and which one you choose says how long it lasts:

| where | lasts for | example |
| ----- | --------- | ------- |
| the `BDSim` constructor | every run | `sim = bdsim.BDSim(progress=False)` |
| the `run` method | that run only | `out = sim.run(bd, 10, animation=True)` |
| the command line | every run, and overrides the other two | `% ./eg1.py --no-progress` |

For example, a script that normally runs without graphics, but animates the final run:

``` python
sim = bdsim.BDSim(progress=False)         # applies to every run
bd = sim.blockdiagram()
...
bd.compile()

for K in (1, 2, 4):                       # sweep, quietly
    out = sim.run(bd, 10, setparam={"gain:K": K})

out = sim.run(bd, 10, animation=True)     # animate this one, with K=4 as the sweep left it
sim.done(bd, block=True)
```

Every option applies to its run only, except `setparam`, which changes the blocks, see
[Block parameters](Block-parameters#from-run).

Running `./eg1.py --no-graphics` (or setting `BDSIM_NO_GRAPHICS=1`) stops the animated run from showing anything
without any change to the script.  The options that `run` accepts, what happens when you give it one that it cannot
take, and the full order of precedence, are on the [Runtime options](Runtime-options#options-for-one-run) page.

## Graphics and animation options

By default, with no animation, the graphics windows do not appear until `run` returns.

If animation is enabled the windows will appear at the start of the run and the graphics will be updated (animated) at a steady rate in simulated time, `animation_rate` frames per simulated second (20 by default), but never more than `max_frames` in total (1000 by default), so a long simulation is animated more sparsely.  See [Animation and movies](Animation-and-movies#long-simulations).

At the end of simulation, if the program exits immediately the windows will all close.
This may happen so fast you don't see them at all.
You could add a delay or some blocking input call, but the interactive features of the graphics windows will not work because the window event loop is not active. To activate this event loop use
```
sim.done(bd, block=True)
```
after `run` has completed.  This call blocks until all the windows are closed, or a SIGINT is received.  Without this  and the graphics are not seen.  Type "q" in a graphics window to close it.

## Debug options

The debug option is a string comprising single letter flags that enable additional run-time information to stdout.

|flag | meaning |
|-----|---------|
|s | display the complete state vector|
|p | display the signals propagating through the data flow graph (extensive)|
|d | display the complete state derivative vector|
|i | enter the interactive debugger |
|g | print graphics-diagnostics information|

# Debugging strategies

Debugging a model is non trivial.  There are three common types of error, and each has a 
different approach to resolution.

## Compile-time errors

These errors occur during the execution of the `compile` method and are typically:

* block connectivity errors, a block input driven by more than one output blocks, block inputs not connected, algebraic loops, or bad parameters passed to the block
* block inputs having the wrong type or, if a NumPy array, the wrong shape

Check the parameters of the block and the blocks that drive it.  Use the Wire table displayed by the `report` method
to ensure the signals on the wires are of the type and shape you expect.

A `report()` is displayed if a compile error occurs.
 
## Execution errors

At run-time one of the blocks in the model generates an exception, which is caught and the error traceback is displayed in red.
This includes the input values to the block.

In practice these errors are related to unexpected input values, perhaps the type of an input has changed (a `None` value), 
its shape has changed, or it contains an inf or nan value.

## Incorrect results

This error occurs when the block diagram model executes successfully, but does not generate the expected response.  The best way
to debug this situation is to inspect the values of the signals that contribute to the incorrect one.  In a complex model, 
if this is not obvious, you can create the data flow graph as a GraphViz dot file
```
bd.schedule_dotfile('dataflow.dot')
```
and then convert that to a PDF (or whatever) file and display it, eg.
```
% dot -Tpdf dataflow.dot > dataflow.pdf
```

There are many ways to do inspect additional signals:

* "watch" additional block outputs using the `watch` option to `run`.  The time-history of these signals will be
included in the object returned by `run` — see [Simulation results](Simulation-results) for the `out.y`/`out.ynames` layout.
* add additional `SCOPE` blocks to the model
* add `PRINT` blocks to the model which will "print" the values of the signals to stdout.
* use the interactive debugger
* a `FUNCTION` block executes user code, so instrument the function with additional `print` functions.

Generally models start to diverge early in the simulation, so to reduce waiting time and reduce the amount of time history to
look at, set the maximum simulation time to a small value.

## Interactive debugger
This is invoked by the "i" debug flag, either from the command line or set programmatically.  This is a keyboard
interactive tool that displays a prompt including the current simulation time
```
(t=  1.200000) bsdsim> 
```
Commands are very simple

| Command | Purpose |
|---------|---------|
| h or ?  | display a list of commands |
|p        | print the output of all blocks |
|pID      | print the output of block with specified ID |
|i        | display SciPy integrator status |
|s        | single step, move to next time step |
|c        | continue execution |
|tTIME    | continue execution until simulation time >= TIME |
|r        | print the block and wire report (same as `bd.report()`) |
|w ID ID ...| set a watch list of block IDs, printed at every step (no IDs clears it) |
|pdb      | drop into the Python debugger |
|q        | quit |