# 00 Setup

This note records the software used on an Apple Silicon Mac, and how to run it.

## What each tool does

| Tool | Version | What it is for |
|---|---|---|
| Nektar++ | 5.11.0 | Solves the fluid flow equations |
| ParaView | 6.2.1 | Shows the results as pictures |
| Homebrew | 7.0.22 | Installs the other tools |
| Apple Clang | 21.0.0 | Compiler: turns the Nektar++ source code into a program |
| CMake | 4.5.2 | Prepares the Nektar++ build |
| GCC (with Fortran) | 16.2.0 | Extra compilers |
| Open MPI | 5.0.11 | Lets a simulation use several processor cores |
| Boost, FFTW, Scotch | 1.92.0, 3.3.11, 7.0.18 | Libraries that Nektar++ uses |
| Python | 3.9.6 | Checks results and draws graphs |

## How Nektar++ was installed

1. Install the tools:

   ```bash
   brew install git gh cmake gcc open-mpi boost fftw scotch
   brew install --cask paraview
   ```

2. Download the 5.11.0 source code:

   ```bash
   mkdir -p ~/Software/nektar
   cd ~/Software/nektar
   git clone --depth 1 --branch v5.11.0 https://gitlab.nektar.info/nektar/nektar.git src
   ```

3. Prepare the build. "Release" makes the program run fast:

   ```bash
   cmake -S src -B build \
     -DCMAKE_BUILD_TYPE=Release \
     -DCMAKE_INSTALL_PREFIX="$PWD/install" \
     -DCMAKE_PREFIX_PATH=/opt/homebrew \
     -DTHIRDPARTY_USE_SSL=ON \
     -DNEKTAR_USE_MPI=ON -DNEKTAR_USE_FFTW=ON -DNEKTAR_USE_SCOTCH=ON \
     -DNEKTAR_BUILD_DEMOS=OFF -DNEKTAR_BUILD_UNIT_TESTS=OFF
   ```

   The original build also switched off solvers that these cases do not need, such as the compressible flow solver.

4. Build and install it, using 6 cores:

   ```bash
   cmake --build build --target install -j6
   ```

5. Run the bundled tests:

   ```bash
   cd build
   ctest -j4
   ```

   In the original build, 531 of 532 tests passed first time. The remaining test needs 12 processes and the computer has 10 cores. It passed when more processes than cores were allowed.

## Starting a session

Tell the Terminal where to find Nektar++. This is needed once in each new window:

```bash
export PATH="$HOME/Software/nektar/install/bin:$PATH"
```

## The basic workflow

1. **Solve:** `IncNavierStokesSolver case.xml` reads the case file and writes the result to `case.fld`.
2. **Convert:** `FieldConvert case.xml case.fld case.vtu` turns the result into a file ParaView can open.
3. **Look:** open the `.vtu` file in ParaView, click Apply, and colour it by `u`.
4. **Check:** compare the result with something known, such as an exact answer or published data.
