Blocks are dynamically loaded from several locations.  They are always loaded from:

- `src/bdsim/blocks` holds the standard block set

Other blocks are looked for along the path given by the environment variable `BDSIMPATH` which is a colon-separated list of folders.

If `BDSim(... toolboxes=True)`, which is the default, it will add these folders to the path
their block libraries:

- `roboticstoolbox/blocks` holds robot-specific blocks
- `machinevisiontoolbox/blocks` holds machine-vision specific blocks

For each folder on the path, all Python files are parsed for blocks, excluding those whose name starts with an underscore (eg. `_helpers.py`).

The list of dynamically loaded blocks can be seen by


``` python
sim.blocks()
```

``` text
89  blocks loaded
bdsim.blocks.connections................: ITEM DICT MUX DEMUX INDEX SUBSYSTEM INPORT OUTPORT 
bdsim.blocks.continuous.................: INTEGRATOR LTI_SS LTI_SISO DERIV2 DERIV PID 
bdsim.blocks.displays...................: SCOPE SCOPEXY SCOPEXY1 ANIMATION 
bdsim.blocks.functions..................: SUM PROD GAIN POW CLIP FUNCTION INTERPOLATE 
bdsim.blocks.linalg.....................: INVERSE TRANSPOSE NORM FLATTEN SLICE2 SLICE1 DET COND 
bdsim.blocks.sampled....................: ZOH INTEGRATOR_S DERIV_S LTI_SS_S LTI_SISO_S PID_S DINTEGRATOR 
bdsim.blocks.sinks......................: PRINT STOP EVENT NULL WATCH 
bdsim.blocks.sources....................: CONSTANT TIME WAVEFORM PIECEWISE STEP RAMP 
bdsim.blocks.spatial....................: POSE_POSTMUL POSE_PREMUL TRANSFORM_VECTOR POSE_INVERSE POSEINTEGRATOR 
........................................: DPOSEINTEGRATOR 
roboticstoolbox.blocks.arm..............: FKINE IKINE JACOBIAN ARMPLOT JTRAJ CTRAJ CIRCLEPATH TRAPEZOIDAL TRAJ IDYN 
........................................: GRAVLOAD_X INERTIA INERTIA_X FDYN FDYN_X 
roboticstoolbox.blocks.mobile...........: BICYCLE UNICYCLE DIFFSTEER VEHICLEPLOT 
roboticstoolbox.blocks.spatial..........: TR2DELTA DELTA2TR POINT2TR TR2T 
roboticstoolbox.blocks.uav..............: MULTIROTOR MULTIROTORMIXER MULTIROTORPLOT 
machinevisiontoolbox.blocks.camera......: CAMERA VISJAC_P ESTPOSE_P IMAGEPLANE 
```

This is from `main` — the hardware I/O blocks (`bdsim.blocks.io`: `ANALOGIN`, `ANALOGOUT`, `DIGITALIN`,
`DIGITALOUT`, `PWMOUT`, `TELEMETRY`) live on the unmerged `feat/realtime` branch, see
[Real-time overview](Real-time-overview).