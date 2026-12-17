`bdsim` installs three command line tools for working with models and blocks.

| Tool | What it does |
| ---- | ------------ |
| [`bdrun`](#bdrun) | load and run a [`.bd` file](.bd-files) |
| [`bdlint`](#bdlint) | check a `.bd` file, and optionally fix it |
| [`blocklint`](#blocklint) | check the block classes in the block library |

Each one describes all of its options with `--help`.

> `bdlint` and `blocklint` are new, and are not yet in a released version of `bdsim`.

# bdrun

`bdrun` loads a `.bd` file, compiles the diagram and runs it.

```sh
bdrun model.bd
bdrun model.bd --no-graphics --simtime 5
bdrun model.bd --list          # show the blocks and wires, don't run
```

| Option | Effect |
| ------ | ------ |
| `-l`, `--list` | show the blocks and wires of the diagram, then exit |
| `-v`, `--verbose` | report more while loading |
| `--safe-eval` | refuse to load a file containing any `=expression` parameter |
| `--force-eval` | evaluate `=expression` parameters without the warning |
| `--trace-eval` | print each `=expression` as it is evaluated |

All other options are the usual `bdsim` [runtime options](Runtime-options).

`bdrun` does not run a model's [main script](main-block), so a parameter that
refers to a variable defined there cannot be loaded this way: `bdrun` stops with an error
naming the variable and the block. Run the main script instead.

# bdlint

`bdlint` checks `.bd` files and reports each problem with its file, line and column.

```sh
bdlint model.bd             # check
bdlint --diff model.bd      # show what --fix would change, write nothing
bdlint --fix model.bd       # make those changes
bdlint --load model.bd      # also load and compile the diagram
```

It looks for:

* unknown and deprecated blocks
* unknown or repeated parameters, and values a block will not accept
* wrong numbers of inputs and outputs
* wires that are dangling, reversed or duplicated, and unconnected ports
* a main block whose script is missing or misspelled

`--fix` changes only what has one right answer, such as a deprecated block name, the
case of a parameter or file name, or a wire with a loose end. The rest of the file is left
exactly as it was.

The check evaluates nothing from the file, so it cannot judge a value given by an
`=expression` or by a variable of the main script. `--load` can: it runs the script
named by the main block as far as that script's call of `bdload`, then compiles the
diagram. A script that never calls `bdload` is not run.

> **`--load` runs code**, so use it only on files you trust.

The exit status is 0 if there are no errors, 1 if errors remain, and 2 for bad usage or a
file that cannot be read.

# blocklint

`blocklint` checks block classes: those of `bdsim`, of installed toolboxes, and of
folders named by `BDSIMPATH` (see [Block path](Block-path)). It is for people
[writing blocks](Creating-a-new-block).

```sh
blocklint                   # every block
blocklint GAIN SUM          # some blocks
blocklint sinks             # a module, or a package such as roboticstoolbox
blocklint --portnames       # also warn about ports with no names
```

It looks for:

* methods that the block's class does not allow, or needs and does not have, `start`,
  `reset` and the like that do not call the parent's, and method names that look misspelt
* docstrings: a `:param:` for every argument and none for others, and `:blockname:`,
  `:inputs:`, `:outputs:` and `:states:` that agree with the block
* [the number of ports](#ports), and the port table that documents them
* port counts and port names (class variables `inlabels` and `outlabels`)
* constructor arguments not registered with `add_param` (see [Block parameters](Block-parameters))
* missing icons
* modules that cannot be loaded, and classes hidden from the block library

## Ports

`blocklint` checks that each block's class docstring has a port table, a `list-table` headed
*Port type*, *Port number*, *Types*, *Description*, and that the number of ports is the same
in all three places it is given: the class variables `nin` and `nout`, the docstring fields
`:inputs:` and `:outputs:`, and the rows of that table.

| Ports | `nin` | `:inputs:` | Port numbers in the table |
| ----- | ----- | ---------- | ------------------------- |
| always the same | `2` | `2` | a row for each: `0`, `1` |
| optional | `-1` | `1 or 2` (or `0 or 1`) | a row for each port there can be |
| any number | `-1` | `N` | one row, `i` |

Outputs follow the same rule. [Creating a new block](Creating-a-new-block) has an example table.

Where it can, it also creates each block and runs it for one step, using stand-ins for
arguments that have no default, such as a clock, a robot or a camera. A block that cannot
be created or run is listed as *not tested*, with the reason.

> **`blocklint` runs the block's code**, so use it only on blocks you trust.

Where a finding is deliberate, say so with a comment on the line it is reported at,
naming the code shown in brackets after the message:

```python
def __init__(
    self,
    shape: str = "car",  # blocklint: ignore[parameter]
    **blockargs,
):
```

A `parameter` finding is reported at the argument, others at the `class` or `def` line.
Several codes are separated by commas.

The exit status is 0 if there are no errors, 1 if there are, and 2 if a name matched
nothing.
