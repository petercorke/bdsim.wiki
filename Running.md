
# Standalone Python script

```
#!/usr/bin/env python3

import bdsim
 .
 .
bd.run(10)
```

The `run` line runs the simulation for the specified amount of time.  Graphics behaviour is controlled by command line switches:

|  Switch |  Behaviour |
|---------|------------|
| --nographics, -g      | disable graphics, simulation runs quickly, returns numerical result only |
| --animation, -a      | enable animation, simulation runs more slowly |

If there is no animation then the graphs do not appear until `run` returns.

If animation is enabled the figures will show and animate.

In the example above, the graphics will display when `run` exits, then the program will finish and the graphics windows will be deleted.  This may happen so fast you won't see them at all.

The second line blocks until either the figures are all closed, or a SIGINT is received.  Without this the program "falls of the end" and the graphics are not seen.

If you add a delay or some blocking input call, the interactive features of the graphics windows will not work because the window event loop is not active. To call this event loop use

```
bd.done(block=True)
```

after `run` has completed.  This call blocks until all the windows are dismissed.  Alternatively you can write

```
bd.run(10, block=True)
```

which will display the graphics and not return until all the windows are dismissed.

# Python code within your script

Pretty much the same as above.  The ``BlockDiagram`` constructor does access the command line arguments by defaults.  If you use these for your own purposes, in particular use these same flags for your own purpose, then you can set some arguments to the constructor

|  Argument   | Behaviour |
|-------------|-----------|
| sysargs     | process command line arguments (default True) |
| graphics    | enable graphics, simulation runs quickly, returns numerical result only (default True) |
| animation   | enable animation, simulation runs more slowly (default False) |
# Jupyter