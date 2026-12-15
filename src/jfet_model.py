"""JFET transfer characteristic model (N-channel, Shockley).

Units convention (public API):
- current: mA
- voltage: V
- resistance: kOhm

Internal calculations use the same practical units because mA * kOhm = V.
"""

from __future__ import annotations

from dataclasses import dataclass


class JFETModelError(ValueError):
    """Invalid parameter or operating point for this model."""


@dataclass(frozen=True)
class TransferPoint:
    vgs_v: float
    id_ma: float
    region: str  # "active" | "cutoff"


def validate_device(idss_ma: float, vp_v: float) -> None:
    if idss_ma <= 0:
        raise JFETModelError("IDSS must be > 0 mA.")
    if vp_v >= 0:
        raise JFETModelError("VP (VGS(off)) must be < 0 V for an N-channel JFET.")


def shockley_id(idss_ma: float, vp_v: float, vgs_v: float) -> TransferPoint:
    """Return drain current for given VGS using Shockley equation.

    Shockley: ID = IDSS * (1 - VGS/VP)^2 for VP <= VGS <= 0.
    For VGS <= VP: cutoff (ID = 0).
    For VGS > 0: outside this lab's model scope.
    """
    validate_device(idss_ma, vp_v)

    if vgs_v > 0:
        raise JFETModelError(
            f"VGS={vgs_v:g} V is outside scope (model defined for VGS <= 0 V)."
        )
    if vgs_v <= vp_v:
        return TransferPoint(vgs_v=vgs_v, id_ma=0.0, region="cutoff")

    ratio = 1.0 - (vgs_v / vp_v)
    id_ma = idss_ma * ratio * ratio
    # numerical guard
    if id_ma < 0:
        id_ma = 0.0
    if id_ma > idss_ma:
        id_ma = float(idss_ma)
    return TransferPoint(vgs_v=vgs_v, id_ma=id_ma, region="active")


def transfer_curve(
    idss_ma: float,
    vp_v: float,
    vgs_min_v: float,
    vgs_max_v: float,
    points: int = 41,
) -> list[TransferPoint]:
    """Generate transfer-curve sample points from vgs_min_v to vgs_max_v."""
    validate_device(idss_ma, vp_v)
    if points < 2:
        raise JFETModelError("points must be >= 2.")
    if vgs_min_v > vgs_max_v:
        raise JFETModelError("vgs_min must be <= vgs_max.")
    if vgs_max_v > 0:
        raise JFETModelError("vgs_max must be <= 0 V for this model.")

    step = (vgs_max_v - vgs_min_v) / (points - 1)
    result: list[TransferPoint] = []
    for i in range(points):
        vgs = vgs_min_v + i * step
        # clamp tiny float noise at boundaries
        if abs(vgs) < 1e-12:
            vgs = 0.0
        if abs(vgs - vp_v) < 1e-12:
            vgs = vp_v
        result.append(shockley_id(idss_ma, vp_v, vgs))
    return result
