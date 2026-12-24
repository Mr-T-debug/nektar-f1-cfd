# 01 Channel Flow

Case files: [`cases/01_incompressible_tutorial`](../cases/01_incompressible_tutorial)

## The short version

We simulated fluid flowing between two flat walls. This flow has a known exact answer, so we can check whether the simulation is right. It is: the largest error in the solver's velocity is about 0.0000000000000007.

## What are we simulating?

Picture a wide, flat gap between two walls, with fluid moving from left to right.

- Fluid touching a wall sticks to it, so its speed there is zero. This is the **no-slip condition**.
- Fluid in the middle is furthest from the walls, so it moves fastest.

The speed therefore makes a smooth curve across the gap: zero, up to a peak, and back to zero. The exact curve is:

u = y(1 - y)

| Symbol | Meaning |
|---|---|
| u | Speed of the fluid from left to right |
| y | Height across the gap: 0 at the bottom wall, 1 at the top wall |

Try it: at y = 0, u = 0. At y = 0.5, u = 0.5 x 0.5 = 0.25, which is the peak. At y = 1, u = 0 again.

## What does the solver do?

The solver applies two rules everywhere in the fluid. Together they are the **incompressible Navier-Stokes equations**.

**1. Fluid is not created or destroyed.** What flows into any small region must flow out again.

∇ · u = 0

**2. Newton's second law for a fluid.** Fluid speeds up or slows down because of pressure and friction.

∂u/∂t + (u · ∇)u = -∇p + ν∇²u

| Symbol | Meaning |
|---|---|
| **u** (in these two equations) | Velocity, including its direction |
| t | Time |
| p | Pressure, divided by the density of the fluid |
| ν ("nu") | Kinematic viscosity: how strongly the fluid resists being sheared |
| ∇ ("del") | How quickly something changes from place to place |
| ∂u/∂t | How quickly the velocity changes with time at one place |

The solver starts with still fluid and moves forward in 1,000 small time steps of 0.001. By the end the flow has settled and no longer changes.

## Elements and modes

A computer cannot store the speed at every one of the infinitely many points in the fluid, so we simplify.

- **Elements** are the tiles we cut the fluid into. This case has 4: two across and two up.
- **Modes** are the simple shapes the solver can add together inside each tile. More modes allow more complicated curves.

| Modes in each direction | What the solver can draw in each tile |
|---|---|
| 2 | Straight lines |
| 3 | Straight lines and simple curves (parabolas) |
| 4 | More complicated curves |

It is like tracing a curve. With 2 modes you only have a ruler. With 3 modes you also have a tool that draws parabolas.

## Why 3 modes work and 2 do not

The exact answer, u = y(1 - y) = y - y², contains y². That makes it a **parabola**.

- **3 modes:** the solver can draw a parabola, so it can match the answer exactly.
- **2 modes:** the solver only has straight lines. With two tiles across the gap it gets two straight lines, which cannot follow the curve.

![Two modes give two straight lines. Three modes follow the exact curve.](figures/modes_2_vs_3.png)

| Modes | Largest error in u | Compared with the peak speed of 0.25 |
|---|---|---|
| 2 | 0.066 | About 26% |
| 3 | 6.7e-16 | Practically zero |

`6.7e-16` means 6.7 with the decimal point moved 16 places to the left. Computers store about 16 significant digits, so tiny rounding errors of this size are always left over. This is called **machine precision**. The exact leftover changes slightly from run to run.

There are two ways to improve a simulation:

- use more, smaller elements (**h-refinement**)
- use more modes in each element (**p-refinement**)

Nektar++ can do both, which is why its method is called **spectral/hp**.

## Why is the error bigger in ParaView?

The velocity profile taken from ParaView has a largest error of about 0.00017. That is small, but far larger than the solver's own error.

The solver knows the whole curve. When we export the result, we save only a set of points, and ParaView joins them with straight lines. Those short lines cut slightly inside the curve.

For this curve, the largest gap between the curve and a straight line is h²/4, where h is the distance between saved points. Here h = 0.5/19 = 0.0263, so h²/4 = 0.000173. That matches the error we measured.

**Lesson:** always ask whether an error comes from the solver or from the way the result was processed afterwards.

## How to run it

Set up the Terminal as described in [00 Setup](00-setup.md). Work on a copy, so the saved results are not overwritten. From the main folder of this repository:

```bash
cp -r cases/01_incompressible_tutorial ~/channel-flow-practice
cd ~/channel-flow-practice
IncNavierStokesSolver ChannelFlow2D.xml
```

Near the end, the solver prints lines such as `L inf error (variable u)`. This is the largest error in u.

Then convert the result and open `ChannelFlow2D_highres.vtu` in ParaView:

```bash
FieldConvert -f --output-points 20 ChannelFlow2D.xml ChannelFlow2D.fld ChannelFlow2D_highres.vtu
```

To see the straight lines for yourself, open `ChannelFlow2D.xml` in a text editor, change `NUMMODES="3"` to `NUMMODES="2"`, and run both commands again.

## Why does this matter for a Formula 1 car?

Air flowing over a front wing has no simple exact answer, so nobody can check that simulation directly. Engineers first test their method on simple flows like this one, then on harder flows with measured data. That builds confidence before they trust it on a wing.

## Check your understanding

1. Where is the fluid fastest, and why?
2. Why can 2 modes not match the exact answer?
3. If each tile were cut in half, so that there were more and shorter straight lines, would the 2-mode answer get better or worse?

## Glossary

| Word | Meaning |
|---|---|
| Boundary condition | What we tell the solver about the edges, such as zero speed at a wall |
| Element | One tile of the mesh |
| Export | Saving the result in a format another program can open |
| Incompressible | The density of the fluid does not change |
| L inf error | The largest error found anywhere |
| L2 error | An overall error that takes the whole flow into account |
| Machine precision | The tiny rounding error left because computers store a limited number of digits |
| Mesh | All the elements together |
| Mode | One of the simple shapes added together inside an element |
| Parabola | The curve you get from an equation containing y² |
| Time step | The small jump forward in time between calculations |
| Validation | Checking that the simulation matches the real world |
| Verification | Checking that the equations are solved correctly. Comparing with an exact answer, as we do here, is verification |
| Viscosity | How strongly a fluid resists being sheared. Honey has a high viscosity |
