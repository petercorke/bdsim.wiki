This example is given in `examples/subsys.py`.  We will build the example incrementally

```
#!/usr/bin/env python3

import bdsim
```

is the standard boilerplate for import the `bdsim` package.

Next, we define our subsystem. It is a block diagram created in the conventional way

```
# create simple subsystem as a blockdiagram
ss = sim.blockdiagram(name="subsystem1")

f = ss.FUNCTION(lambda x: x**2)
sum = ss.SUM("++")
const = ss.CONSTANT(1)
inp = ss.INPORT(1)
outp = ss.OUTPORT(1)

ss.connect(inp, f)
ss.connect(f, sum[0])
ss.connect(const, sum[1])
ss.connect(sum, outp)
```

The only thing different so far is that there are `INPORT` and `OUTPORT` blocks.  These are the interface between this block diagram and the block diagram that encloses (or contains) it. 

```
# create main system as a blockdiagram
bd = sim.blockdiagram()

const = bd.WAVEFORM("sine", 1, "Hz")
scope = bd.SCOPE()
sub = bd.SUBSYSTEM(ss, name="subsys") # instantiate the subsystem

bd.connect(const, sub)
bd.connect(sub, scope)
```

```
bd.compile(verbose=False)

sim.report(bd))
sim.run(bd, T=5)  # , watch=[demand, sum])  # simulate for 5s
```