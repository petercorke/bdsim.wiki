WORK IN PROGRESS

The first important decision is to decide what type of block you are creating.  `bdsim` supports

- Source block, outputs but no inputs.  For example, `CONSTANT` blocks and `WAVEFORM` generator blocks
- Sink blocks, inputs but no outputs.  For example, `PRINT` blocks or `NULL` blocks.
  - Graphics blocks are a subclass of sink blocks that create graphical output at run time.  For example `SCOPE` blocks.
- Function blocks, inputs and outputs, the outputs are some function of the inputs.  For example `GAIN` blocks or `FUNCTION` blocks
- Transfer blocks, inputs and outputs, the outputs are some function of the inputs and the state variables.  For example `LTI_SISO` blocks.

You can find examples of many blocks, organised by their type in the files in the `bdsim/blocks` folder.  A good way to create a new block is to start with an existing block that is somewhat close to the new block you want to create.

Each block is represented by a class, and that class inherits from a core `bdsim` class specific to the type of block you are creating.  These classes are subclasses of:

- `SourceBlock`
- `SinkBlock`
  - `GraphicsBlock`
- `FunctionBlock`
- `TransferBlock`

which are imported by `bdsim.components`.

Block classes have camel-case names and start with a capital letter, eg. `Waveform`.  Exceptions are acronyms which are all capital letters, eg. `LTI_SISO`.
Each block class must provide a number of methods:

- `__init__` invoked when the block is created.  Invoking `bd.WAVEFORM(...)` invokes the constructor `__init__(...)` of the `Waveform` class.
- `update` 
- `deriv`

# Wrapping up

## Create an icon for `bdedit`

See the [documentation](https://github.com/petercorke/bdsim/tree/master/bdsim/blocks/Icons) in the `blocks/Icons` folder

## Create unit tests

Unit tests are important.  Have a look at the tests in the `tests` folder.  You can instantiatiate your block and use the `T_xxx` methods to evaluate its performance.

## Add docstrings

Docstrings are important for several reasons:

- let the code reader know what the block is doing
- provide hinting inside the IDE.
- provide key data structures to `bdedit` which it uses for input validation
