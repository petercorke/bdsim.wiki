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

# Under the hood

A `Clock` object has a method

```
next(t)
```
which returns the time of its next sample that is greater than `t`.


This mechanism is shared with the [event queue](Event-handling) which is used to support discontinuous inputs.
