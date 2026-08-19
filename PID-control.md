## PID background

PID control is very common in many applications.  While conceptually simple it poses some challenges for simulation using `bdsim`.

The controller in transfer function form is

$$
\frac{Y(s)}{U(s)} = P + Ds + \frac{I}{s}
$$

where $P$, $D$ and $I$ are the proportional, derivative and integral gain terms respectively, and $s$ is the Laplace operator.

## PID implementation issues

As written, this has has a _feed through_ term, the output depends directly on the input if $P \ne 0$.

The second (derivative) term also poses a challenge.  The required transfer function $Ds$ is not [_proper_](https://en.wikipedia.org/wiki/Proper_transfer_function) (also called non-causal) since the order of the numerator exceeds that of the denominator.  A common way to get around this is to add a first-order smoothing filter and
write instead 

$$
\frac{Ds}{s/\alpha  + 1}
$$

where the filter pole ($s=-\alpha$) is set above the dominant poles of the plant.  The first-order filter serves a useful purpose of smoothing the derivative which is typically a noise-enhancing operation.  However this transfer function cannot be implemented in `bdsim` because it also has direct feed through.  We can see that by rewriting the transfer function

$$
\frac{Ds}{s/\alpha  + 1} = 1 + \frac{(D - 1/\alpha)s - 1}{s/\alpha + 1}
$$

Alternatively we could rewrite the transfer function of the derivative term 

$$
\frac{Y(s)}{U(s)} = \frac{Ds}{s / \alpha  + 1}
$$

as

$$
Y(s) = \alpha \left( D U(s) - \frac{Y(s)}{s} \right)
$$

which we can implement as a simple block diagram

<img width="400" alt="Screenshot 2023-03-13 at 8 44 52 am" src="https://user-images.githubusercontent.com/11801682/224578472-331d82bb-dc46-48d0-b19f-9613d20c86bb.png">

which is known as a complementary filter.  This way we sidestep the issue of non-proper transfer functions. The `DERIV` block is a subsystem that implements this small block diagram.

We can implement the third (integral) term as an `LTI SISO` transfer function.

**The requirement for "no feedthrough" is a consequence of the way `bdsim` integrates the system dynamics.  Without this requirement we would have algebraic loops which would need iteration to resolve at every time step.**

## Implementing the PID controller as a subsystem

Since no `bdsim` transfer function block can have feed through, we have to express the PID controller as three blocks whose outputs are added by a summing junction, something like
```
pid_proportional = bd.GAIN()      # proportional block
pid_deriv = bd.DERIV()            # derivative block
pid_integrator = bd.INTEGRATOR()  # integrator block
pid_sum = bd.SUM("+++")           # sum of all three blocks

bd.connect(U, pid_proportional[0], pid_deriv[0], pid_integrator[0])
bd.connect(pid_proportional[0], pid_sum[0])
bd.connect(pid_deriv[0], pid_sum[1])
bd.connect(pid_integrator[0], pid_sum[2])
```
noting that the `DERIV` block is itself a subsystem.

The `PID` block implements this scheme and supports a number of options such as:

* a reduced controller that leaves out some blocks for the PI or PD cases
* bounds on the integrator state (`I_limit`)

The sampled-time counterpart, `PID_S`, additionally supports an integral band (`I_band`) — the
integrator is only enabled when the error magnitude is below a threshold — which the continuous `PID`
block used above doesn't have.

See `examples/pid.py` for an example that uses the `PID` block.