A wire in a block diagram can carry **any Python object**: a float, a NumPy array, a list, a string, an `SE3`.
`bdsim` does not ask you to declare these types.  Instead, when the diagram is compiled it runs every block once
and records what flowed along each wire.  That record is a *signature*.  This page describes what a signature is,
how it is found, what it is used for, and what it means for the blocks you write.

# The life of a run

| Phase | When | What happens |
| ----- | ---- | ------------ |
| compile | `bd.compile()` | wiring is checked, the [execution plan](Evaluation) is built, every block is evaluated once at `t = 0` in plan order, and the signature of every wire is recorded |
| `reset` | start of each run | each block restores its own initial internal state |
| `configure` | start of each run, after `reset` | each block may read the signatures of its ports and prepare, for example by allocating buffers |
| `start` | start of each run, after `configure` | each block acquires resources and registers with the simulation |
| evaluate | every time the integrator needs the system | blocks are evaluated in plan order and, unless switched off, [checked](#run-time-checks) |
| `done` | end of the run | cleanup |

Signatures are therefore available to `configure`, and to everything after it, but **not** to `__init__`, because
nothing has been run yet.

# Signatures

A `Signature` (in `bdsim.signature`) is the *type* of the value, plus its `shape` and `dtype` **only if it is an `ndarray`**.

| Value | Signature | `str()` |
| ----- | --------- | ------- |
| `3` | `int` | `int` |
| `2.5` | `float` | `float` |
| `np.float64(2.5)` | `numpy.float64` | `float64` |
| `True` | `bool` | `bool` |
| `[1, 2, 3]` | `list` (no length) | `list` |
| `"hello"` | `str` | `str` |
| `SE3()` | `SE3` | `SE3` |
| `np.zeros((2, 3))` | `ndarray`, shape `(2, 3)`, dtype `float64` | `ndarray(2, 3) float64` |

A Python scalar has no shape, a list has no shape that matters to the signature, and nothing assumes a signal is numeric.

Every block has two read-only lists, one entry per port:

``` python
block.insig     # signatures of the input ports
block.outsig    # signatures of the output ports
```

An entry is `None` while the wire is **unknown**: before the diagram has been compiled, or if it was compiled with
`bd.compile(evaluate=False)`, which skips the trial evaluation.  `None` is different from `Signature(NoneType)`, which is
a wire that carries the Python value `None`.

There is one record per wire.  The input port of a block is bound to the slot of the output port that drives it, so
`consumer.insig[i]` and `producer.outsig[j]` are the same object and cannot disagree.  Sink blocks, which have no
outputs, get their `insig` the same way.

The summary report shows them:

``` python
bd.report_summary()
```

``` text
┌──────────────┬────┬────┬────────────┬────────┬──────────────┬─────────────────────┐
│    block     │ nc │ nd │    type    │ inport │    source    │     source type     │
├──────────────┼────┼────┼────────────┼────────┼──────────────┼─────────────────────┤
│ constant.0   │ 0  │ 0  │ constant   │        │              │                     │
├──────────────┼────┼────┼────────────┼────────┼──────────────┼─────────────────────┤
│ gain.0       │ 0  │ 0  │ gain       │ 0      │ constant.0   │ ndarray(3,) float64 │
├──────────────┼────┼────┼────────────┼────────┼──────────────┼─────────────────────┤
│ integrator.0 │ 3  │ 0  │ integrator │ 0      │ gain.0       │ ndarray(3,) float64 │
└──────────────┴────┴────┴────────────┴────────┴──────────────┴─────────────────────┘
```

and so does the type column of the wire table in `bd.report_lists()`.  A wire that was not observed shows `?`.

## One-element vectors are scalars

A 1-D array with one element is presented as a scalar.  This is done **once**, when a block's outputs are published, so
a block can return its natural result:

| Block returns | Appears on the wire as |
| ------------- | ---------------------- |
| `np.array([2.5])` | `np.float64(2.5)` |
| `np.array([3])` | `np.int64(3)` |
| `np.array([[2.5]])` | unchanged, a `(1, 1)` matrix stays a matrix |
| `[2.5]`, `(2.5,)` | unchanged, only an `ndarray` is affected |

A single-state integrator therefore has a scalar output, and a block never has to handle both `(1,)` and scalar.

# Where the types come from

## Observed

For every block except the sources, the signature is simply what the block produced when it was evaluated at compile
time, with its real inputs.  Nothing is declared and nothing is guessed.  The block runs in plan order, so by the time it
runs its inputs are real values produced by its parents.

This has one consequence worth knowing: the signature is what the wire carried at `t = 0`.  If a block's output type can
change later, the [run-time check](#run-time-checks) catches it.

## Sources check their parameters

A source that emits one of several values would put different types on its wire at different times unless it is
careful, so `Step`, `Piecewise` and `Ramp` check their values when they are **created**, where the error points at the
line in your script.  (Lists of numbers have already become arrays by then, see below.)  The rules, applied in this order:

| Values | Result |
| ------ | ------ |
| all `ndarray` | shape and dtype must match, otherwise `ValueError`.  No promotion between arrays |
| an `ndarray` with anything else | `TypeError` |
| `bool` with `bool` | accepted |
| `bool` with a non-bool | `TypeError`, because `True` is also the integer `1` and the intent is unclear |
| numbers (including NumPy scalars) | promoted to a common type by Python's numeric tower, the type of their sum |
| anything else | must be exactly the same type: two strings, two objects of one class |

``` python
Step(off=0, on=1)          # ints, unchanged
Step(off=0, on=1.0)        # becomes off=0.0, on=1.0
Step(off=[0], on=[1])      # two lists of numbers: converted to arrays first, then accepted
Step(off=[0], on=[1], asarray=False)   # two lists, emitted as lists
Step(off="zero", on="one") # two strings, accepted
Step(off=0, on=[1])        # TypeError: int and list
Step(off=0, on=True)       # TypeError: bool cannot be mixed with a number
Step(off=np.zeros(2), on=np.ones(3))   # ValueError: shapes differ
```

`Ramp(off=0)` also makes `off` a float, since its output `off + slope*(t - T)` is one.

## Lists of numbers become arrays

The blocks that emit a value you typed, `CONSTANT`, `STEP` and `PIECEWISE`, convert a list or tuple of numbers to an
`ndarray` **by default**, because a list is almost never what is wanted: arithmetic on a list is not vector
arithmetic (`[1, 2] * 2` is `[1, 2, 1, 2]`).  The array has the dtype NumPy chooses, **`int64` if all the elements are
integers and `float64` if any is a float**.  This is done before the checks above.

``` python
CONSTANT([1, 2, 3])                    # int64 array
CONSTANT([1, 2.5])                     # float64 array
CONSTANT([[1, 2], [3, 4]])             # 2-D int64 array
CONSTANT(np.float32([1, 2, 3]))        # float32 array: pass an array to choose another dtype
CONSTANT([1, 2, 3], asarray=False)     # the list [1, 2, 3], unchanged
```

Only a sequence whose elements are all numbers (or bools, or lists and arrays of them) is converted.  A list of strings, a
list of objects such as `SE3`, a ragged list and an empty list are emitted as given.  `Ramp`'s `off` and `slope` are
always converted.

# Run-time checks

Unless switched off, every evaluation checks the output of every block as it is produced.  All the checks are in one
place, `BlockDiagram.evaluate()` and its companions, and one switch controls them all.

| Check | What stops the run |
| ----- | ------------------ |
| output form | the block did not return a list, or the list is not one value per output port |
| finite | a `float` or `complex` value, or an array of them, contains NaN or Inf.  Ints, bools and other objects are not examined |
| signature drift | the value no longer has the signature recorded at compile time |
| derivative shape | `deriv` did not return a 1-D `ndarray` with one element per continuous state |
| next state | `next` did not return an `ndarray` |

A failure names the block and the time, and shows the inputs:

``` text
[flaky block: flaky.output] at t=1.000000
  AssertionError: output 0 changed signature: was ndarray(3,) float64, now ndarray(4,) float64
Input[0] = [0. 0. 0.]
```

``` text
[flaky block: flaky.output] at t=1.000000
  AssertionError: output 0 contains NaN or Inf
Input[0] = 1.0
```

Signatures are compared by **kind**:

| Recorded | Now seen | Result |
| -------- | -------- | ------ |
| `float` | `numpy.float64` | same, a Python and a NumPy scalar of one kind agree |
| `int` | `numpy.int32` | same |
| `int` | `float` | **different** |
| `bool` | `int` | **different** |
| `ndarray(3,) float64` | `ndarray(3,) float64` | same |
| `ndarray(3,) float64` | `ndarray(4,) float64`, or dtype `int64` | **different** |
| `list` | `tuple`, or an `ndarray` | **different** |

An output whose signature is unknown, because the diagram was compiled with `evaluate=False`, is not compared.

## Switching the checks off

The checks cost a little time on every evaluation, mostly the NaN test on array-valued wires.  To skip them:

``` shell
% ./eg1.py --no-check
```

or

``` python
sim = bdsim.BDSim(check=False)
sim.run(bd, 5, check=False)     # per run; overrides the option
```

`run(checkfinite=...)` is deprecated and means `check`.  See [Runtime options](Runtime-options).

# Writing a block

* **Do not look for shapes in `__init__`.**  Nothing has run.  Read `self.insig` / `self.outsig` in `configure()`.
* **`configure()` for anything sized by the signals**, for example a buffer with one entry per element of the input.  It
  runs once per run, after `reset()` and before `start()`.  The signatures can be `None` if the diagram was compiled with
  `evaluate=False`, so do not assume they are there.
* **`reset()` for state you keep in Python**, such as a random number generator or a mode flag.  It runs once per run
  and must put the block back as it was at construction, so that a second run starts exactly like the first and nothing
  that the compile-time trial evaluation did is left over.
* **Return one type from `output()`.**  An output that is sometimes an `int` and sometimes a `float` stops the run, with
  the run-time check on.  If a source holds several values, make them one type with `bdsim.signature.unify` in
  `__init__`:

``` python
from bdsim.signature import unify

class Level(SourceBlock):
    nin = 0
    nout = 1

    def __init__(self, low=0, high=1, **blockargs):
        super().__init__(**blockargs)
        self.low, self.high = unify(low, high, names=("low", "high"))
```

* **A `FUNCTION` lambda that can return different types** is not checked in advance.  It is caught by the drift check the
  first time the type changes, so write `0.0` and not `0` if the other branch returns a float.

# Not yet

The signature is observed, not declared.  A block cannot yet declare its output type ahead of time, so a diagram
cannot be analysed without being evaluated once, and a type that appears only after `t = 0` is found when it appears.
Declared signatures are a possible later addition for static consumers such as code generation.

Related pages: [Compiling](Compiling), [Evaluation](Evaluation), [Block methods and attributes](Block-methods-and-attributes),
[Creating a new block](Creating-a-new-block), [Runtime options](Runtime-options).
