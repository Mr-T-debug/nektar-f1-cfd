# Case 01: Two-Dimensional Incompressible Channel Flow

## 1. Objective

This was an introductory study that reproduces an existing Nektar++ incompressible channel-flow test case to develop an understanding of the spectral/hp-element framework, numerical simulation workflow, and post-processing tools. 

The numerical velocity profile is compared to the analytical solution to determine agreement and study the effects of visualization resolution. 

## 2. Numerical Method

The 2D incompressible Navier-Stokes equations are solved in the simulation:

∇ · u = 0
∂u/∂t + (u · ∇)u = -∇p + ν∇²u

The simulation makes use of:

- Solver: Nektar++ IncNavierStokesSolver
- Numerical formulation: Continuous Galerkin spectral/hp elements
- Time integration: IMEX velocity-correction scheme
- Polynomial expansion: 3 modes
- Time step: 0.001
- Number of time steps: 1000
- Kinematic viscosity: 1

The configuration is adopted from the Nektar++ 'ChannelFlow2D.xml' test case. 

## 3. Analytical Solution

The stream-wise velocity profile is:

u(y) = y(1-y)

where y is the vertical position across the channel.

The maximum velocity occurs at the channel centerline:

u_max = 0.25 at y = 0.5

The profile satisfies the no-slip conditions at y = 0 and y = 1.

## 4. Results

The simulation ran successfully using Nektar++ compiled inside an Ubuntu 24.04 Docker container on Apple Silicon. 

The numerical solution was exported using FieldConvert and visualized with ParaView 6.2. 

### Velocity Profile Validation

![Channel Flow Validation](channel_flow_validation.png)

The numerical and analytical velocity profiles show close agreement.

### Numerical Error

![Numerical Error](channel_flow_error.png)

The error is defined as:

e(y) = u_CFD(y) - u_analytical(y)

The calculated errors for the exported and sampled velocity profile are:

| Metric | Value |
|---|---|
| Sampling points | 101 |
| RMSE | 1.258089e-4 |
| Maximum absolute error | 1.731343e-4 |
| RMSE relative to maximum velocity | 0.0503% |

### Solver Error

The errors above include the export to VTU. To separate them from the error of the solver itself, the solution was also evaluated directly from the spectral/hp coefficients saved in `ChannelFlow2D.fld`, on a uniform 41 x 41 grid of points in each element, and compared with the exact solution in `ChannelFlow2D.xml`.

These values were computed afterwards from the saved field. They are not the L2 and L-infinity errors printed by the solver during the run.

| Variable | Exact solution | Maximum absolute error | RMS error |
|---|---|---|---|
| u | y(1-y) | 1.0e-15 | 1.8e-16 |
| v | 0 | 1.3e-16 | 5.6e-17 |
| p | -2ν(x-1) | 5.0e-14 | 1.3e-14 |

### Interpolation Check

ParaView interpolates linearly between the exported points. For u(y) = y(1-y), where |u''| = 2, linear interpolation over a spacing h has a maximum error of:

e_max = h²|u''|/8 = h²/4

The high-resolution export has 20 x 20 points in each element of height 0.5, so h = 0.5/19 and:

| Quantity | Value |
|---|---|
| Predicted maximum error, h²/4 | 1.7313e-4 |
| Measured maximum error | 1.7313e-4 |

The error in the sampled profile is therefore explained by the export and linear interpolation, not by the solver.

## 5. Discussion

The numerical velocity profile agrees closely with the analytical solution. 

The oscillatory error pattern is consistent with interpolation effects introduced during conversion of the high-order numerical solution to VTU format and subsequent sampling in ParaView.

Increasing the VTU output resolution from 36 to 1600 points produced a smoother representation of the velocity profile.

The reported RMSE therefore describes the exported and sampled solution, rather than the intrinsic discretization error of the Nektar++ solver.

## 6. Reproducing the Results

Run these commands from `cases/01_incompressible_tutorial`. The saved field was produced with Nektar++ 5.10.0.

1. Run the solver, which writes `ChannelFlow2D.fld`:

   ```bash
   IncNavierStokesSolver ChannelFlow2D.xml
   ```

2. Convert the result for ParaView:

   ```bash
   FieldConvert ChannelFlow2D.xml ChannelFlow2D.fld ChannelFlow2D.vtu
   FieldConvert --output-points 20 ChannelFlow2D.xml ChannelFlow2D.fld ChannelFlow2D_highres.vtu
   ```

   *To be confirmed:* the original FieldConvert options were not recorded. The value 20 is inferred from the 20 x 20 points per element in the saved file.

3. In ParaView, open `ChannelFlow2D_highres.vtu`, sample 101 points along x = 0.5 from y = 0 to y = 1, and save them as `channel_velocity_profile.csv`.

   *To be confirmed:* this step is inferred from the coordinates in the saved CSV file, probably using the Plot Over Line filter.

4. Check the profile and regenerate the figures:

   ```bash
   python3 -m pip install -r ../../requirements.txt
   python3 validate_channel_flow.py
   ```

   The script exits with a non-zero status if the maximum absolute error is above 2.0e-4. This is just above the predicted interpolation error of 1.73e-4.

## 7. Software

- Nektar++: Incompressible Navier–Stokes solver
- Docker: Ubuntu 24.04 development environment
- ParaView 6.2: Flow visualization and data extraction
- Python: NumPy, Pandas and Matplotlib

## 8. Future Work

The next stage will investigate the influence of polynomial resolution and progress to more complex incompressible flow simulations, including flow around a circular cylinder. I am excited to continue expanding my knowledge and skills in CFD using Nektar++