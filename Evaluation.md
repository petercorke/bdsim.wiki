# Execution plan

At `compile` time the block diagram is analysed to create an execution plan.  The result is a list of lists of blocks.  The index of the outer list is the execution step, and all blocks in the inner list can be executed knowing their inputs have been computed in previous execution steps.  The plan can be shown by:

* `bd.report_schedule()` as a formatted table
* `bd.schedule_dotfile('plan.dot')` as a [GraphViz](https://graphviz.org) graph, for example

![Execution plan](https://github.com/petercorke/bdsim/raw/main/docs/figs/plan.png)

This is a [data flow graph](https://en.wikipedia.org/wiki/Dataflow) and arcs represent data dependencies.
Each column of this graph represents an execution step.    All blocks executed in the same step could be executed in parallel since they are not dependent on each other.


Step 0 of the plan includes all blocks whose output values are already known:

- the outputs of the source blocks such as constants or waveform generators
- the outputs of the stateful `ContinuousBlock`/`SampledBlock` subclasses, which are a function of their state

The plan is executed/evaluated by
```
bd.evaluate(state_map, t, sinks=True, check=None)
```
where `state_map` is a `dict[Block, ndarray]` built by `bd.state_map(x, simstate)` from the integrator's state vector `x`, and `t` is the current simulation time.

Each block, apart from source blocks, has an `input` list whose elements correspond to its input ports.
During execution the block's `output` method is called and it computes its output as a function of the `input` values and time.
The result is a list whose elements correspond to the block's output ports which the method returns.
`evaluate` copies the elements of that list to elements of the `input` list of the blocks it is connected to, as dictated by the block diagram's wiring network.

Unless `check` is false, each output is checked as it is produced: the block returned a list of the right length, a float or complex value is not NaN or Inf, and the value still has the signature recorded when the diagram was compiled.  The default for `check` is the diagram's `check` attribute, which `run` sets from the `check` option; `--no-check` turns the checks off.  See [Type inference](Type-inference).

# Integration

By default the scipy Runge-Kutta 45 algorithm is used.  This is a variable step
integrator which evaluates the state derivative multiple times before it converges on an estimate of x(t).
The integrator doesn't run over the whole simulation in one call — it's invoked once per interval
between scheduled events (clock ticks, animation frames, discontinuities); see
[Time stepping](Time-stepping) for how those interval boundaries work and how they interact with
integration.
The main steps are:

1. Get the initial state vector.  Each stateful blocks holds its own initial state, the `getstate0` method of these blocks is called and the values concatenated to create `x0`.
2. The integrator is initialised and it computes the state trajectory by making multiple requests for the derivative of the system state

# Determining derivatives

Each derivative calculation requires evaluating the entire network for a particular state vector provided by the integrator.  The steps are:

1. Build a `state_map` from the state vector with `bd.state_map(x, simstate)` — a `dict[Block, ndarray]` giving each stateful block a direct view onto its own slice of `x`.
2. Evaluate the entire block diagram with `bd.evaluate(state_map, t, sinks=False)`.
3. Harvest the state derivatives with `bd.deriv(t)`, which calls each stateful block's `deriv` method with its slice of `state_map` and its current input values, and concatenates the results.

Although block execution is sequential, as far as the integrator is concerned this is an atomic operation, occurring at a single point in simulation time.


# The state vector

Numerical integration updates a 1D state vector.  Each stateful block is concerned with a part of the state vector. (This is the integrator's working state during a run — the logged trajectory a reader normally wants is `out.x`/`out.<clockname>.X` after the run finishes, see [Simulation results](Simulation-results).)

- before the integration begins the `getstate0` method of each `ContinuousBlock` subclass is called to return its initial state vector.  This is typically handled by a default method in the `ContinuousBlock` class from the instance variable `_x0`.  The initial state for the integration is the concatenation of all these individual state vectors.

- for every evaluation, `bd.state_map(x, simstate)` builds a `dict[Block, ndarray]` mapping each stateful block directly to its slice of the passed-in state vector `x` — a view, not a copy.  This map is passed straight to `output`/`deriv` as an argument, rather than each block pulling its own state from a shared vector.