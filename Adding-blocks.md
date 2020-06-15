Given a `Simulation` object instance

```
import bdsim

bd = bdsim.Simulation()
```
which loads blocks from a number of modules in the `bdsim/blocks` folder.

We create blocks using this object's factory methods.  For example

```
>>> gain = bd.GAIN(4)
>>> type(gain)
<class 'bdsim.blocks.functions.Gain'>
```

returns a block of class `Gain` which has the class hierarchy `Block` &larr; `Function` &larr; `Gain`.

Blocks belong to one of four main subclasses:

# Sources

Source blocks (`Block` &larr; `Source`) have an output, but no inputs.

| Name | Description |
|------|-------------|
| CONSTANT | A constant of any type |
| WAVEFORM | sine, square or triangle function of time |
| STEP | a step (Heaviside) function of time |
| PIECEWISE | a piecewise constant function of time |


# Sinks

Sink blocks (`Block` &larr; `Sink`) have inputs, but no outputs.

| Name | Description |
|------|-------------|
| STOP | Stop simulation when condition is true |
| SCOPE | Plot signals as function of time |
| SCOPEXY | Plot one signal against another |
| VEHICLE | 2D animation of vehicle motion |

# Functions

Function blocks  (`Block` &larr; `Function`) have inputs and outputs and perform some linear or non-linear operation.

| Name | Description |
|------|-------------|
| GAIN | multiply input by constant, any of input or constant can be numpy arrays |
| SUM | addition and subtraction of signals |
| PROD | multiplication and division of signals |
| CLIP | limit signal values |
| MUX | concatenate signals into a vector signal |
| FUNCTION | apply Python function to inputs |
| INTERPOLATE | 1D interpolation of data |

# Transfers

Transfer blocks  (`Block` &larr; `Transfer`) have inputs and outputs and state and represent differential equations.

| Name | Description |
|------|-------------|
| INTEGRATOR | integration of input signals |
| LTI_SS | dynamic system described in state-space form |
| LTI_SISO | dynamic system described in transfer-function form |
| BICYCLE | Bicycle kinematics as for a car-like vehicle |
| UNICYCLE | Unicycle kinematics as for a differential-steer vehicle |

