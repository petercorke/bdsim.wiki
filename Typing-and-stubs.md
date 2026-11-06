# Typing and stubs for block factory methods

When you write

``` python
bd = sim.blockdiagram()
gain = bd.GAIN(2)
```

there is no `GAIN` method in the source of `BlockDiagram`. Blocks are found at run time (see
[Creating a new block](Creating-a-new-block)) and each one is bound to the diagram *instance* by
`BDSim.blockdiagram()`. That is what lets a toolbox such as RTB or MVTB add blocks without bdsim
knowing about them, but it leaves static tools (Pylance, mypy, completion in an editor) with nothing
to look at: `bd.GAIN` would be reported as an unknown attribute.

The fix is a set of **typing-only stubs**: ordinary class attributes with the right signatures and
docstrings, which `BlockDiagram` inherits. They are never executed. At run time the per-instance
binding shadows them.

## The files

| File | Class | Contents |
|---|---|---|
| `src/bdsim/_blockfactory_stubs.py` | `BlockFactoryStubs` | every block shipped with bdsim (`bdsim.blocks.*`) |
| `src/bdsim/_stubs_rtb.py` | `RTBStubs` | a snapshot of the Robotics Toolbox blocks |
| `src/bdsim/_stubs_mvtb.py` | `MVTBStubs` | a snapshot of the Machine Vision Toolbox blocks |

`BlockDiagram` inherits all three (`bdsim/blockdiagram.py`). If a stub file is missing or has a
syntax error, an empty class stands in for it, so the stubs can never stop bdsim importing.

All three are **generated** by `src/bdsim/bin/stubgen.py`. Never edit them by hand.

## For a bdsim block author

After you add a block, or change a block's constructor arguments or the `:param:` lines of its
`__init__` docstring, regenerate:

``` shell
python src/bdsim/bin/stubgen.py
```

CI runs

``` shell
python -m bdsim.bin.stubgen --check
```

in the lint job. It regenerates the file in memory, and if it differs from the committed one prints a
diff and the regenerate command, and fails. This is part of the "All tests passed" gate, so a pull
request that forgets to regenerate cannot be merged.

The output is formatted with `ruff format` using the project's configuration, so the committed file is
canonical and is linted like any other source file. It is deliberately independent of the Python
version, of the operating system, and of which toolboxes are installed, since otherwise the check
would pass on one machine and fail on another. If you find a case where it is not, that is a bug in
stubgen.

## Why toolbox blocks are snapshots held in bdsim

A static type checker sees exactly one description of `BlockDiagram`, the class in bdsim. That has
three consequences:

- A toolbox cannot add methods to `BlockDiagram` from its own package. A mixin shipped by RTB would
  never be seen by the checker.
- bdsim cannot inherit from a toolbox's mixin if the toolbox might not be installed: an unresolved
  base class turns the whole of `BlockDiagram` into `Any`, which silences every error.
- A typed `__getattr__` would silence the false errors but would also accept any misspelled
  attribute (`bd.compiel()`), and gives no completion or help for toolbox blocks.

So bdsim carries a generated text snapshot of each toolbox's block signatures. There is no import or
install dependency on the toolbox: the snapshot is plain text, and the RTB-only types it needs are
imported under `TYPE_CHECKING`.

With the snapshots in place, `bd.BICYCLE()` and `bd.CAMERA()` are accepted, while `bd.compiel()` is
still an error, with a "did you mean `compile`?" hint.

## For a toolbox maintainer

A toolbox ships nothing for this. When a toolbox adds or changes a block, the snapshot in bdsim is
out of date. The consequence is mild: the new block shows as an unknown attribute in an editor until
the snapshot is refreshed, and nothing is wrong at run time.

To refresh it, install the toolbox alongside bdsim and run the command in the header of the
snapshot file, for example

``` shell
python src/bdsim/bin/stubgen.py --package roboticstoolbox --class-name RTBStubs \
    --out src/bdsim/_stubs_rtb.py
```

then open a pull request to bdsim. The header of each snapshot records the toolbox name and the
version it was generated from.

`--dist NAME` names the distribution that provides the package, for the version recorded in the
header. It is only needed when the package cannot be mapped to a distribution, which happens with
some editable installs (MVTB's, for one):

``` shell
python src/bdsim/bin/stubgen.py --package machinevisiontoolbox --class-name MVTBStubs \
    --dist machinevision-toolbox-python --out src/bdsim/_stubs_mvtb.py
```

`--check` works on a snapshot too (`--package ... --out ... --check`), but it needs the toolbox
installed, so bdsim's CI checks only bdsim's own file. Running it in the toolbox's CI, or in a
periodic job, is the way to find out that a snapshot has fallen behind.

## Adding another toolbox

1. Generate its snapshot with `stubgen --package ... --class-name ... --out src/bdsim/_stubs_<name>.py`.
2. Import it in `bdsim/blockdiagram.py` in both places (the `TYPE_CHECKING` branch and the
   `try`/`except` fallback) and add the class to the bases of `BlockDiagram`.
3. Add `src/bdsim/_stubs_<name>.py` to the generated-file entries in `.codacy.yml` if it is not
   already matched by `src/bdsim/_stubs_*.py`.
