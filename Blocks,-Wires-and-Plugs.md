![plugs and wires](https://github.com/petercorke/bdsim/raw/main/docs/figs/ENIAC.jpg)

_ENIAC (1946) being programmed with plugs and wires by Betty Jennings and Frances Bilas.  (credit U.S. Army Research Laboratory)_


# Blocks, Wires and Plugs


The key elements in `bdsim` are blocks, plugs and wires.  They are metaphors for physical plug-board wiring as shown below.

![plugs and wires](https://github.com/petercorke/bdsim/raw/main/docs/figs/plugs_and_wires.svg)

The top wire has a single 'conductor'. The bottom wire is a bundle with two 'conductors', it actually gets turned into two single 
conductor wires.
                    

## Blocks

Blocks are created by factory methods of a `BlockDiagram` object, for example

```
bike = bd.BICYCLE(x0=[5, 2, 0])
```

represents a dynamic model of a vehicle with bicycle kinematics.
`bike` an instance of a `Bicycle` class which is a subclass of `ContinuousBlock` (a stateful block, in this case describing continuous-time dynamics) which is a subclass of `Block`. (Older code may reference `TransferBlock` — that's now a deprecated alias *for* `ContinuousBlock`, not a separate class in between.)

This particular block has two input ports and one output port — its output is a single 3-element array `(x, y, θ)`, not three separate ports. Blocks have many attributes but key ones are:

- `blockclass` either `'sink'`, `'source'`, `'function'`, `'continuous'`, `'sampled'`, `'subsystem'` or `'graphics'`
- `type` the block type, eg. `'bicycle'` or `'constant'`
- `nin` number of input ports, would be 0 for a source
- `nout` number of output ports, would be 0 for a sink
- `nstates` number of states, 0 for everything except a `ContinuousBlock` or `SampledBlock` subclass
- `name` the name optionally assigned by the user
- `bd` a reference to the `Simulation` instance in which this block was instantiated

There's no public `x`/state attribute — a stateful block's state lives in internal, underscore-prefixed
attributes (`_x0` for the initial state, `_x_view` for the live value during a run) that aren't meant for
direct external access; see [Evaluation](Evaluation) for how state is actually threaded through during a run.

## Plugs

`bike[1]` is an instance of a `Plug` object which represents a block and a specific port.  It is neither an input or output port, that depends on the context and is determined later.  The `Plug` has attributes:

- `block` the block it refers to
- `port` the port on the block
- `type` has the values `'start'`, `'end'` or `None` (not yet determined), 

## Wires
A wire connects two plugs, or a wire has a plug on each end. Wires don't directly reference blocks, it is always via a plug.
A reference like `bike` is actually turned into the plug `block[0]` when it used in a wiring expression, and whether it is a start or end plug depends on the context.

A wire has attributes:

- `start` the plug that connects to an output, the _start_ of the wire
- `end` the plug that connects to an input, the _end_ of the wire

# Data structures

When blocks are added to the diagram they are added to the diagram's `blocklist`. This happens implicitly with a command like `bd.GAIN(1)`.

![plugs and wires](https://github.com/petercorke/bdsim/raw/main/docs/figs/wiring0.svg)

If we wish to create a wire between two ports, for exampl

![plugs and wires](https://github.com/petercorke/bdsim/raw/main/docs/figs/wiring1.svg)

then we use the method `bd.connect(block1[0], block2[2])` which:

* creates two `Plug` instances, a start `Plug` and an end `Plug` as described above,
* creates a `Wire` instance that refers to the start and end plugs
* adds the `Wire` instance to the diagram's `wirelist`.

![plugs and wires](https://github.com/petercorke/bdsim/raw/main/docs/figs/wiring2.svg)

The resulting `BlockDiagram` instance simply contains a list of blocks, and a list of wires.  Wires refer to blocks, but blocks don't know which wires refer to them.

The `compile()` step uses the wires to build the run-time data structures:

* creates the block's `_inport_wires` list, indexed by input port id, which references the input wire (only one input wire per port)
* creates the block's `_outport_wires` list, indexed by output port id, is a list of references to the output wires from that port (there can be multiple wires driven by an output port)
* creates a `PortValueSlot` instance which holds the actual wire value, it is written by the source block, and read by the destination block. 
* creates the block's  `_inport_slots` list, indexed by input port id, which references the `PortValueSlot` instance and is used to find the value at that input port
* creates the block's  `_outport_slots`,  indexed by output port id, which references the `PortValueSlot` instance to which the block's port value is written
* the `_parents` list, indexed by input port id, which references the start `Plug` of the wire driving this input port.  It's a way to determine the source of the signal to a block's input port.

![plugs and wires](https://github.com/petercorke/bdsim/raw/main/docs/figs/wiring3.svg)
