# Summary

This Python package enables modelling and simulation of dynamic systems conceptualized in block diagram form, but represented in terms of Python class and method calls.  Unlike Simulink or LabView we write Python code rather than drawing boxes and wires.  Wires can communicate any Python type such as scalars, lists, numpy arrays, other objects, and even functions.

# Changes

## 2021-03-28  commit 2296858

### Major syntax change. 

The old syntax

```python
import bdsim

bd = bdsim.BlockDiagram()  # create an empty block diagram

 .
 .
 .
out = bd(5)  # simulate the model
```

is now

```python
import bdsim

sim = bdsim.BDSim(animation=True)  # create simulator
bd = sim.blockdiagram()  # create an empty block diagram

 .
 .
 .
out = sim.run(bd, 5)  # simulate the model
```

Trying to separate out all the operating specific stuff (matplotlib, argparse, SciPy) from the blocks and wires.  Longer term aim is to make the blocks stateless, but not there yet.

### Clocked blocks

```python
clock = bd.clock(2, 'Hz')  # create a 2Hz clock
zoh = bd.ZOH(clock)  # create a ZOH block that samples on this clock
```

A clock can drive multiple clocked blocks.  The discrete state associated with a particular clock is kept within the `Clock` block.# Getting started


