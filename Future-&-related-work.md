# Related work

The following packages share some design aims of bdsim

* [PyFlow](https://wonderworks-software.github.io/PyFlow)
* [BMSpy](https://pythonhosted.org/bms)
* [PySim](https://pypi.org/project/pysim)
* [SimuPy](https://simupy.readthedocs.io)
* [PyLinX](https://github.com/PyLinX-Project/PyLinX)
* [SimPy](https://realpython.com/simpy-simulating-with-python)


# Future work

## Hardware 

Create i/o block that allow BDsim on something like a Raspberry Pi to control physical hardware.  For example a wrapper on [Pigpio](https://github.com/vash3d/pigpio_encoder) and other i/o libraries.

## Vision

Create blocks that wrap OpenCV functions to acquire images and process them with a set of useful algorithmic blocks. 

## Integration

Currently there is only support for continuous time systems.  If discrete time capability is added then we need to handle hybrid continuous-discrete time systems which is beyond the capability of integrators in SciPy.  Options include:

* survey of what's out there [here](http://www.stochasticlifestyle.com/comparison-differential-equation-solver-suites-matlab-r-julia-python-c-fortran/)
* [DifferentialEquation.jl] which is callable from Python, see [diffeqpy](https://github.com/SciML/diffeqpy) and details of [event callbacks](https://diffeq.sciml.ai/stable/features/callback_functions/#callbacks)
* [CVODE](https://computing.llnl.gov/projects/sundials/cvode) from the Sundials package via the [FMPy](https://github.com/CATIA-Systems/FMPy)
* port [`odedc`](https://help.scilab.org/docs/6.1.0/en_US/odedc.html) from SciLab.

## Graphical editor

Create a graphical editor or layout tool

There are some interesting JS editor packages here [https://hackernoon.com/my-top-13-javascript-diagram-libraries-g2a53z6u](https://hackernoon.com/my-top-13-javascript-diagram-libraries-g2a53z6u), not sure how easy to connect them to Python, but  that coupling could be very loose.  In particular have a look at [https://app.diagrams.net/?ref=hackernoon.com](https://app.diagrams.net/?ref=hackernoon.com), I edited a circuit diagram very easily, moved resistors around, wires were nicely layed out horizontal and vertical segments.  Also [xcos](https://www.scilab.org/software/xcos).