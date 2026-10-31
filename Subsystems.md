This example is given in `examples/subsys.py`.  We will build the example incrementally

```
#!/usr/bin/env python3

import bdsim

sim = bdsim.BDSim()
```

is the standard boilerplate for using the `bdsim` package.

Next, we define our subsystem. It is a block diagram created in the conventional way

```
# create simple subsystem as a blockdiagram
ss = sim.blockdiagram(name="subsystem1")

squarer = ss.FUNCTION(lambda x: x**2)
sum = ss.SUM("++")
inp = ss.INPORT(2)
outp = ss.OUTPORT(1)

ss.connect(inp[0], squarer)
ss.connect(squarer, sum[0])
ss.connect(inp[1], sum[1])
ss.connect(sum, outp)
```

The only thing different so far is that there are `INPORT` and `OUTPORT` blocks.  These are the interface between this block diagram and the block diagram that encloses (or contains) it. 

`INPORT(2)` specifies that this subsystem has two inputs, from the outside it looks like a 2-input block. Within the subsystem, the _outputs_ of this block are the signals fed to the subsystem's _input_ ports from the enclosing block diagram.

`OUTPORT(1)` specifies that this subsystem has one output, from the outside it looks like a 1-output block. Within the subsystem, the _inputs_ of this block are the signals from the subsystem's _output_ ports that are used in the enclosing block diagram.

```
# create main system as a blockdiagram
main = sim.blockdiagram()

x = main.WAVEFORM("sine", 1, "Hz")
const = main.CONSTANT(1)
scope = main.SCOPE()
subsys = main.SUBSYSTEM(ss, name="squarer")  # instantiate the subsystem

main.connect(x, subsys[0])
main.connect(const, subsys[1])
main.connect(subsys, scope)
```

The wiring connects the waveform generator and the constant to inputs 0 and 1 respectively of the subsystem.  The single output of the subsystem is wired to the scope.

The compilation step effectively _inserts_ the subsystem into the top-level block diagram

```
main.compile(verbose=False)
sim.report(main)
```

The report shows the resulting system.  The subsystem has been _inlined_ and we now have a _flat wirelist_

```
┌────────────────────┬────┬────┬──────────┬────────┬────────────────────┬─────────────┐
│       block        │ nc │ nd │   type   │ inport │       source       │ source type │
├────────────────────┼────┼────┼──────────┼────────┼────────────────────┼─────────────┤
│ constant.0         │ 0  │ 0  │ constant │        │                    │             │
├────────────────────┼────┼────┼──────────┼────────┼────────────────────┼─────────────┤
│ scope.0            │ 0  │ 0  │ scope    │ 0      │ squarer/sum.0      │ float       │
├────────────────────┼────┼────┼──────────┼────────┼────────────────────┼─────────────┤
│ squarer/function.0 │ 0  │ 0  │ function │ 0      │ waveform.0         │ float       │
├────────────────────┼────┼────┼──────────┼────────┼────────────────────┼─────────────┤
│ squarer/sum.0      │ 0  │ 0  │ sum      │ 0      │ squarer/function.0 │ float       │
│                    │    │    │          │ 1      │ constant.0         │ int         │
├────────────────────┼────┼────┼──────────┼────────┼────────────────────┼─────────────┤
│ waveform.0@        │ 0  │ 0  │ waveform │        │                    │             │
└────────────────────┴────┴────┴──────────┴────────┴────────────────────┴─────────────┘

Note: @ = event source
```

(`nc`/`nd` are the block's continuous/discrete state counts.)

The `INPORT` and `OUTPORT` blocks are not in the flat network.  They were only the interface between the subsystem and its parent, and compiling replaces them with wires: `squarer/function.0` is wired directly to `waveform.0`, and `scope.0` directly to `squarer/sum.0`.  (Keeping them as blocks that copy their inputs to their outputs once confused the loop detector and the scheduler, since a block with several inputs and outputs looks as if every output depends on every input.)

The subsystem block itself is no longer in the network either, but it is still there to be found by name, `main["squarer"]`, and it records where its signals come from.  `bd.report_subsystems()` lists them:

```
sim.report(main, type="subsystems")
```

```
┌────────────┬─────┬──────────────────┬───────┐
│    port    │     │      source      │ type  │
├────────────┼─────┼──────────────────┼───────┤
│ squarer[0] │ in  │ waveform.0[0]    │ float │
│ squarer[1] │ in  │ constant.0[0]    │ int   │
│ squarer[0] │ out │ squarer/sum.0[0] │ float │
└────────────┴─────┴──────────────────┴───────┘
```

The *source* of an input is the block outside that drives it, and the source of an output is the block inside that generates it.  A subsystem enclosed by another is listed in the same way, with its full name.  The same two lists are available in code as `subsys.inports` and `subsys.outports`, each a list of plugs.

To see the signal at the output of a subsystem, or of a subsystem nested inside it, watch it like the output of any other block

```
out = sim.run(main, T=5, watch=[subsys])        # the subsystem's output 0
out = sim.run(main, T=5, watch=["squarer[0]"])  # the same, by name
```

and we could just as easily _watch_ any signal inside the subsystem, for example `squarer/function.0`.

The blocks within the subsystem have names like Unix paths, they are prefixed by the subsystem's name.  A block in `subsystem1` which was enclosed by `subsystem2` would have a name like `subsystem2/subsystem1/block`.

We could instantiate the subsystem multiple times, but for each instantiation the subsystem must have a unique name, since `bdsim` requires that all blocks have unique names.  Here we forced the subsystem's name to
be `squarer` but if had left that out, the first instantiation would have been named `subsystem.0`, the next one `subsystem.1` and so on.  If a block within the subsystem had a user-assigned name then the different subsystem prefixes would ensure that each instance of that block would have a unique name.  `examples/subsys.py` does exactly this — it instantiates the same subsystem twice, unnamed, each driving its own scope.

Finally, we can run the system in the usual manner

```
out = sim.run(main, T=5)  # simulate for 5s
```
See [Simulation results](Simulation-results) for what's in `out`.