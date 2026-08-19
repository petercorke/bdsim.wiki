bdsim supports sampled-data (discrete-time) blocks in systems with single or multiple rates, and possibly also continuous states.

# Clock object

All discrete blocks are associated with a `Clock` object which has:

- a specified period and phase offset
- a `blocklist` of all blocks connected to this clock
- a state vector `_x` of all state associated with these blocks, in the order they appear in the `blocklist`.

``` python

    clock = bd.clock(50, "Hz", name="system clock")
```

# Sampled data objects

All sampled-data blocks have a clock object as their first argument.

``` python
    x = ZOH(clock)
    y = PID_S(clock, P=2, I=1)
```

A system can have multiple clocks.
The clock provided to a block dictates that its output is updated only when its `clock`
ticks.  Other blocks in the diagram see the block's outputs as constant until the next tick.

After a run, each clock's state trajectory shows up nested under `out.<clockname>` — see
[Simulation results](Simulation-results) for the full `out.<clockname>.X` layout, and how it differs
from the top-level, continuous-state `out.x`.

# Under the hood

A `Clock` object computes the time of its k'th tick with

```
clock.time(k)   # == k * T + offset
```

Each clock tracks its own tick index in the runtime state, and `clock.next_event(simstate)` computes
the time of the *next* tick from that index and pushes it onto the simulator's event queue via
`simstate.declare_event(clock, t)` — the same shared queue used to support discontinuous inputs and
animation/movie frames, see [Time stepping](Time-stepping).
