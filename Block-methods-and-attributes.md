The `Block` object and its subclasses are key to `bdsim`.

# Subclasses

| Subclass | Purpose |
| -------- | ------- |
| `SourceBlock` | outputs only; source value is a function of parameters and time |
| `SinkBlock` | inputs only; consumes signals but has no outputs |
| `GraphicsBlock` | graphical sink block; a `SinkBlock` that creates or updates a display |
| `FunctionBlock` | instantaneous function of inputs with no state |
| `ContinuousBlock` | continuous-time dynamic block with continuous state |
| `SampledBlock` | sampled-data dynamic block with discrete state and an owning clock |
| `SubsystemBlock` | wraps a subsystem block diagram behind one block interface |
| `TransferBlock` | deprecated alias for `ContinuousBlock` |
| `ClockedBlock` | deprecated alias for `SampledBlock` |

# Methods

| Method name | Called when | Purpose |
| ----------- | ----------- | ------- |
| `__init__` | construction | set core block metadata such as ports, names, state counts, clock, and owning block diagram |
| `__init_subclass__` | class definition time | infer block class and validate subclass API consistency |
| `add_param` | `__init__` | register one parameter, with `when=` it can be set (`anytime`, `setup` or `never`), an optional `validate=` check and `coerce=`; one call per `__init__` argument |
| `remove_param` | `__init__` | drop a parameter registered by a parent class that does not apply, for example `LTI_SISO` drops the state-space matrices |
| `set_param` | `--set`, remote tools, code | set a registered parameter, checking the new value against the type of the current one; returns the old value |
| `parameters` | introspection | the parameters that can be set, `{name: current value}` |
| `inport_names` | construction/setup | set symbolic names for input ports |
| `outport_names` | construction/setup | set symbolic names for output ports |
| `state_names` | construction/setup | set symbolic names for state variables |
| `reset` | start of each run, before `configure` | restore the block's own initial internal state (the default does nothing); it does not touch the values on the wires |
| `configure` | start of each run, after `reset` and before `start` | prepare for the run using the signatures of the ports, `insig` and `outsig`; the default does nothing, see [Type inference](Type-inference) |
| `start` | simulation start | block-specific startup hook |
| `check` | simulation start | validate port counts, names, and block initialization |
| `done` | simulation end | block-specific cleanup hook |
| `output` | runtime evaluation | compute outputs for source, function, and continuous blocks |
| `step` | runtime update | consume inputs for sink and graphics blocks |
| `deriv` | continuous-state update | compute state derivatives for `ContinuousBlock` subclasses |
| `setstate` | state-vector assignment | bind a slice of the global state vector to the block |
| `getstate0` | simulation initialization | return the initial state vector |
| `next` | sampled-state update | compute next discrete state for sampled blocks that implement it |
| `inport_value` | runtime/debug | read one input port value |
| `inport_values` | runtime/debug | read all input port values |
| `outport_value` | runtime/debug | read one cached output port value |
| `inport_name` | introspection | return one input port name |
| `outport_name` | introspection | return one output port name |
| `source_name` | introspection | return the source driving an input port |
| `outport_slot` | compile/runtime wiring | access the mutable value slot for an output port |
| `bind_input_slot` | compile/runtime wiring | bind an input port to an upstream output slot |
| `_publish_output_values` | runtime evaluation | cache outputs and publish them to bound output slots; a 1-D `ndarray` of size 1 is collapsed to a scalar here, once |
| `add_input_wire` | diagram compilation | record a wire entering the block |
| `add_output_wire` | diagram compilation | record a wire leaving the block |
| `compile` | diagram compilation | finalize block-local wiring state |
| `__getitem__` | diagram construction | create a `Plug` by output index or slice |
| `__setitem__` | diagram construction | connect a source to an input port |
| `__getattr__` | diagram construction | resolve named ports as plugs |
| `__setattr__` | diagram construction | connect wires using named ports |
| `info` | introspection | print human-readable block information |

## Operator-based wiring

| Method name | Called when | Purpose |
| ----------- | ----------- | ------- |
| `_autoconstant` | diagram construction | create an implicit `CONSTANT` block for a literal operand |
| `_autogain` | diagram construction | create an implicit `GAIN` block for scalar or matrix scaling |
| `_autopow` | diagram construction | create an implicit `POW` block for exponentiation |
| `__rshift__` | diagram construction | connect blocks or plugs using `>>` |
| `__add__` | diagram construction | create an implicit `SUM("++")` block for block or constant addition |
| `__radd__` | diagram construction | create an implicit `SUM("++")` block for reflected addition |
| `__sub__` | diagram construction | create an implicit `SUM("+-")` block for subtraction |
| `__rsub__` | diagram construction | create an implicit `SUM("+-")` block for reflected subtraction |
| `__neg__` | diagram construction | create an implicit `GAIN(-1)` block for unary negation |
| `__pow__` | diagram construction | create an implicit `POW` block for exponentiation |
| `__mul__` | diagram construction | create an implicit `PROD` or `GAIN` block for multiplication |
| `__rmul__` | diagram construction | create an implicit `GAIN` block for reflected scalar or matrix multiplication |
| `__truediv__` | diagram construction | create an implicit `PROD("*/")` block for division |
| `__rtruediv__` | diagram construction | create an implicit `PROD("*/")` block for reflected division |

## GraphicsBlock only

| Method name | Called when | Purpose |
| ----------- | ----------- | ------- |
| `start` | simulation start | initialize figure/animation support |
| `step` | runtime update | refresh the figure and optionally capture movie frames |
| `done` | simulation end | finish rendering and optionally close out movie writing |
| `savefig` | after or at end of simulation | save the figure to an image file |
| `create_figure` | graphics setup | create the matplotlib figure used by the block |

## ContinuousBlock and SampledBlock only

| Method name | Called when | Purpose |
| ----------- | ----------- | ------- |
| `getstate0` | simulation initialization | return the initial state vector |
| `setstate` | state-vector assignment | attach the current state slice to the block |
| `check` | simulation start | validate state dimensions and initialization |
| `deriv` | continuous integration | compute state derivatives for `ContinuousBlock` |
| `next` | sampled update | compute next discrete state for sampled subclasses that define it |

# Attributes

| Attribute name | Purpose |
| -------------- | ------- |
| `nin` | number of input ports |
| `nout` | number of output ports |
| `nstates` | number of continuous-time states |
| `ndstates` | number of discrete-time states |
| `blockclass` | block family such as `source`, `sink`, `function`, `continuous`, or `sampled` |
| `type` | block type name such as `gain`, `sum`, or `integrator` |
| `name` | block instance name normalized for Python use |
| `name_tex` | original display name before identifier normalization |
| `fullname` | fully qualified block name including parent subsystem context |
| `id` | unique integer identifier assigned by the block diagram |
| `bd` | owning block diagram |
| `pos` | optional graphical position hint |
| `shape` | optional graphical shape hint |
| `hasstate` | true if the block has continuous or discrete state |
| `isclocked` | true if the block is governed by a clock |
| `isgraphics` | true if the block is a graphics block |
| `sources` | upstream blocks driving this block |
| `inports` | input plugs exposed by the block |
| `insig` | signatures of the input ports, a list of `Signature` or `None` where the wire is unknown, see [Type inference](Type-inference) |
| `outsig` | signatures of the output ports, as `insig` |
| `_inport_names` | internal list of input port labels |
| `_outport_names` | internal list of output port labels |
| `_state_names` | internal list of state labels |
| `_input_wires` | wires connected to each input |
| `_output_wires` | wires connected to each output |
| `_inport_slots` | bound runtime value slots for each input; each is the upstream block's output slot, so `insig` is the producer's `outsig` |
| `_outport_slots` | runtime value slots owned by the block outputs; a slot holds the `value` on the wire and its `signature` |
| `_output_values` | cached output values |
| `_x0` | initial state vector for continuous or sampled blocks |
| `_x_view` | current view onto the active state vector |
| `_clock` | owning `Clock` for sampled blocks |
| `_clocked` | internal flag for sampled blocks |
| `_graphics` | internal flag for graphics blocks |
| `_parameters` | registered tunable parameters |

