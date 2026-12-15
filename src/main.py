"""CLI entry point for JFET analyzer (Lab 05).

Examples:
  python src/main.py transfer --idss 10 --vp -4 --vgs-min -4 --vgs-max 0 --points 41 --out outputs/transfer.png
  python src/main.py self-bias --vdd 16 --rd 2 --rs 1 --idss 10 --vp -4
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

# Allow running as: python src/main.py ...
SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from jfet_model import JFETModelError, transfer_curve
from self_bias import solve_self_bias


def cmd_transfer(args: argparse.Namespace) -> int:
    points = transfer_curve(args.idss, args.vp, args.vgs_min, args.vgs_max, args.points)

    print("VGS (V)\tID (mA)\tregion")
    for p in points:
        print(f"{p.vgs_v: .4f}\t{p.id_ma: .6f}\t{p.region}")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    try:
        import matplotlib.pyplot as plt
    except Exception as exc:  # pragma: no cover
        print(f"[warning] matplotlib not available, skipped plot: {exc}")
        return 0

    xs = [p.vgs_v for p in points]
    ys = [p.id_ma for p in points]
    plt.figure(figsize=(7, 4.5))
    plt.plot(xs, ys, marker="o", linewidth=1.5, markersize=3)
    plt.title("N-channel JFET Transfer Characteristic (Shockley)")
    plt.xlabel("VGS (V)")
    plt.ylabel("ID (mA)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(out, dpi=150)
    plt.close()
    print(f"Saved plot: {out}")
    return 0


def cmd_self_bias(args: argparse.Namespace) -> int:
    q = solve_self_bias(args.vdd, args.rd, args.rs, args.idss, args.vp)
    print("Self-bias Q-point (N-channel JFET)")
    print(f"VDD  = {q.vdd_v:g} V")
    print(f"RD   = {q.rd_kohm:g} kOhm")
    print(f"RS   = {q.rs_kohm:g} kOhm")
    print(f"IDSS = {args.idss:g} mA")
    print(f"VP   = {q.vp_v:g} V")
    print("---")
    print(f"IDQ  = {q.idq_ma:.6f} mA")
    print(f"VGSQ = {q.vgsq_v:.6f} V")
    print(f"VDS  = {q.vds_v:.6f} V")
    print(f"Status: {q.status}")
    print(f"Note: {q.message}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="N-channel JFET analyzer (DC)")
    sub = parser.add_subparsers(dest="command", required=True)

    t = sub.add_parser("transfer", help="Compute/plot transfer characteristic")
    t.add_argument("--idss", type=float, required=True, help="IDSS in mA")
    t.add_argument("--vp", type=float, required=True, help="VP (VGS(off)) in V, negative for N-channel")
    t.add_argument("--vgs-min", type=float, required=True, help="Minimum VGS in V")
    t.add_argument("--vgs-max", type=float, required=True, help="Maximum VGS in V (<= 0)")
    t.add_argument("--points", type=int, default=41, help="Number of sample points")
    t.add_argument("--out", default="outputs/transfer.png", help="Output plot path")
    t.set_defaults(func=cmd_transfer)

    b = sub.add_parser("self-bias", help="Solve self-bias Q-point")
    b.add_argument("--vdd", type=float, required=True, help="VDD in V")
    b.add_argument("--rd", type=float, required=True, help="RD in kOhm")
    b.add_argument("--rs", type=float, required=True, help="RS in kOhm")
    b.add_argument("--idss", type=float, required=True, help="IDSS in mA")
    b.add_argument("--vp", type=float, required=True, help="VP (VGS(off)) in V, negative")
    b.set_defaults(func=cmd_self_bias)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except JFETModelError as exc:
        print(f"Input/model error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
