"""Built-in database of common DES hydrogen-bond acceptor (HBA) / hydrogen-bond donor
(HBD) components. Names/SMILES/typical_role reused verbatim from EutectiScape's and
EcoScape's component_db.py for continuity across the family, extended here with each
pure component's own density -- needed for the ideal (zero-excess-volume) mixing-rule
density baseline in backend/transport.py.

Data confidence is tiered explicitly in `source`, matching the rest of the family:
values marked "standard reference value, not independently re-verified this session"
are common, widely-tabulated numbers (PubChem/CRC Handbook-consistent) not individually
re-checked against a primary source here.

Two components (choline chloride, urea) are solids at room temperature -- their
"pure_density_g_cm3" is the crystal density, a real physical constant, but using it in
a liquid-mixing rule is itself an approximation (the real DES is liquid at that
temperature specifically because the mixture's melting point drops below room
temperature; the pure crystal never actually exists as a liquid at 298 K to compare
against). This is stated explicitly in transport.py's docstring, not hidden.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ComponentSpec:
    name: str
    smiles: str
    typical_role: str  # "hba" | "hbd" | "either" -- advisory only, not enforced
    pure_density_g_cm3: float
    source: str


COMPONENT_DATABASE: dict[str, ComponentSpec] = {
    "choline chloride": ComponentSpec(
        name="choline chloride", smiles="[Cl-].C[N+](C)(C)CCO", typical_role="hba",
        pure_density_g_cm3=1.12,
        source="Crystal density, standard reference value (PubChem), not independently "
        "re-verified against a primary source this session. Solid at room temperature "
        "-- see module docstring re: using this in a liquid ideal-mixing rule.",
    ),
    "urea": ComponentSpec(
        name="urea", smiles="NC(=O)N", typical_role="hbd",
        pure_density_g_cm3=1.32,
        source="Crystal density, standard reference value (PubChem/CRC Handbook), not "
        "independently re-verified against a primary source this session. Solid at "
        "room temperature -- see module docstring re: using this in a liquid "
        "ideal-mixing rule.",
    ),
    "ethylene glycol": ComponentSpec(
        name="ethylene glycol", smiles="OCCO", typical_role="hbd",
        pure_density_g_cm3=1.113,
        source="Liquid density at 20 C, standard reference value (CRC Handbook of "
        "Chemistry and Physics), not independently re-verified against a primary "
        "source this session.",
    ),
    "glycerol": ComponentSpec(
        name="glycerol", smiles="OCC(O)CO", typical_role="hbd",
        pure_density_g_cm3=1.261,
        source="Liquid density at 20 C, standard reference value (CRC Handbook of "
        "Chemistry and Physics), not independently re-verified against a primary "
        "source this session.",
    ),
    "malonic acid": ComponentSpec(
        name="malonic acid", smiles="OC(=O)CC(=O)O", typical_role="hbd",
        pure_density_g_cm3=1.619,
        source="Crystal density, standard reference value (PubChem), not "
        "independently re-verified against a primary source this session.",
    ),
    "oxalic acid": ComponentSpec(
        name="oxalic acid (anhydrous)", smiles="OC(=O)C(=O)O", typical_role="hbd",
        pure_density_g_cm3=1.90,
        source="Crystal density (anhydrous), standard reference value (PubChem), not "
        "independently re-verified against a primary source this session.",
    ),
    "citric acid": ComponentSpec(
        name="citric acid (anhydrous)", smiles="OC(=O)CC(O)(CC(=O)O)C(=O)O", typical_role="hbd",
        pure_density_g_cm3=1.665,
        source="Crystal density (anhydrous), standard reference value (PubChem), not "
        "independently re-verified against a primary source this session.",
    ),
    "thymol": ComponentSpec(
        name="thymol", smiles="Cc1ccc(C(C)C)c(O)c1", typical_role="either",
        pure_density_g_cm3=0.965,
        source="Solid density near its melting point (~50.5 C), standard reference "
        "value (PubChem), not independently re-verified against a primary source this "
        "session.",
    ),
    "dl-menthol": ComponentSpec(
        name="DL-menthol", smiles="CC(C)C1CCC(C)CC1O", typical_role="either",
        pure_density_g_cm3=0.890,
        source="Solid density, standard reference value (PubChem), not independently "
        "re-verified against a primary source this session.",
    ),
}


def list_components() -> list[str]:
    return list(COMPONENT_DATABASE)


def get_component(name: str) -> ComponentSpec:
    key = name.strip().lower()
    if key not in COMPONENT_DATABASE:
        raise KeyError(f"'{name}' is not in the built-in database. Available: {', '.join(COMPONENT_DATABASE)}.")
    return COMPONENT_DATABASE[key]
