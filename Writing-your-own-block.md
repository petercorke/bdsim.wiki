Blocks are defined by modules in the `bdsim/blocks` folder.
Each block is a subclass of

The initializer method  `__init__` of any class defined in this module with an `@block` decorator becomes a method of the `Simulation` object.
The method name is derived from the class name: leading underscores are stripped and the name is capitalized.  Any docstring for the class `__init__` function becomes a 
docstring of the `Simulation` object method.
All this is done in initialization of the `Simulation` instance.

The class defining the block must subclass one of:

- `Source`, output is a constant or function of time
- `Sink`, input only
- `Function`, output is a direct function of input
- `Transfer`, output is a function of state self.x (no pass through)

These classes all subclass `Block`.

Every class must provide several methods:
    
- `__init__` mandatory to handle block specific parameter arguments.  Additional common block parameters are handled by the superclasses.
- reset, 
- output, to compute the output value as a function of self.inputs which is 
  a dict indexed by input number
- deriv, for Transfer subclass only, return the state derivative vector
- check, to validate parameter settings

During block diagram network evaluation the `setinputs` method is called everytime an input value becomes available.  These values are kept in a list, ordered by input port number.

Optional block parameters, common to all blocks are:

- `name` the block name
- `onames` a tuple of names for output ports, can be `mathtext` format
- `inames` a tuple of names for input ports, can be `mathtext` format
- `snames`a tuple of names for states, can be `mathtext` format
- `pos` the position of the block in a graphical representation