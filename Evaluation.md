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

# The state vector

Numerical integration updates a 1D state vector.  Each stateful block is concerned with a part of the state vector:

- before the integration begins the `getstate` method of each `TransferBlock` subclass block is called to return its initial state vector.  This is typically handled by a default method in the `TransferBlock` class from the instance variable `_x0`.  The initial state for the integration is the concatenation of all these individual state vectors.

- for every evaluation the current state from the integrator is transfer to each `TransferBlock` subclass block via its `setstate` method. This method takes the required number of state elements from the left of the passed vector and returns the remainder. This is typically handled by a default method in the `TransferBlock` class and the block state is saved in the instance variable `_x`.