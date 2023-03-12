PID control is very common in many applications.  While conceptually simple it poses some challenges for simulation using `bdsim`.

The controller in transfer function form is

$$
\frac{Y(s)}{U(s)} = P + Ds + \frac{I}{s}
$$

where $P$, $D$ and $I$ are the proportional, derivative and integral gain terms respectively, and $s$ is the Laplace operator.

As written, this has has a _feed through_ term, the output depends directly on the input if $P \ne 0$. No `bdsim` transfer function block can have feed through, so the PID controller _cannot_ be implemented by a single transfer function block. We could express it as three blocks whose outputs are added by a summing junction, something like

```
pid_sum = bd.SUM("+++)
pid_deriv = bd.DERIV()  # hypothetical derivative block
pid_integrator = bd.INTEGRATOR()

bd.connect(U, pid_sum[0], pid_deriv[0], pid_integrator[0])
bd.connect(pid_deriv[0], pid_sum[1])
bd.connect(pid_integrator[0], pid_sum[2])
```

The derivative block also poses a challenge, and the `DERIV` block used above is hypothetical -- it does exist (yet).  The required transfer function $Ds$ is not [_proper_ or non-causal](https://en.wikipedia.org/wiki/Proper_transfer_function) since the order of the numerator exceeds that of the denominator.  A common way to get around this is to add a first-order smoothing filter and
write instead 

$$
\frac{Ds}{\alpha s + 1}
$$

where the filter pole is set above the dominant poles of the plant.  The first-order filter serves a useful purpose of smoothing the derivative which is typically a noise-enhancing operation.  However this transfer function cannot be implemented in `bdsim` because it has direct feed through.  We can see that by rewriting the transfer function

$$
\frac{Ds}{\alpha s + 1} = 1 + \frac{(D - \alpha)s - 1}{\alpha s + 1}
$$

We could implement the second term as an LTI SISO transfer function, and incorporate the $1$ into the proportional term.
Alternatively we could rewrite the transfer function of the derivative term 

$$
\frac{Y(s)}{U(s)} = \frac{Ds}{\alpha s + 1}
$$

as

$$
Y = \frac{1}{\alpha} \left( D u - \frac{Y}{s} \right)
$$

which we can embody as a simple block diagram

<img width="400" alt="derviv-block-diagram" src="https://user-images.githubusercontent.com/11801682/224519416-a19c2a8b-f55e-4967-a5f3-36447ca828ea.png">

which is sometimes known as a complementary filter.  This cannot be implemented in a single block, but it could be implemented as part of a block diagram or as a subsystem.  This way we sidestep the issue of non-proper transfer functions.

Things to do:

* implement a derivative function as a subsystem.  It would be nice if this could be done with a block-like class that subclasses `SubSystemBlock`, this needs investigating and possibly code changes.
* implement a PID controller as a subsystem. Same comments as above.
* allow `bdsim` to support transfer functions with feed through (hard)