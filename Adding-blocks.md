The first step is to create a `Simulation` object instance

```
import bdsim

bd = bdsim.BDSim()
```
which loads blocks from a number of modules in the `bdsim/blocks` folder.

We create blocks using this object's factory methods.  For example

```
gain = bd.GAIN(4)
```

is a gain block represented by an instance of the class `Gain`

```
>>> type(gain)
<class 'bdsim.blocks.functions.Gain'>
```
which has the class hierarchy `Gain` &rarr; `FunctionBlock` &rarr; `Block`.

Blocks belong to one of four main subclasses:

# Sources

Source blocks (subclass of `SourceBlock` &rarr; `Block`) have an output, but no inputs.

| Name | Description |
|------|-------------|
| CONSTANT | A constant of any type |
| WAVEFORM | sine, square or triangle function of time |
| STEP | a step (Heaviside) function of time |
| PIECEWISE | a piecewise constant function of time |


# Sinks

Sink blocks (subclass of `SinkBlock` &rarr; `Block`) have inputs, but no outputs.

| Name | Description |
|------|-------------|
| PRINT | Print value to console |
| STOP | Stop simulation when condition is true |
| SCOPE | Plot signals as function of time |
| SCOPEXY | Plot one signal against another |
| VEHICLE | 2D animation of ground vehicle motion |
| MULTIROTORPLOT | 3D animation of multi-rotor motion |

# Functions

Function blocks (subclass of `FunctionBlock` &rarr; `Block`) have inputs and outputs and perform some linear or non-linear operation.

| Name | Description |
|------|-------------|
| GAIN | multiply input by constant, any of input or constant can be numpy arrays |
| SUM | addition and subtraction of signals |
| PROD | multiplication and division of signals |
| CLIP | limit signal values |
| FUNCTION | apply Python function to inputs |
| INTERPOLATE | 1D interpolation of data |

# Transfers

Transfer blocks  (subclass of `TransferBlock` &rarr; `Block`) have inputs and outputs and state and represent differential equations.

| Name | Description |
|------|-------------|
| INTEGRATOR | integration of input signals |
| LTI_SS | dynamic system described in state-space form |
| LTI_SISO | dynamic system described in transfer-function form |

# Robot models

Transfer blocks  (subclass of `TransferBlock` &rarr; `Block`) have inputs and outputs and state and represent differential equations.

| Name | Description |
|------|-------------|
| BICYCLE | Bicycle kinematics as for a car-like vehicle |
| UNICYCLE | Unicycle kinematics |
| DIFFSTEER | Differential-steer kinematics with wheel speed inputs |
| MULTIROTOR | Dynamics of a multi-rotor drone |

# Connections

Connection blocks (subclass of `FunctionBlock` &rarr; `Block`) manipulate vector and dict signals.

| Name | Description |
|------|-------------|
| MUX | concatenate signals into a vector signal |
| DEMUX | split a vector signal to individual signals |
| DICT | convert input signals to a dict of signals |
| ITEM | select specific item from a dict signal |

Subsystem blocks (subclass of `SubsystemBlock` &rarr; `Block`) connect a block diagram subsystem to a parent block diagram.

| Name | Description |
|------|-------------|
| INPORT | Inputs to the subsystem, like a `SourceBlock` |
| OUTPORT | Outputs from the subsystem, like a `SinkBlock` |
| SUBSYSTEM | Represents the subsystem in the parent block diagram, like a `FunctionBlock` |

The inputs to a `SUBSYSTEM` block are the outputs of that subsystem's `INPORT`, and the inputs to the subsystem's `OUTPORT` are the outputs of the `SUBSYSTEM` block.

Unlike Simulink, there is only one input or output block per subsystem, but they can have multiple inputs each.