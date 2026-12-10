"""Physical and time constants used across the pipeline (PROJECT_SPEC.md section 4).

Only true constants live here. Anything that is a choice (thresholds, seeds, paths) lives in
config/settings.yaml instead.
"""

# Time
DAYS_PER_JULIAN_YEAR = 365.25
JD_J2000 = 2451545.0
JD_J2017_5 = JD_J2000 + 17.5 * DAYS_PER_JULIAN_YEAR  # = 2457936.875, DR4 reference epoch (TCB)
NS_PER_DAY = 86400e9

# Velocities: 1 AU per Julian year in km/s (spec section 4, used for K1 in section 5.9)
AU_PER_YR_IN_KMS = 4.740470
