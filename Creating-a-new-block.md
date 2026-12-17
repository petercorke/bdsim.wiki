WORK IN PROGRESS

# Basics of blocks

## What is a block

Blocks are defined by class definitions in modules in the `bdsim/blocks` folder or the `blocks` folder of a compatible toolbox.

The class defining the block must subclass one of:

- `SourceBlock`, output is a constant or function of time. For example, `CONSTANT` blocks and `WAVEFORM` generator blocks
- `SinkBlock`, input only. For example, `PRINT` blocks or `NULL` blocks.
- `GraphicsBlock`, a subclass of `SinkBlock` for blocks that produce graphical output.  For example `SCOPE` blocks.
- `FunctionBlock`, output is a direct function of input. For example `GAIN` blocks or `FUNCTION` blocks.
- `ContinuousBlock`, output is a function of state (no direct pass through).  For example `LTI_SISO` blocks.
- `SampledBlock`, output is a function of state (no direct pass through).  For example `LTI_SISO_S` blocks.

`SourceBlock`, `SinkBlock`, `FunctionBlock`, `ContinuousBlock` and `SampledBlock` are all importable
from `bdsim.components`. `GraphicsBlock` is the odd one out — it lives in `bdsim.graphics_block` (and
is re-exported from `bdsim.block_types`), kept separate deliberately so the core block hierarchy
doesn't carry a hard `matplotlib` dependency. These classes all subclass `Block`.

All block classes have names starting with a capital letter, and if long can use camel case, eg. the `GAIN` block is a defined by a class
called `Gain`.  Upper case acronyms are retained, eg. `LTI_SISO`.

## Dynamic block loading

When the `BDSim` instance is constructed


```
import bdsim

sim = bdsim.BDSim()  # create simulator
```

it searches all modules on the block search path. Any class found which is a subclass of `Block` is added to a list which can be displayed
by

``` python
sim.blocks()
```

``` text
90  blocks loaded
bdsim.blocks.connections................: ITEM DICT MUX DEMUX INDEX SUBSYSTEM INPORT OUTPORT 
bdsim.blocks.continuous.................: INTEGRATOR POSEINTEGRATOR LTI_SS LTI_SISO DERIV2 DERIV PID 
bdsim.blocks.displays...................: SCOPE SCOPEXY SCOPEXY1 
bdsim.blocks.functions..................: SUM PROD GAIN POW CLIP FUNCTION INTERPOLATE 
bdsim.blocks.io.........................: ANALOGIN ANALOGOUT DIGITALIN DIGITALOUT PWMOUT TELEMETRY 
bdsim.blocks.linalg.....................: INVERSE TRANSPOSE NORM FLATTEN SLICE2 SLICE1 DET COND 
bdsim.blocks.sampled....................: ZOH INTEGRATOR_S POSEINTEGRATOR_S DERIV_S LTI_SS_S LTI_SISO_S PID_S 
........................................: DPOSEINTEGRATOR 
bdsim.blocks.sinks......................: PRINT STOP EVENT NULL WATCH 
bdsim.blocks.sources....................: CONSTANT TIME WAVEFORM PIECEWISE STEP RAMP 
roboticstoolbox.blocks.arm..............: FKINE IKINE JACOBIAN ARMPLOT JTRAJ CTRAJ CIRCLEPATH TRAPEZOIDAL TRAJ IDYN 
........................................: GRAVLOAD_X INERTIA INERTIA_X FDYN FDYN_X 
roboticstoolbox.blocks.mobile...........: BICYCLE UNICYCLE DIFFSTEER VEHICLEPLOT 
roboticstoolbox.blocks.spatial..........: TR2DELTA DELTA2TR POINT2TR TR2T 
roboticstoolbox.blocks.uav..............: MULTIROTOR MULTIROTORMIXER MULTIROTORPLOT 
machinevisiontoolbox.blocks.camera......: CAMERA VISJAC_P ESTPOSE_P IMAGEPLANE 
```

When the `BlockDiagram` object is constructed

```
bd = sim.blockdiagram()  # create an empty block diagram
```

the `__init__` method of every block class becomes a factory method of the `BlockDiagram` instance.  
The factory method name is derived from the class name: leading underscores are stripped and the name is capitalized, eg. the class `Gain` becomes the factory method `GAIN`.

Any docstring for the original block class (class or `__init__`) becomes a 
docstring (`__doc__` attribute) of the factory method.

Note: to reduce startup time the block definition modules are not completely processed.  Default factory methods are created which
act as lazy loaders for the full class defintion.


# Writing your own block

The first important decision is to decide what type of block you are creating, as per the list above.

A good way to create a new block is to start with an existing block that is somewhat close to the new block you want to create.
You can find examples of many blocks, organised by their type in the files in the `bdsim/blocks` folder, for example `bdsim/blocks/functions.py` contains all the `FunctionBlock` subclasses like `GAIN`, `SUM` etc.

You must decide on:

* the class name. Block classes have camel-case names and start with a capital letter, eg. `Waveform`.  Exceptions are acronyms which are all capital letters, eg. `LTI_SISO`.
* the block type, or the class it will inherit from:

  - `SourceBlock` a block that outputs a function of time, but has no input ports
  - `SinkBlock` a block that does something with the input signals, but has no output ports
  - `FunctionBlock` a block whose output ports reflect some arithmetic/logical operation on the input port values
  - `ContinuousBlock` a block that describes the dynamics of a continuous-time dynamic system, and has state variables
  - `SampledBlock` a block that describes the dynamics of a sampled-data dynamic system, and has state variables


## Block methods

Every class must provide a number of methods:
    
- `__init__` mandatory to handle block specific parameter arguments.  Additional common block parameters are handled by the superclasses.
- `check`, to validate parameter settings
- `reset`, optional, to restore any state the block keeps in Python at the start of each run
- `configure`, optional, to prepare for a run using the types and shapes of the signals, see [Type inference](Type-inference)
- `start`, to setup the block object just before simulation starts
- `output`, return the block outport valuea as a function of time, state and inputs.
- `deriv`, for `ContinuousBlock` subclass only, return the state derivative vector as a function of time, state and inputs.
- `next`, for `SampledBlock` subclass only, return the next state vector as a function of time, state and inputs.

During block diagram network evaluation the blocks are executed in the order determined by the schedule which ensures that their inputs have already been computed by other blocks.


## Define the class variables

```
class MyBlock(FunctionBlock):

    nin = 1
    nout = 1
```
which declares the number of input and output ports the block has.  These are read without creating
the block, by `bdedit` to draw a new block and by [`blocklint`](Command-line-tools#blocklint).

If the number of ports can ever differ from one block of this type to another, set the class
variable to -1.  That covers any number of ports (`SUM`) and an optional port (the `enable` input
of `INTEGRATOR`).  Otherwise it is the number of ports.

The class docstring says the same thing twice more, in `:inputs:` and `:outputs:` and in a table of
the ports, and all three must agree:

| Ports | `nin` | `:inputs:` | Port numbers in the table |
| ----- | ----- | ---------- | ------------------------- |
| always the same | `2` | `2` | a row for each: `0`, `1` |
| optional | `-1` | `1 or 2` (or `0 or 1`) | a row for each port there can be |
| any number | `-1` | `N` | one row, `i` |

Outputs follow the same rule, with `nout` and `:outputs:`, and use `M` and `j` where both sides
can be any number.  The table is a `list-table` with these four columns, and says when an optional
port is there:

```rst
.. list-table::
    :header-rows: 1

    *   - Port type
        - Port number
        - Types
        - Description
    *   - Input
        - 0
        - float
        - the signal
    *   - Input
        - 1
        - bool
        - enable, only if created with ``enable=True``
    *   - Output
        - 0
        - float
        - the result
```

`bdedit` redraws the ports of a block only when a parameter called `nin`, `nout`, `signs` or `ops`
is changed.  A port that depends on any other parameter, such as `enable`, does not appear.

## Create the `__init__` method

Use a signature line like

```
    def __init__(self, ..., **blockargs):
        super().__init__(**blockargs)

```

where the ellipsis represents your block's parameters.  `blockargs` are standard parameters that are handled by the superclass constructor.  These parameters include `nin` and `nout` which can be used to dynamically set the number of block inputs and outputs.

This method should do the following:

- validate the passed parameters
- save those that are required for execution time as attributes of the object.  Do not use attribute names with underscore prefixes since that namespace is reserved for `bdsim`.  You may also wish to stash other data at this time.
- pass the common block parameters `blockargs` and any other parameters to the superclass.  Parameters include:

    - `nin` the number of input ports
    - `nout` the number of output ports
    - `name` the block name
    - `onames` a tuple of names for output ports, can be `mathtext` format
    - `inames` a tuple of names for input ports, can be `mathtext` format
    - `snames`a tuple of names for states, can be `mathtext` format
    - `nstates` the number of continuous-time states
    - `ndstates` the number of discrete-time states
    - `x0` the initial state vector


## Create the working part of your block

The methods you need to create will depend on the type of block you are creating.

### `output` method

For `SourceBlock`, `FunctionBlock`, `ContinuousBlock` or `SampledBlock` compute the block's output port values $y = f(t, u, x)$ where $x$ is the state, $u$ is the input, and $t$ is time.  

```
    def output(self, t, inports, x):
```

* The current time is `t` as a float
* The values at the block's inport ports are in the list `inputs`
* The state vector of this block is a 1D Numpy array.  For stateless blocks, this will be `None`.
* Block parameters are available as attributes of `self` as created by the `__init__` method.

The method must return a list of output port values.  For a single-output block it must return a list with a single element.

**A `ContinuousBlock` must not use its inputs in `output`.** Its outputs are a function of its state alone (no direct pass through), which is what lets a feedback loop through the block close.  So `inports` can be unresolved (`None`) when `output` is called: during `compile`, and at the start of a run before anything has been computed.  Using it there fails, often with an assertion that does not point back at the cause.

If one of your outputs really depends on an input (for example an acceleration that needs the applied force), compute it in `deriv`, keep it as an attribute, and return that attribute from `output`.  Two rules for the attribute:

* give it a value of the right type and shape from the start (a zero array, not `None`), because the run-time checks report an output that changes type or shape;
* clear it in `reset`, so the next run does not start with the last value of the previous one.

The value returned is then the one from the previous call of `deriv`, one step behind the input.  The robotics toolbox's `FDyn` and `FDyn_X` blocks do exactly this.


### `step` method

For `SinkBlock` or `GraphicsBlock` only, since they have no outputs.

```
    def step(self, t, inports):

        # body in here

        super().step(t, inports)    # last line
```

* The current time is `t` as a float
* The values at the block's inport ports are in the list `inputs`
* Block parameters are available as attributes of `self` as created by the `__init__` method

A block of this type has no return value. It typically takes the input and saves it or transmits it in some fashion.

The last line should call the superclass method, for a graphics block this will update graphics, save animation frames etc.

### `deriv` method

For `ContinuousBlock` only.  The dynamics of the block are described generally by $\dot{x} = f(t, u, x)$ where $x$ is the state, $u$ is the input, and $t$ is time.

```
    def deriv(self, t, inports, x):
```

* The current time is `t` as a float
* The values at the block's inport ports are in the list `inputs`
* The state vector of this block is a 1D Numpy array.  For stateless blocks, this will be `None`.
* Block parameters are available as attributes of `self` created by the `__init__` method

The method must return a 1D Numpy array of the same length as `x`.

### `next` method

For `SampledBlock` only.  The dynamics of the block are described generally by $x_{k+1} = f(t, u_k, x_k,)$ where $x_k$ is the current state, $u_k$ is the current input, and $t$ is time.

```
    def next(self, t, inports, x):
```

* The current time is `t` as a float
* The values at the block's inport ports are in the list `inputs`
* The state vector of this block is a 1D Numpy array.  For stateless blocks, this will be `None`.
* Block parameters are available as attributes of `self` created by the `__init__` method

The method must return a 1D Numpy array of the same length as `x`.

### `start` method

```
    def start(self, simstate):
        super().start(simstate)

        # your code here
```

The method is passed the runtime state which contains a grab bag of useful references regarding the execution environment of the diagram.
This method is called before simulation commences and generally doesn't need to be implemented.  

The exception is for graphics blocks that need to get access to the graphic subsystem to create a plot window.  Command line options are available in `simstate.options` and the maximum simulation time is `simstate.T`.  

If other methods need `simstate`, which is pretty rare, then the required references should be stashed as a block instance variable in this method, so that it can be accessed later.

### `reset` and `configure` methods

These run at the start of every run, in the order `reset`, `configure`, `start`.  Neither is usually needed.

```
    def reset(self):
        # restore state kept in Python, for example a random number generator
        self.rng = np.random.default_rng(self.seed)

    def configure(self):
        # the signatures of the ports are known here, but not in __init__
        shape = self.insig[0].shape      # None unless the input is an ndarray
        self.buffer = np.zeros(shape)
```

`reset` must put the block back as it was at construction, so that a second run starts exactly like the first.
`configure` is the place to use `self.insig` and `self.outsig`; they are `None` if the diagram was compiled with `evaluate=False`.
Both are described, together with the checks that stop a run if a block misbehaves, on the [Type inference](Type-inference) page.

## Parameters

An argument of `__init__` that you want to be changeable after the block is created is a *parameter*, and is registered with one `add_param` call at the end of `__init__`.  The name of the parameter is the name of the argument, and the current value is `self.<name>`.  An argument that is not registered is simply fixed: you only register what can be changed.

``` python
self.add_param("K")                        # can be set at any time, between evaluations
self.add_param("T", when="setup")          # before the run starts, because start() uses it
self.add_param("signs", validate=self._check_signs)   # with a check on the new value
```

Fixed arguments such as `nin` need nothing, though `self.add_param("nin", when="never")` is allowed if you want to document that it is fixed.  A registered parameter can be changed with `block.set_param(name, value)` (which returns the old value), by the `--set block:param=value` option, and it is listed by `bd.report_params()` and the `--param` option.  The new value must be of the same kind as the current one: an array keeps its shape, a number can widen from integer to float but not narrow, a bool stays a bool.  A check given as `validate=` raises `ValueError` if the new value is not acceptable.

If the block does not keep the value under its own name, because it built other blocks or derived state from it, make the parameter a Python `property` whose getter finds the value and whose setter applies it, and register the name in the same way.  The numerator and denominator of `LTI_SISO` are an example: setting either rebuilds the state-space matrices.

See [Block parameters](Block-parameters) for the rules in full, with examples from real blocks, the table of every parameter of every block, and how a subsystem block forwards its parameters to the blocks inside it.

## Finishing touches

### Check your block

[`blocklint`](Command-line-tools#blocklint) checks a block's methods, docstrings, ports, parameters and icon, and tries to run it for one step:

```sh
blocklint MYBLOCK
```

### Create an icon for `bdedit`

See the [documentation](https://github.com/petercorke/bdsim/tree/main/src/bdsim/blocks/Icons) in the `blocks/Icons` folder.

### Create unit tests

Unit tests are important.  Have a look at the tests in the `tests` folder.  You can instantiatiate your block and use the `T_xxx` methods to evaluate its performance without having to create a block diagram or runtime.

### Use type hinting

Because it's a good thing!

### Add docstrings

Docstrings are important for several reasons:

- let the code reader know what the block is doing
- provide hinting inside the IDE.


The docstrings should be written in the general format of docstrings for existing blocks.  There is a docstring for the class, and one for the `__init__` method.  For the latter, each parameter should be described in Sphinx format with roles `:param:` and a `:type:`.

