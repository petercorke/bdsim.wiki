WORK IN PROGRESS

# Runtimes

To support various operating modes of `bdsim` such as numerical simulation or real-time control, the concept of a "run time" has been introduced.  For instance, in a desktop simulation environment the run-time has to deal with command line options, dynamic block loading and Matplotlib display graphics.  For a real-time environment it must deal with threads and clocks.

Currently there are two runtimes

```
import bdsim

sim = bdsim.BDSim()
```
which returns a `BDSim` instance.

```
import bdsim

rt = bdsim.BDRealTime()
```
which returns a `BDRealTime ` instance.

A block diagram is created by the `block diagram` factory method of any runtime

```
bd = sim.blockdiagram()
```

or

```
bd = rt.blockdiagram()
```
which in either case returns an instance of a `BlockDiagram` object. This object contains a list of blocks, a list of wires, various derived data structures, and methods to evaluate the block diagram which in turn requires evaluation of various block methods.

The `BlockDiagram` object is meant to be independent of the operating environment which is why it does not have a run method. Rather
than write

```
bd.run()
```

we write

```
sim.run(bd)
```

It would also be possible to express this as

```
bd.run(sim)
```





