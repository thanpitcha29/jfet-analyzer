"""Self-bias DC operating-point solver for N-channel JFET.

Circuit (self-bias):
- Gate grounded through RG -> VG ~ 0 V (IG ~ 0)
- Source resistor RS to ground -> VS = ID * RS
- Therefore VGS = VG - VS = -ID * RS
- Drain resistor RD from VDD -> VDS = VDD - ID * (RD + RS)

Units (public API): mA, V, kOhm (mA*kOhm = V).
"""

from __future__ import annotations

from dataclasses import dataclass
import math

from jfet_model import JFETModelError, shockley_id, validate_device


@dataclass(frozen=True)
class QPoint:
    idq_ma: float
    vgsq_v: float
    vds_v: float
    vp_v: float
    vdd_v: float
    rd_kohm: float
    rs_kohm: float
    status: str
    message: str


def _saturation_ok(vds_v: float, vgs_v: float, vp_v: float) -> bool:
    # N-channel JFET saturation (Shockley-valid region): VDS >= VGS - VP
    return vds_v >= (vgs_v - vp_v) - 1e-9


def solve_self_bias(
    vdd_v: float,
    rd_kohm: float,
    rs_kohm: float,
    idss_ma: float,
    vp_v: float,
) -> QPoint:
    """Solve self-bias Q-point.

    Returns QPoint with status:
    - "saturation"    : valid Shockley operating point
    - "cutoff"        : no conduction
    - "model-warning" : mathematically solved but outside saturation assumption
    """
    validate_device(idss_ma, vp_v)
    if vdd_v <= 0:
        raise JFETModelError("VDD must be > 0 V.")
    if rd_kohm < 0 or rs_kohm <= 0:
        raise JFETModelError("RD must be >= 0 kOhm and RS must be > 0 kOhm.")

    # Shockley: ID = IDSS*(1 - VGS/VP)^2, and self-bias gives VGS = -ID*RS.
    # With VP negative (N-channel): let x = ID/IDSS in [0,1], a = RS*IDSS/|VP| >= 0.
    # Then VGS/VP = a*x and Shockley becomes x = (1 - a*x)^2.
    # For the valid root (0 <= a*x <= 1): sqrt(x) = 1 - a*x => a*x + sqrt(x) - 1 = 0.
    # Let y=sqrt(x): a*y^2 + y - 1 = 0 => y = (-1 + sqrt(1 + 4*a)) / (2*a).
    a = (rs_kohm * idss_ma) / abs(vp_v)
    if a == 0:
        # RS == 0 degenerates to VGS=0 => ID=IDSS (not a self-bias network)
        sqrt_x = 1.0
    else:
        sqrt_x = (-1.0 + math.sqrt(1.0 + 4.0 * a)) / (2.0 * a)
    x = sqrt_x * sqrt_x

    idq_ma = idss_ma * x
    vgsq_v = -idq_ma * rs_kohm

    # Clamp to physical device range
    if vgsq_v < vp_v:
        # Should not happen for valid self-bias, but guard numerics.
        vgsq_v = vp_v
        idq_ma = 0.0
    if idq_ma < 0:
        idq_ma = 0.0

    # Keep consistency with Shockley at solved VGS (numerical reconciliation)
    point = shockley_id(idss_ma, vp_v, max(vgsq_v, vp_v))
    if point.region == "cutoff":
        idq_ma = 0.0
        vgsq_v = -idq_ma * rs_kohm

    vds_v = vdd_v - idq_ma * (rd_kohm + rs_kohm)

    if idq_ma <= 1e-12:
        return QPoint(
            idq_ma=0.0,
            vgsq_v=0.0,
            vds_v=vdd_v,
            vp_v=vp_v,
            vdd_v=vdd_v,
            rd_kohm=rd_kohm,
            rs_kohm=rs_kohm,
            status="cutoff",
            message="Device at cutoff (IDQ ~ 0 mA).",
        )

    if vds_v < 0:
        return QPoint(
            idq_ma=idq_ma,
            vgsq_v=vgsq_v,
            vds_v=vds_v,
            vp_v=vp_v,
            vdd_v=vdd_v,
            rd_kohm=rd_kohm,
            rs_kohm=rs_kohm,
            status="model-warning",
            message="VDS is negative; check VDD/RD/RS values (not a valid DC operating point).",
        )

    if _saturation_ok(vds_v, vgsq_v, vp_v):
        return QPoint(
            idq_ma=idq_ma,
            vgsq_v=vgsq_v,
            vds_v=vds_v,
            vp_v=vp_v,
            vdd_v=vdd_v,
            rd_kohm=rd_kohm,
            rs_kohm=rs_kohm,
            status="saturation",
            message="Q-point is in saturation (Shockley model applicable).",
        )

    return QPoint(
        idq_ma=idq_ma,
        vgsq_v=vgsq_v,
        vds_v=vds_v,
        vp_v=vp_v,
        vdd_v=vdd_v,
        rd_kohm=rd_kohm,
        rs_kohm=rs_kohm,
        status="model-warning",
        message=(
            "Solved point violates saturation condition VDS >= VGS - VP; "
            "Shockley result may not be physically reliable."
        ),
    )
