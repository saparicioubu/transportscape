"""Publication-quality matplotlib chart: viscosity vs. temperature (Arrhenius
extrapolation) over 273-373 K for a matched known system, with the real 298.15 K
reference point marked -- reused pattern from EcoScape/EutectiScape (matplotlib ->
PNG bytes, converted to base64 by app.py).
"""
from __future__ import annotations

import io

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from backend import transport as tp


def _fig_to_png_bytes(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    return buf.getvalue()


def plot_viscosity_vs_temperature(
    system_label: str, eta_ref_cp: float, ea_kj_mol: float, t_query_k: float,
) -> bytes:
    fig, ax = plt.subplots(figsize=(6.5, 4.5), facecolor="white")

    t_range = [273 + i * (373 - 273) / 99 for i in range(100)]
    eta_range = [tp.arrhenius_viscosity(eta_ref_cp, ea_kj_mol, tp.T_REF_K, t) for t in t_range]

    ax.plot(t_range, eta_range, color="#5b8cff", linewidth=2, label="Arrhenius extrapolation")
    ax.scatter([tp.T_REF_K], [eta_ref_cp], color="#35d0ba", zorder=5, s=60,
               label=f"Real reference point (298.15 K, {eta_ref_cp:g} cP)")
    if abs(t_query_k - tp.T_REF_K) > 0.5:
        eta_query = tp.arrhenius_viscosity(eta_ref_cp, ea_kj_mol, tp.T_REF_K, t_query_k)
        ax.scatter([t_query_k], [eta_query], color="#f5a623", zorder=5, s=60,
                   label=f"Requested T ({t_query_k:.1f} K, {eta_query:.1f} cP)")

    ax.set_yscale("log")
    ax.set_xlabel("Temperature (K)", fontsize=10)
    ax.set_ylabel("Viscosity (cP, log scale)", fontsize=10)
    ax.set_title(f"{system_label} — Arrhenius viscosity extrapolation", fontsize=11)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8, loc="upper right")

    fig.tight_layout()
    return _fig_to_png_bytes(fig)
