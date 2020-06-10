The compilation phase is essentially checking the integrity of the block diagram and 
setting it up for simulation.

# Naming
As blocks and wires are created they are added to lists with the `Simulation` object.
In this phase we assign consecutive integers (starting at zero) to all the blocks,
and to all the wires.  This is the `.id` attribute of those objects.  This is used to
create the default names of blocks and wires which can be overriden by supplying a
`name=` argument to the block or wire constructor.

# Error checking
The inputs and outputs of every block are checked.

* unconnected outputs result in a warning
* unnconnected inputs result in an error since it will never be possible to evaluate the outputs of the block
* an input connected to more than one output is an error

Port values are checked against the number of input and output ports for a block and will generate an error if out of bounds.

# Cycles
A block diagram is a directed graph that may contain cycles.  Cycles cannot include leaf nodes (`Sink` or `Source` subclasses).  A cycle is only problematic if it comprises only `Function` subclass blocks since it is not possible to evaluate the values on the wires without iteration.  A stateful block (`Transfer` subclass) which is proper, ie. has no direct "pass through" will break this kind of problematic cycle.

`bdsim` does not attempt iteration.  It uses depth-first search from each `Function` subclass block to identify problematic cycles and raises an error.
