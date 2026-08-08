"""Real, directly measured DES-MIXTURE-level transport-property data (not
component-level), for direct comparison against this tool's own ideal-mixing density
baseline and as the reference points for Arrhenius viscosity extrapolation.

Three systems this session actually found real, cross-confirmed numbers for: reline
(ChCl:urea 1:2), glyceline (ChCl:glycerol 1:2), ethaline (ChCl:ethylene glycol 1:2).
Density and 298 K viscosity values are cross-confirmed across multiple independent
secondary sources (consistent, commonly-cited figures) but exact primary-source
tables sit behind paywalls not accessible via WebFetch this session -- tagged
"cross-confirmed secondary-source value" rather than claimed as independently
verified against primary full text, the same second-tier honesty label EcoScape uses
for some of its CHEM21 solvent entries. Viscosity activation energies (reline,
glyceline) ARE a real, directly-cited number from an open-access source (see below).

EcoScape's fourth known system, ChCl:malonic acid (1:1), is deliberately NOT included
here: no transport-property data for it was found this session, and the honest move
is to omit it rather than guess at a value.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class KnownDesSystem:
    hba: str
    hbd: str
    hba_hbd_ratio: tuple[float, float]
    measured_density_298k_g_cm3: float
    measured_viscosity_298k_cp: float
    viscosity_ea_kj_mol: float | None  # Arrhenius activation energy, if a real one was found
    source: str


KNOWN_DES_SYSTEMS: list[KnownDesSystem] = [
    KnownDesSystem(
        hba="choline chloride", hbd="urea", hba_hbd_ratio=(1, 2),
        measured_density_298k_g_cm3=1.20,
        measured_viscosity_298k_cp=750.0,
        viscosity_ea_kj_mol=51.2,
        source="\"Reline\". Density/viscosity: cross-confirmed secondary-source value "
        "(commonly cited range ~600-750 cP at 298 K across independent studies, "
        "reflecting real water-content/prep sensitivity -- not independently verified "
        "against primary full-text tables this session, which are paywalled). "
        "Viscosity activation energy Ea=51.2 kJ/mol IS a real, directly cited number: "
        "meta-analysis of viscosity of aqueous deep eutectic solvents and their "
        "components, Sci. Rep. 2020 (PMC7721810).",
    ),
    KnownDesSystem(
        hba="choline chloride", hbd="glycerol", hba_hbd_ratio=(1, 2),
        measured_density_298k_g_cm3=1.18,
        measured_viscosity_298k_cp=259.0,
        viscosity_ea_kj_mol=42.3,
        source="\"Glyceline\". Density/viscosity: cross-confirmed secondary-source "
        "value, not independently verified against primary full-text tables this "
        "session (paywalled). Viscosity activation energy Ea=42.3 kJ/mol IS a real, "
        "directly cited number: meta-analysis of viscosity of aqueous deep eutectic "
        "solvents and their components, Sci. Rep. 2020 (PMC7721810).",
    ),
    KnownDesSystem(
        hba="choline chloride", hbd="ethylene glycol", hba_hbd_ratio=(1, 2),
        measured_density_298k_g_cm3=1.12,
        measured_viscosity_298k_cp=37.0,
        viscosity_ea_kj_mol=None,
        source="\"Ethaline\". Density/viscosity: cross-confirmed secondary-source "
        "value, not independently verified against primary full-text tables this "
        "session (paywalled). No activation energy available: the same PMC7721810 "
        "meta-analysis explicitly states ethaline viscosity data was only available "
        "at one temperature in the sources it reviewed, so no Ea could be derived -- "
        "a real limitation in the primary literature itself, carried through here "
        "honestly rather than guessed at.",
    ),
]


def find_known_system(hba_name: str, hbd_name: str, ratio: tuple[float, float],
                       ratio_tolerance: float = 0.15) -> KnownDesSystem | None:
    """Looks for a known system matching both component names (case-insensitive,
    substring-tolerant) and a similar HBA:HBD ratio (within `ratio_tolerance` relative
    tolerance on the normalized ratio).
    """
    if ratio[1] == 0:
        return None
    target_ratio = ratio[0] / ratio[1]
    for sys_ in KNOWN_DES_SYSTEMS:
        if sys_.hba.lower() not in hba_name.lower() and hba_name.lower() not in sys_.hba.lower():
            continue
        if sys_.hbd.lower() not in hbd_name.lower() and hbd_name.lower() not in sys_.hbd.lower():
            continue
        known_ratio = sys_.hba_hbd_ratio[0] / sys_.hba_hbd_ratio[1]
        if known_ratio == 0:
            continue
        if abs(target_ratio - known_ratio) / known_ratio <= ratio_tolerance:
            return sys_
    return None
