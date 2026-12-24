# ==========================================================
# Nektar++ CFD Project
# Case 01: Incompressible Channel Flow
#
# Objective:
# Compare the numerical velocity profile against the
# analytical solution for fully developed channel flow.
#
# Exits with status 1 if the maximum absolute error is
# above MAX_ERROR_TOLERANCE. Use --show to open the figures.
# ==========================================================

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Files are read from and saved next to this script
CASE_DIR = Path(__file__).resolve().parent

# Linear interpolation of the exported points (h = 0.5/19) gives a
# maximum error of h^2/4 = 1.73e-4, so allow slightly more than that
MAX_ERROR_TOLERANCE = 2.0e-4

SHOW_FIGURES = "--show" in sys.argv[1:]


# ----------------------------------------------------------
# 1. Import numerical results
# ----------------------------------------------------------

data = pd.read_csv(CASE_DIR / "channel_velocity_profile.csv")

# Extract the vertical coordinates and horizontal velocity
y = data["Points:1"].to_numpy()
u_numerical = data["u"].to_numpy()


# ----------------------------------------------------------
# 2. Calculate analytical solution
# ----------------------------------------------------------

# Fully developed channel flow:
# u(y) = y(1-y)

u_analytical = y * (1 - y)


# ----------------------------------------------------------
# 3. Calculate numerical errors
# ----------------------------------------------------------

error = u_numerical - u_analytical

RMSE = np.sqrt(np.mean(error**2))
max_error = np.max(np.abs(error))

print("======================================")
print("NEKTAR++ CHANNEL FLOW VALIDATION")
print("======================================")
print(f"Number of sampling points: {len(y)}")
print(f"RMSE: {RMSE:.6e}")
print(f"Maximum absolute error: {max_error:.6e}")


# ----------------------------------------------------------
# 4. Plot numerical vs analytical solution
# ----------------------------------------------------------

plt.figure(figsize=(8, 5))

plt.plot(
    u_numerical,
    y,
    label="Nektar++ CFD",
    linewidth=2
)

plt.plot(
    u_analytical,
    y,
    "--",
    label="Analytical solution",
    linewidth=2
)

plt.xlabel("Streamwise velocity, u")
plt.ylabel("Vertical position, y")
plt.title("Incompressible Channel Flow: CFD Validation")

plt.legend()
plt.grid(True)
plt.tight_layout()

# Save figure
plt.savefig(CASE_DIR / "channel_flow_validation.png", dpi=300)



# ----------------------------------------------------------
# 5. Plot numerical error
# ----------------------------------------------------------

plt.figure(figsize=(8, 5))

plt.plot(y, error, linewidth=2)

plt.xlabel("Vertical position, y")
plt.ylabel("Numerical error")
plt.title("Channel Flow: Numerical Error")

plt.grid(True)
plt.tight_layout()

plt.savefig(CASE_DIR / "channel_flow_error.png", dpi=300)

if SHOW_FIGURES:
    plt.show()


# ----------------------------------------------------------
# 6. Check the error against the tolerance
# ----------------------------------------------------------

# Written this way round so that a NaN error also fails
if not max_error <= MAX_ERROR_TOLERANCE:
    print(f"FAIL: maximum error is above {MAX_ERROR_TOLERANCE:.1e}")
    sys.exit(1)

print(f"PASS: maximum error is within {MAX_ERROR_TOLERANCE:.1e}")
