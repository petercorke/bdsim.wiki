Most blocks have settings that you give when you create them: the gain of a `GAIN`, the time of a `STEP`, the numerator of a transfer function.  These are the block's **parameters**.  Each one can also be changed afterwards, from your program or from the command line, which is how you tune a model or run a sweep without editing the diagram.  This page describes how to change them, which ones can be changed and when, how to declare them in a block that you write, and, at the end, how a subsystem such as `PID` presents the parameters of the blocks inside it.

# Changing a parameter

## From Python

``` python
old = gain.set_param("K", 3.0)      # returns the old value
gain.K                              # most parameters are also attributes
gain.parameters()                   # {'K': 3.0, 'premul': False}
```

`set_param` checks the new value and raises `ValueError` or `TypeError` if it is not acceptable.  Nothing changes if it raises.

## From `run`

`run` can set parameters as part of the call, which suits a sweep and a threaded run (`sim.submit`):

``` python
out = sim.run(bd, 10, setparam={"gain:K": 3})
out = sim.run(bd, 10, setparam={"gain:K": 3, "step:T": 0.5, "plant:x0": [1, 0]})
```

The keys are `"block:param"`, with the block named by its name or its id number as for `--set`, and the values are
ordinary Python values, not text: an array, a number, a bool, a NumPy scalar such as `np.float32(2)`, or a function.
Each value is checked by `set_param`, so a wrong kind of value, an unknown parameter, or one that is fixed raises
`ValueError` and names the block and the parameter.

> **`setparam` changes the blocks, and they stay changed after the run.**  Unlike the other options of `run` it is not
> for that run only.  A second `run` without `setparam` uses the values that the first one set.  It is the same as
> calling `set_param` on the block before the run, with one difference: it is done after the command line has been
> read, so `-s gain:K=4` on the command line still wins over `setparam={"gain:K": 3}`.

Each change is reported (`changed value of gain:K from 2.0 -> 3`), for `-s` as well as `setparam`, unless the `quiet`
option is set, which is what you want in a sweep.

This is new, and may change as we learn how it is used.  To put the blocks back, `set_param` the old values, which
it returns.

## From the command line

``` shell
% ./eg1.py --set gain.0:K=3
% ./eg1.py --set plant.0:x0="1 0" --set step.0:T=0.5
% ./eg1.py --param                     # list the parameters and their values
```

`--set` (or `-s`) takes `block:param=value`, and can be given several times.  The block is its name, or its id number as shown by the reports.  A block in a [subsystem](Subsystems) has the path of the subsystem in its name, for example `sub/gain.0:K`.  The text is read according to the type of the **current** value:

| current value | text | example |
| ------------- | ---- | ------- |
| number | a number | `3`, `0.5`, `1e-3` |
| bool | `true`, `false`, `yes`, `no`, `on`, `off`, `1` or `0` | `true` |
| string | the string | `sine` |
| vector | numbers separated by spaces or commas | `1 2 3` |
| matrix | rows separated by `;` | `1 2; 3 4` |
| none (the current value is `None`) | a number if it looks like one, otherwise the text | `0.5` |
| function, object, list, dict | cannot be set from text | use `set_param` in code |

`--param` prints the same table as `bd.report_params()`: the name exactly as `--set` wants it, the current value, its type, and when it can be set.  Parameters that are fixed when the block is created are only listed with `report_params(fixed=True)`.

## What is an acceptable value

The current value says what is acceptable, so a block does not have to declare types:

* an **array** keeps its shape and dtype.  A list of numbers is converted to an array, and an integer array can be set into a float one.  An array with a single element also accepts a number
* a **bool** stays a bool
* a **number** can widen, from integer to float, but not narrow.  A bool is not a number here
* a **function** stays callable
* anything else must be the same type

A block can add its own check, for example that two parameters stay consistent, and a parameter that legitimately takes several forms (a slice, or a list of indices) switches the type check off and does its own.

# When a parameter can be set

| when | meaning | examples |
| ---- | ------- | -------- |
| `anytime` | between any two evaluations, even in the middle of a run | `GAIN.K`, `STEP.off`, `INTEGRATOR.min` |
| `setup` | before the run starts, including with `--set`.  Refused once the run has started, because `start()` has already used the value to build something: an event, a figure, an initial state | `STEP.T`, `WAVEFORM.freq`, every `x0`, the graphics options of `SCOPE` |
| `never` | fixed when the block is created.  It is structure, and the rest of the diagram depends on it | `nin`, `nout`, `clock`, `MUX.nin` |

The initial state `x0` is `setup`: the integrator collects the initial states of all blocks once, at the start of the run, after the `--set` options have been applied.

# Declaring parameters in a block

A parameter that can be changed is registered with one `add_param` call, at the end of `__init__`.  The name is the name of the argument and the current value is `self.<name>`.  There are five patterns, and all of them are used by the blocks in `bdsim`.

An argument that is **not** registered is simply not a parameter: `set_param` and `--set` refuse it, with a message that lists what can be set.  So a block only has to register what it wants to be changeable.  Registering a fixed argument with `when="never"` is optional; it gives a clearer message ("fixed when the block is created") and lists it in `report_params(fixed=True)`.  The blocks in `bdsim` itself register every argument, because a test insists that each one is a conscious decision, but a block in your own package does not have to.

**A plain attribute.**  The value is kept as `self.K` and used directly.

``` python
class Gain(FunctionBlock):          # abridged
    def __init__(self, K=1, premul=False, **blockargs):
        super().__init__(**blockargs)
        self.K = K
        self.premul = premul
        self.add_param("K")
        self.add_param("premul")
```

**`when="setup"`, or `when="never"` for documentation.**

``` python
self.add_param("T", when="setup")       # STEP: start() declares the event at T
self.add_param("nin", when="never")     # optional: MUX documents that nin is fixed
```

**A check on the new value**, `validate=`.  It is called with the new value, after the type has been checked, and raises if it is not acceptable.  If it returns a value that replaces the new value, which lets two parameters that must agree be changed together.  `STEP` uses this: `off` and `on` are the signal, so they must stay one [type](Type-inference), and setting one from an integer to a float promotes both.

``` python
self.add_param("off", validate=self._check_off)
self.add_param("on", validate=self._check_on)
```

**A property**, when the block does not keep the value under its own name because it built other blocks or derived state from it.  The getter finds the value and the setter applies it.  `LTI_SS.D` is conformed to the shapes of `B` and `C`; the numerator and denominator of `LTI_SISO` rebuild the state-space matrices `A`, `B` and `C`, and the setter refuses a change that would alter the order of the system, since that is the number of states:

``` python
@property
def num(self):
    return self._num

@num.setter
def num(self, value):
    self._set_tf(value, self._den)      # rebuilds A, B, C, or raises
```

``` python
self.add_param("num")
self.add_param("den")
```

`WAVEFORM` keeps its frequency in Hz but `freq` is in the `unit` that was given, so its property converts both ways; its `min` and `max` are derived from `amplitude` and `offset`, and setting one changes those two.  A setter should check everything before it changes anything, so a refused value leaves the block as it was.

**A parameter with several forms**, `coerce=False`.  `SLICE1.index` is a list, an integer, or a `(start, stop, step)` tuple, so the type of the current value says nothing about the next one.  The property setter normalises it:

``` python
self.add_param("index", coerce=False)
```

Within `bdsim`, a test (`tests/test_parameters.py`) reads the source of every block and fails if an `__init__` argument is not registered, so a new block cannot leave one out.  Registering is a decision, not a formality: for each argument choose `anytime`, `setup` or `never`, and whether the value needs a property.

# Parameters of all blocks

The *how* column says how the value is applied: **attribute** is a plain `self.<name>`, **validate** is an attribute with a check, **property** has its own getter and setter, and **forward** belongs to a subsystem, see below.  For a forwarded parameter *when* is that of the inner block.

### Sources

| block | parameter | when | how | meaning |
| ----- | --------- | ---- | --- | ------- |
| `CONSTANT` | `value` | anytime | attribute | the constant |
| `CONSTANT` | `asarray` | never | attribute | convert a list or tuple of numbers to an `ndarray` of `int64` or `float64` |
| `PIECEWISE` | `seq` | anytime | property | sequence of time, value pairs |
| `PIECEWISE` | `asarray` | never | attribute | convert a list or tuple of numbers used as a value to an `ndarray` of `int64` or `float64` |
| `RAMP` | `T` | setup | attribute | time of ramp start |
| `RAMP` | `off` | anytime | validate | initial value |
| `RAMP` | `slope` | anytime | validate | gradient of slope |
| `STEP` | `T` | setup | attribute | time of step |
| `STEP` | `off` | anytime | validate | initial value |
| `STEP` | `on` | anytime | validate | final value |
| `STEP` | `asarray` | never | attribute | convert a list or tuple of numbers to an `ndarray` of `int64` or `float64` |
| `TIME` | `value` | never | attribute | accepted and ignored, the block outputs the time |
| `WAVEFORM` | `wave` | setup | attribute | type of waveform to generate, one of: 'sine', 'square' [default], 'triangle' |
| `WAVEFORM` | `freq` | setup | property | frequency, in `unit` |
| `WAVEFORM` | `unit` | never | attribute | frequency unit, one of: 'rad/s', 'Hz' [default] |
| `WAVEFORM` | `phase` | setup | attribute | Initial phase of signal in the range [0,1] |
| `WAVEFORM` | `amplitude` | anytime | attribute | amplitude |
| `WAVEFORM` | `offset` | anytime | attribute | signal offset |
| `WAVEFORM` | `min` | anytime | property | minimum value, sets `amplitude` and `offset` |
| `WAVEFORM` | `max` | anytime | property | maximum value, sets `amplitude` and `offset` |
| `WAVEFORM` | `duty` | setup | attribute | duty cycle for square wave in range [0,1] |

### Sinks

| block | parameter | when | how | meaning |
| ----- | --------- | ---- | --- | ------- |
| `EVENT` | `direction` | setup | property | event crossing direction, one of `'^'`, `'v'`, `'+'`, `'-'` |
| `EVENT` | `func` | anytime | validate | user callback invoked when event is detected |
| `EVENT` | `fargs` | anytime | property | extra positional args passed to callback |
| `EVENT` | `fkwargs` | anytime | property | extra keyword args passed to callback |
| `NULL` | `nin` | never | attribute | number of input ports |
| `PRINT` | `fmt` | anytime | attribute | Format string |
| `PRINT` | `file` | setup | attribute | file to write data to |
| `STOP` | `func` | anytime | validate | evaluate stop condition |
| `WATCH` | `nin` | never | attribute | number of input ports |

### Functions

| block | parameter | when | how | meaning |
| ----- | --------- | ---- | --- | ------- |
| `CLIP` | `min` | anytime | attribute | Minimum value |
| `CLIP` | `max` | anytime | attribute | Maximum value |
| `FUNCTION` | `func` | anytime | validate | function or lambda, or list thereof |
| `FUNCTION` | `fargs` | anytime | validate | extra positional arguments passed to the function |
| `FUNCTION` | `fkwargs` | anytime | validate | extra keyword arguments passed to the function |
| `FUNCTION` | `persistent` | setup | property | pass in a reference to a dictionary instance to hold persistent state |
| `FUNCTION` | `nin` | never | attribute | number of inputs |
| `FUNCTION` | `nout` | never | attribute | number of outputs |
| `GAIN` | `K` | anytime | attribute | The gain value |
| `GAIN` | `premul` | anytime | attribute | premultiply by constant, default is postmultiply |
| `INTERPOLATE` | `x` | anytime | property | x-values of function |
| `INTERPOLATE` | `y` | anytime | property | y-values of function |
| `INTERPOLATE` | `xy` | anytime | property | combined x- and y-values of function |
| `INTERPOLATE` | `kind` | anytime | property | interpolation method |
| `INTERPOLATE` | `time` | never | attribute | x new is simulation time |
| `POW` | `p` | anytime | attribute | The exponent value |
| `POW` | `matrix` | anytime | attribute | matrix power, not elementwise exponentiation |
| `PROD` | `ops` | anytime | validate | operations associated with input ports, accepted characters: * or / |
| `PROD` | `matrix` | never | attribute | deprecated, matrix vs elementwise operation is now auto-detected from the input type and this argument has... |
| `SUM` | `signs` | anytime | validate | a string comprising `+` or `-` characters |
| `SUM` | `mode` | anytime | validate | controls addition mode, per element, string comprises `r` or `c` or `C` or `L` |

### Linear algebra

| block | parameter | when | how | meaning |
| ----- | --------- | ---- | --- | ------- |
| `FLATTEN` | `order` | anytime | attribute | flattening order, either "C" or "F" |
| `INVERSE` | `pinv` | anytime | attribute | force pseudo inverse |
| `NORM` | `ord` | anytime | attribute | Order of the norm |
| `NORM` | `axis` | anytime | attribute | specifies the axis along which to compute the vector norms |
| `SLICE1` | `index` | anytime | property | elements to select: a list, a 3-tuple (start, stop, step) or an integer |
| `SLICE2` | `rows` | anytime | property | row selection |
| `SLICE2` | `cols` | anytime | property | column selection |

### Connections

| block | parameter | when | how | meaning |
| ----- | --------- | ---- | --- | ------- |
| `DEMUX` | `nout` | never | attribute | number of outputs |
| `DICT` | `keys` | never | attribute | list of dictionary keys |
| `INDEX` | `index` | anytime | property | elements of input array |
| `INPORT` | `nout` | never | attribute | Number of output ports |
| `ITEM` | `item` | anytime | attribute | name of dictionary item |
| `MUX` | `nin` | never | attribute | Number of input ports |
| `OUTPORT` | `nin` | never | attribute | Number of input ports |
| `SUBSYSTEM` | `subsys` | never | attribute | Subsystem as a `.bd` filepath, module name, or `BlockDiagram` instance |
| `SUBSYSTEM` | `nin` | never | attribute | Number of input ports |
| `SUBSYSTEM` | `nout` | never | attribute | Number of output ports |
| `SUBSYSTEM` | `allow_eval` | never | attribute | (`.bd` mode only) `True` enables eval silently, `False` refuses `=...` expressions, `None` (default) warns... |
| `SUBSYSTEM` | `trace_eval` | never | attribute | (`.bd` mode only) print each expression before evaluation. |
| `SUBSYSTEM` | `globalvars` | never | attribute | (`.bd` mode only) extra names available when evaluating `"=..."` parameter expressions. |

### Continuous-time

| block | parameter | when | how | meaning |
| ----- | --------- | ---- | --- | ------- |
| `DERIV` | `alpha` | inner | forward | filter pole in units of rad/s |
| `DERIV` | `gain` | inner | forward | gain or scaling factor |
| `DERIV` | `x0` | inner | forward | initial state of the integrator |
| `DERIV` | `y0` | setup | property | initial output, from which `x0` is calculated |
| `DERIV2` | `wn` | anytime | property | natural frequency in units of rad/s |
| `DERIV2` | `zeta` | anytime | property | damping ratio |
| `DERIV2` | `gain` | anytime | property | gain or scaling factor |
| `DERIV2` | `unit` | never | attribute | units of wn |
| `DERIV2` | `x0` | setup | property | initial states |
| `INTEGRATOR` | `gain` | anytime | attribute | gain or scaling factor |
| `INTEGRATOR` | `min` | anytime | property | Minimum value of state |
| `INTEGRATOR` | `max` | anytime | property | Maximum value of state |
| `INTEGRATOR` | `x0` | setup | property | Initial state |
| `LTI_SISO` | `num` | anytime | property | Numerator coefficients in descending powers of :math:`s`. |
| `LTI_SISO` | `den` | anytime | property | Denominator coefficients in descending powers of :math:`s`. Does not have to be normalized. |
| `LTI_SISO` | `form` | never | attribute | The canonical form of the realization |
| `LTI_SISO` | `order` | never | attribute | The state ordering convention |
| `LTI_SISO` | `verbose` | never | attribute | If True, print the state-space matrices |
| `LTI_SISO` | `x0` | setup | property | initial states |
| `LTI_SS` | `A` | anytime | attribute | system matrix |
| `LTI_SS` | `B` | anytime | attribute | input matrix |
| `LTI_SS` | `C` | anytime | attribute | output matrix |
| `LTI_SS` | `D` | anytime | property | feedthrough matrix |
| `LTI_SS` | `x0` | setup | property | initial states |
| `PID` | `P` | inner | forward | proportional gain |
| `PID` | `structure` | never | attribute | the structure of the PID implementation, "parallel" (default), "series", "standard\|ideal" |
| `PID` | `I` | inner | forward | integral gain |
| `PID` | `I_limit` | anytime | property | integral limit |
| `PID` | `D` | inner | forward | derivative gain |
| `PID` | `D_pole` | inner | forward | filter pole for derivative estimate |

### Sampled (discrete-time)

| block | parameter | when | how | meaning |
| ----- | --------- | ---- | --- | ------- |
| `DERIV_S` | `clock` | never | attribute | clock source |
| `DERIV_S` | `gain` | anytime | attribute | gain or scaling factor |
| `DERIV_S` | `x0` | setup | property | initial states |
| `INTEGRATOR_S` | `clock` | never | attribute | clock source |
| `INTEGRATOR_S` | `gain` | anytime | attribute | gain or scaling factor |
| `INTEGRATOR_S` | `min` | anytime | property | Minimum value of state |
| `INTEGRATOR_S` | `max` | anytime | property | Maximum value of state |
| `INTEGRATOR_S` | `enable` | anytime | validate | function to enable or disable integration |
| `INTEGRATOR_S` | `x0` | setup | property | Initial state |
| `LTI_SISO_S` | `num` | anytime | property | Numerator coefficients in descending powers of :math:`z`. |
| `LTI_SISO_S` | `den` | anytime | property | Denominator coefficients in descending powers of :math:`z`. Does not have to be normalized. |
| `LTI_SISO_S` | `clock` | never | attribute | clock source |
| `LTI_SISO_S` | `form` | never | attribute | The canonical form of the realization |
| `LTI_SISO_S` | `order` | never | attribute | The state ordering convention |
| `LTI_SISO_S` | `verbose` | never | attribute | If True, print the state-space matrices |
| `LTI_SISO_S` | `x0` | setup | property | initial states |
| `LTI_SS_S` | `clock` | never | attribute | clock source |
| `LTI_SS_S` | `A` | anytime | attribute | system matrix |
| `LTI_SS_S` | `B` | anytime | attribute | input matrix |
| `LTI_SS_S` | `C` | anytime | attribute | output matrix |
| `LTI_SS_S` | `D` | anytime | property | feedthrough matrix |
| `LTI_SS_S` | `x0` | setup | property | initial states |
| `PID_S` | `P` | inner | forward | proportional gain |
| `PID_S` | `clock` | never | attribute | clock source |
| `PID_S` | `structure` | never | attribute | the structure of the PID implementation, "parallel" (default), "series", "standard\|ideal" |
| `PID_S` | `I` | inner | forward | integral gain |
| `PID_S` | `I_limit` | anytime | property | integral limit |
| `PID_S` | `I_band` | anytime | property | band within which integral action is active |
| `PID_S` | `D` | inner | forward | derivative gain |
| `ZOH` | `clock` | never | attribute | clock source |
| `ZOH` | `x0` | setup | property | Initial value of the hold |

### Displays

| block | parameter | when | how | meaning |
| ----- | --------- | ---- | --- | ------- |
| `ANIMATION` | `init` | setup | attribute | initialization function with signature init(fig, ax) |
| `ANIMATION` | `update` | anytime | attribute | update function with signature update(frame, fig, ax) |
| `SCOPE` | `nin` | never | attribute | number of inputs |
| `SCOPE` | `vector` | setup | attribute | vector signal on single input port |
| `SCOPE` | `styles` | setup | attribute | styles for each line to be plotted |
| `SCOPE` | `stairs` | setup | attribute | force staircase style plot for all lines |
| `SCOPE` | `scale` | setup | attribute | fixed y-axis scale, or 'auto' |
| `SCOPE` | `labels` | setup | attribute | labels for the plotted signals |
| `SCOPE` | `grid` | setup | attribute | draw a grid |
| `SCOPE` | `title` | setup | attribute | title of plot |
| `SCOPE` | `loc` | setup | attribute | location of legend, see :meth:`matplotlib.pyplot.legend` |
| `SCOPEXY` | `style` | setup | attribute | line style |
| `SCOPEXY` | `scale` | setup | attribute | fixed y-axis scale, or 'auto' |
| `SCOPEXY` | `aspect` | setup | attribute | aspect ratio |
| `SCOPEXY` | `labels` | setup | attribute | axis labels (xlabel, ylabel) |
| `SCOPEXY` | `init` | setup | attribute | function to initialize the graphics |
| `SCOPEXY1` | `indices` | setup | attribute | indices of elements to select from block input vector |
| `SCOPEXY1` | `labels` | setup | attribute | axis labels (xlabel, ylabel) |

### Spatial

| block | parameter | when | how | meaning |
| ----- | --------- | ---- | --- | ------- |
| `POSEINTEGRATOR` | `x0` | setup | property | Initial pose |
| `POSEINTEGRATOR_S` | `clock` | never | attribute | clock source |
| `POSEINTEGRATOR_S` | `x0` | setup | property | Initial pose |
| `POSE_POSTMUL` | `pose` | anytime | attribute | pose to apply |
| `POSE_PREMUL` | `pose` | anytime | attribute | pose to apply |

# Subsystem parameters: forwarding

Some blocks are not one block but a small diagram.  `PID` is a P gain, an integrator, a `DERIV` block and some summing junctions; `DERIV` is itself a subsystem of an integrator, two gains and a sum.  When the diagram is [compiled](Compiling) the subsystem is flattened into its parent, and the `PID` block itself no longer exists, only its parts do (`pid.0/P`, `pid.0/I`, `pid.0/D/alpha` ...).  Yet you would like to say `P=2` to the PID block, and not have to know that the proportional gain is the `K` of an inner block called `P`.

A subsystem block therefore declares parameters that **stand for** a parameter of an inner block.  They are *forwarded*:

``` python
class PID(SubsystemBlock):           # abridged
    def __init__(self, P=0.0, I=0.0, D=0.0, D_pole=1, I_limit=None, **blockargs):
        ...
        Pblock = subsystem.GAIN(P, name="P")
        Iblock = subsystem.INTEGRATOR(gain=I, name="I")
        Dblock = subsystem.DERIV(alpha=D_pole, gain=D, name="D")
        ...
        super().__init__(subsystem=subsystem, **blockargs)

        self.add_param("P", forward=(Pblock, "K"))
        self.add_param("I", forward=(Iblock, "gain"))
        self.add_param("D", forward=(Dblock, "gain"))
        self.add_param("D_pole", forward=(Dblock, "alpha"))
```

so that

``` python
pid = bd.PID(P=1, I=2, D=3, name="pid")
pid.set_param("P", 4)         # sets K of the gain block inside, returns the old value 1
pid.parameters()              # {'P': 4, 'I': 2, 'I_limit': None, 'D': 3, 'D_pole': 1}
```

and, from the command line, `--set pid:P=4`.

## How it works

* **The inner block does the work.**  `set_param` and the current value are passed on to the inner block, so its type checking, its validation and its `when` apply, and the subsystem keeps no copy of the value that could drift out of step.  An error names the parameter you asked for.
* **Forwards chain.**  The target can itself be a forwarded parameter.  `PID.D_pole` forwards to `DERIV.alpha`, which forwards to the `K` of a gain block inside the `DERIV`.  Subsystems nest to any depth, and nothing in the mechanism knows how deep.
* **The target is a block object, not a name.**  The blocks of a subsystem are renamed when it is flattened (`P` becomes `pid/P`), but they are the same objects, so a forward made when the block was created is still right afterwards.  It also survives the copy that `SUBSYSTEM` makes of a diagram: the copy has its own inner blocks, and its forwards point at them, not at the original.
* **Checked early.**  `add_param` refuses a forward to a parameter that does not exist or is fixed, so a mistake shows when the block is built and not on the first `--set`.
* **When it can be set** is that of the inner parameter, so a forwarded `x0` is `setup`.

A forward is the simple case, one parameter standing for one inner parameter.  When the mapping is more than that, the subsystem uses an ordinary property, as any other block does.  `PID.I_limit` is one number or a pair, and sets both the `min` and `max` of the integrator; `DERIV.y0` is the initial output, from which the integrator state is calculated.

## A term that is not there

The structure of a subsystem can depend on its arguments.  `PID(P=1, I=2)` has no derivative term, and nothing can add one later, since that would change the diagram and the execution order.  Its `D` and `D_pole` are registered as **unavailable**, with the reason:

``` python
pid.set_param("D", 1)
# ValueError: block pid: parameter 'D' cannot be set, the block was built without
#             a derivative term (D=0), which cannot be added
```

They are not listed by `parameters()` or `--param`.  `add_param(name, unavailable="why")` does this.  This is why `DERIV` always contains its gain block, even when the gain is 1: otherwise `PID(D=1)` could never change `D`.

## Finding the subsystem after compile

Once the diagram is compiled the subsystem block is not in `bd.blocknames`, because it is no longer part of the network.  It is kept in `bd.subsystems`, keyed by its full name, and `bd["pid"]`, `--set` and `--param` look there too.  Names are full paths, so a `PID` inside a `SUBSYSTEM` named `sub` is `sub/pid`, and the proportional gain of that is `--set sub/pid:P=5`.

The signals that enter and leave a subsystem are found through the same block, `bd["pid"].inports` and `.outports`, see [Subsystems](Subsystems).

The report lists a subsystem that declares parameters by its own name, `pid:P`, instead of the blocks inside it.  Those can still be set by their own names (`pid/P:K`), which is useful if you need something the subsystem does not offer, but they are not listed, because they are an implementation detail of the subsystem.

A `SUBSYSTEM` block that loads a `.bd` file or module declares no parameters, since bdsim cannot know what you meant to expose.  Its inner blocks are listed and settable by path as usual, for example `sub/gain.0:K`.

## Writing your own

To give a subsystem block of your own a clean interface, build the inner blocks in `__init__`, keep a reference to the ones you want to expose, and after `super().__init__(subsystem=...)` register a forward for each.  Pass the block object, not its name.  A parameter that depends on a choice made while building the subsystem, such as whether a term exists, is registered as a forward in one branch and as `unavailable` in the other.

Related pages: [Subsystems](Subsystems), [Runtime options](Runtime-options), [Creating a new block](Creating-a-new-block), [Block methods and attributes](Block-methods-and-attributes), [Type inference and run-time checks](Type-inference), [PID control](PID-control).
