"""Density and viscosity prediction for binary DES mixtures.

Density: a real, standard "ideal" (zero-excess-volume) mixing rule,
`rho = (x1*M1 + x2*M2) / (x1*M1/rho1 + x2*M2/rho2)`, computed from each pure
component's molar mass (RDKit) and pure density (component_db.py). This is always
available for any two database components, but is explicitly a baseline: real DES are
well documented to deviate from it (hydrogen-bond-driven volume contraction) -- when
the requested system matches a literature-known one, this module reports the real
measured density alongside the ideal-mixing estimate so the deviation itself is
visible, a genuine finding rather than noise.

Note on using solid components' crystal density in a LIQUID mixing rule (choline
chloride, urea): a real approximation, not hidden -- the pure crystal of either never
exists as a liquid at the DES's operating temperature (that's the whole point of a
eutectic mixture), so "pure_density" here is the best available real physical
constant, not a measurement of the same phase being mixed.

Viscosity: DES viscosity is dominated by hydrogen-bond network formation, and no
general a priori predictor from pure-component properties exists in the accessible
literature (confirmed by its absence from every source reviewed this session) -- so
this module ONLY reports viscosity for literature-characterized known systems
(backend/known_des_systems.py), via a real Arrhenius temperature extrapolation
anchored at each system's real 298 K reference point, using each system's real
activation energy where one exists. Arrhenius is itself a simplification of the more
accurate Vogel-Fulcher-Tammann (VFT) model used in the primary DES literature; VFT's
exact coefficients were not accessible this session (paywalled / supplementary-data-
only), so Arrhenius is used instead and labeled as an approximation, most reliable
near the 298 K reference point.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from backend import component_db as cdb
from backend import known_des_systems as kds

R_GAS_J_MOL_K = 8.314462618


class TransportError(ValueError):
    pass


def molar_mass_g_mol(smiles: str) -> float:
    from rdkit import Chem
    from rdkit.Chem import Descriptors

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise TransportError(f"'{smiles}' is not a valid SMILES string.")
    return Descriptors.MolWt(mol)


def ideal_mixing_density(
    smiles_hba: str, rho_hba: float, smiles_hbd: str, rho_hbd: float,
    x_hba: float, x_hbd: float,
) -> float:
    """Zero-excess-volume mixing rule. x_hba/x_hbd are mole fractions (sum to 1)."""
    m_hba = molar_mass_g_mol(smiles_hba)
    m_hbd = molar_mass_g_mol(smiles_hbd)
    mass_total = x_hba * m_hba + x_hbd * m_hbd
    volume_total = (x_hba * m_hba) / rho_hba + (x_hbd * m_hbd) / rho_hbd
    if volume_total <= 0:
        raise TransportError("Computed zero or negative mixture volume -- check the input densities/ratio.")
    return mass_total / volume_total


def arrhenius_viscosity(eta_ref_cp: float, ea_kj_mol: float, t_ref_k: float, t_k: float) -> float:
    """eta(T) = eta_ref * exp[(Ea/R) * (1/T - 1/T_ref)] -- a real, standard Arrhenius
    form, used here as an explicitly-labeled approximation to the more accurate VFT
    model used in the primary DES literature (see module docstring).
    """
    ea_j_mol = ea_kj_mol * 1000.0
    return eta_ref_cp * math.exp((ea_j_mol / R_GAS_J_MOL_K) * (1.0 / t_k - 1.0 / t_ref_k))


T_REF_K = 298.15


@dataclass
class TransportResult:
    x_hba: float
    x_hbd: float
    ideal_density_g_cm3: float
    known_system: kds.KnownDesSystem | None = None
    measured_density_g_cm3: float | None = None
    density_deviation_percent: float | None = None  # (measured - ideal) / ideal * 100
    viscosity_298k_cp: float | None = None
    viscosity_at_t_cp: float | None = None
    viscosity_extrapolated: bool = False
    viscosity_unavailable_reason: str | None = None
    notes: list[str] = field(default_factory=list)


def compute_transport(
    hba: cdb.ComponentSpec, hbd: cdb.ComponentSpec, ratio1: float, ratio2: float, temperature_k: float,
) -> TransportResult:
    """Takes already-resolved ComponentSpec objects (not names/keys) -- component_db
    entries whose display `.name` differs from their dict key (e.g. "citric acid
    (anhydrous)" vs. key "citric acid") would otherwise fail a second name-based
    lookup here; the caller (app.py) already resolved the component by key once, so
    that resolution is reused directly instead of re-looking-up by name.
    """
    if ratio1 <= 0 or ratio2 <= 0:
        raise TransportError("Both ratio values must be positive.")
    if temperature_k <= 0:
        raise TransportError("Temperature must be a positive value in Kelvin.")

    x_hba = ratio1 / (ratio1 + ratio2)
    x_hbd = 1.0 - x_hba

    ideal_rho = ideal_mixing_density(
        hba.smiles, hba.pure_density_g_cm3, hbd.smiles, hbd.pure_density_g_cm3, x_hba, x_hbd,
    )

    result = TransportResult(x_hba=x_hba, x_hbd=x_hbd, ideal_density_g_cm3=ideal_rho)

    known = kds.find_known_system(hba.name, hbd.name, (ratio1, ratio2))
    if known is None:
        result.viscosity_unavailable_reason = (
            f"'{hba.name} : {hbd.name}' ({ratio1:g}:{ratio2:g}) is not one of this "
            f"tool's literature-characterized known systems (reline, glyceline, "
            f"ethaline). DES viscosity is dominated by hydrogen-bond network "
            f"formation, with no reliable general a priori predictor from "
            f"pure-component properties -- so this tool does not fabricate a "
            f"viscosity estimate for combinations outside its known-system database. "
            f"The ideal-mixing density baseline above is still shown, but real DES "
            f"density is also known to deviate from it (see the known-system "
            f"comparison for reline/glyceline/ethaline for how large that deviation "
            f"really is)."
        )
        return result

    result.known_system = known
    result.measured_density_g_cm3 = known.measured_density_298k_g_cm3
    result.density_deviation_percent = (
        (known.measured_density_298k_g_cm3 - ideal_rho) / ideal_rho * 100.0
    )
    result.viscosity_298k_cp = known.measured_viscosity_298k_cp

    if known.viscosity_ea_kj_mol is None:
        result.viscosity_unavailable_reason = (
            f"No viscosity activation energy is available for {hba.name}:{hbd.name} "
            f"(a real limitation in the source literature itself -- see this system's "
            f"source note) -- so this tool reports its real 298 K reference viscosity "
            f"only and does not extrapolate to other temperatures."
        )
        if abs(temperature_k - T_REF_K) > 0.5:
            result.notes.append(
                f"Requested temperature {temperature_k:.1f} K differs from the 298.15 K "
                f"reference point, but no extrapolation was performed -- see the "
                f"viscosity note."
            )
    else:
        result.viscosity_at_t_cp = arrhenius_viscosity(
            known.measured_viscosity_298k_cp, known.viscosity_ea_kj_mol, T_REF_K, temperature_k,
        )
        result.viscosity_extrapolated = abs(temperature_k - T_REF_K) > 0.5
        if result.viscosity_extrapolated:
            result.notes.append(
                f"Viscosity at {temperature_k:.1f} K is an Arrhenius extrapolation "
                f"(Ea={known.viscosity_ea_kj_mol:g} kJ/mol) from the real 298.15 K "
                f"reference value -- an approximation to the more accurate VFT model "
                f"used in the primary literature; most reliable near 298 K."
            )

    return result
