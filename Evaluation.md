# Integration

By default the scipy Runge-Kutta 45 algorithm is used.  This is a variable step
integrator which evaluates the state derivative multiple times.
Each derivative calculation requires evaluating the entire network.

# Computing values across the diagram

To compute the state derivative we need to determine the values at the inputs to the stateful blocks. At the beginning of each evaluation cycle the only values that we know are:

- the outputs of the `Source` blocks such as constants or waveform generators
- the outputs of the stateful `Transfer` blocks which are a function of their state

For every block with known output values, for every port, we propagate the port output along every connected wire to a block input which we set using the destination block's `setinput(port, value)` method.  If the destingation block reports that all its inputs are satisfied, then its output can now be computed so we recurse and propagate to all inputs connected to this block.

The order of block execution is not directly controllable but is not important, since the execution represents a single point in time.
