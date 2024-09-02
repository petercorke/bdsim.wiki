# The TODO list of doom

* [bdsim project board](https://github.com/petercorke/bdsim/projects/1)

some of these don't make sense now...

# Related work

## related to `bdsim`

These packages share some of the design aims of `bdsim`:

* [PathSim](https://github.com/milanofthe/pathsim) A Time-Domain System Simulation Framework for Python
* [PyFlow](https://wonderworks-software.github.io/PyFlow)
* [BMSpy](https://pythonhosted.org/bms)
* [PySim](https://pypi.org/project/pysim)
* [SimuPy](https://simupy.readthedocs.io)
* [PyLinX](https://github.com/PyLinX-Project/PyLinX)
* [SimPy](https://realpython.com/simpy-simulating-with-python)

## related to `bdedit`

* [https://hackernoon.com/my-top-13-javascript-diagram-libraries-g2a53z6u](https://hackernoon.com/my-top-13-javascript-diagram-libraries-g2a53z6u)
* [https://app.diagrams.net/?ref=hackernoon.com](https://app.diagrams.net/?ref=hackernoon.com)
* [xcos](https://www.scilab.org/software/xcos)

PyQt5 has some licence issues, and PySide6 has been suggested as an alternative.  Quite some work to make the change, but we would get the benefit of upgrading to "Qt6".

An alternative is to move to a full JS-based editor like [GoJS](https://gojs.net/latest/samples/dynamicPorts.html).

# Future work

## Hardware 

Create i/o block that allow BDsim on something like a Raspberry Pi to control physical hardware.  For example a wrapper on [Pigpio](https://github.com/vash3d/pigpio_encoder) and other i/o libraries.

Firmata or Telemetrix allow an Arduino to act as an i/o server over WiFi or USB comms.

## Vision

Create blocks that wrap OpenCV functions to acquire images and process them with a set of useful algorithmic blocks. 

## Numerical integration

Numerical integration is at the very heart of `bdsim` which essentially turns a block diagram into a first-order differential equation which is integrated over time.
Currently using a very [standard integrator from SciPy](https://docs.scipy.org/doc/scipy/tutorial/integrate.html) which is being used for continuous and hybrid systems.  There is a rudimentary event system built on top of this, but it would be better to consider any of the following:

* survey of what's out there [here](http://www.stochasticlifestyle.com/comparison-differential-equation-solver-suites-matlab-r-julia-python-c-fortran/)
* a [SciPy integrator that supports event functions]
(https://docs.scipy.org/doc/scipy/reference/generated/scipy.integrate.solve_ivp.html#scipy.integrate.solve_ivp).
* Event functions are described in [Combined continuous/discrete system simulation by use of digital computers](https://www.research-collection.ethz.ch/handle/20.500.11850/137383), F.E.Cellier, ETH Thesis, 1979. DOI: [10.3929/ethz-a-000258490](https://doi.org/10.3929/ethz-a-000258490)
* [DifferentialEquation.jl](https://docs.sciml.ai/DiffEqDocs/stable) written in Julia which is callable from Python, see [diffeqpy](https://github.com/SciML/diffeqpy) and details of [event callbacks](https://diffeq.sciml.ai/stable/features/callback_functions/#callbacks)
* [CVODE](https://computing.llnl.gov/projects/sundials/cvode) from the Sundials package via the [FMPy](https://github.com/CATIA-Systems/FMPy)
* Port [`odedc`](https://help.scilab.org/docs/2023.1.0/en_US/odedc.html) from Scilab.

A good test of event functions would be to replicate the [dynamics of a bouncing ball](https://au.mathworks.com/help/simulink/slref/simulation-of-a-bouncing-ball.html).
