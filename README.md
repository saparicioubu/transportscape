# TransportScape

Density and viscosity prediction for binary Deep Eutectic Solvents — pick an HBA and
HBD, a molar ratio, and a temperature, and get an ideal-mixing density baseline plus
(for literature-characterized systems) a real measured density/viscosity comparison
and an Arrhenius-extrapolated viscosity at your requested temperature.

Fourteenth tool in the `_Scape` family. Like EutectiScape/EcoScape, this is a light,
fully synchronous tool — no mesh, no external solver, every calculation is
sub-second. Fills a real gap: StirScape and DisperScape (CFD of DES mixing in a
stirred tank) need density and viscosity as inputs; nothing in the family predicted
them until now.

## What it computes

1. **Ideal-mixing density** (always available, for any two built-in HBA/HBD
   components): the standard zero-excess-volume mixing rule,
   `rho = (x1*M1 + x2*M2) / (x1*M1/rho1 + x2*M2/rho2)`, from each pure component's
   molar mass (RDKit) and pure density (built-in reference values). Explicitly a
   baseline — real DES are well documented to deviate from it via hydrogen-bond-driven
   volume contraction.
2. **Real measured density/viscosity comparison**, when the requested HBA:HBD:ratio
   matches one of three literature-characterized systems this tool actually has real
   transport-property data for: **reline** (ChCl:urea 1:2), **glyceline**
   (ChCl:glycerol 1:2), **ethaline** (ChCl:ethylene glycol 1:2). Shows the real
   measured density alongside the ideal-mixing estimate (so the deviation — the real
   excess volume of mixing — is visible) and the real measured 298.15 K viscosity.
3. **Arrhenius viscosity extrapolation** to your requested temperature, for the two
   systems (reline, glyceline) that have a real, directly-cited activation energy.
   Explicitly labeled as an approximation to the more accurate Vogel-Fulcher-Tammann
   (VFT) model used in the primary DES literature — most reliable near the 298.15 K
   reference point.

## Why viscosity is refused for anything not on this short list

DES viscosity is dominated by hydrogen-bond network formation between the HBA and
HBD — real, documented behavior with no reliable general a priori predictor from
pure-component properties in the accessible literature (confirmed by its absence from
every source reviewed while building this tool). Rather than fabricate a number for
an arbitrary HBA/HBD pair, this tool explicitly refuses viscosity outside its three
known systems, with a clear reason — the same "a wrong silent estimate is worse than
a refusal" principle used throughout this tool family (see SketchScape's naming
module, EcoScape's biodegradability fallback boundaries).

Similarly, exact VFT coefficients (the more accurate real model) for reline/glyceline/
ethaline exist in the primary literature but sit in paywalled full text or
supplementary-data-only files (a real, open-access meta-analysis, PMC7721810,
explicitly points to a FAIRDOMHub deposit and supplementary CSVs rather than its main
text) — not extractable via WebFetch while building this tool. Arrhenius is used
instead, anchored on the real 298.15 K reference point, with the real activation
energies that meta-analysis DOES report in its main text (reline Ea=51.2 kJ/mol,
glyceline Ea=42.3 kJ/mol). Ethaline has no activation energy available at all — the
same meta-analysis explicitly states ethaline viscosity data was only available at one
temperature in the sources it reviewed, a real limitation in the primary literature
itself, carried through here honestly rather than guessed at.

**Thermal conductivity** is explicitly out of scope for v1: real DES thermal
conductivity data exists but is comparatively sparse and scattered; not enough was
accessible while building this tool to responsibly tabulate even a small honest
reference table the way density/viscosity are handled here.

## Data confidence

Density/viscosity reference values for reline, glyceline, and ethaline are
cross-confirmed across multiple independent secondary sources (consistent, commonly-
cited figures for these very widely studied systems) but exact primary-source tables
were not independently verified against primary full text this session (paywalled) —
tagged "cross-confirmed secondary-source value," the same second-tier honesty label
EcoScape uses for some of its CHEM21 solvent entries. The two Arrhenius activation
energies ARE directly cited from a real, open-access, named source. Pure-component
densities are standard, widely-tabulated physical constants (PubChem/CRC Handbook-
consistent).

## Validation

Ran directly against hand calculations and cross-checked in the real UI:

| Check | Result |
|---|---|
| Reline @298.15 K | ideal density 1.2044 g/cm3 vs. real measured 1.200 g/cm3 (-0.36% deviation); viscosity 750.0 cP unmodified at the reference point |
| Reline @323 K | tool: 153.10 cP; hand calculation with Ea=51.2 kJ/mol: 153.10 cP — exact match |
| Ethaline @323 K | correctly reports the real 298.15 K viscosity (37 cP) and refuses to extrapolate, with an explicit "no activation energy available for this system" caveat |
| Choline chloride + citric acid (not a known system) | ideal-mixing density still returned (1.382 g/cm3); viscosity correctly refused with a clear explanation |

**A real bug found and fixed during this validation**: components whose display name
differs from their database key (citric acid → "citric acid (anhydrous)", oxalic acid
→ "oxalic acid (anhydrous)") failed a second name-based lookup inside the compute
function, which re-resolved the component by name after the API layer had already
resolved it by key. Fixed by passing the already-resolved component objects through
directly instead of re-looking-up by (display) name — caught by testing the exact
combination in a real browser session, not assumed safe from the code alone.

## Environment

```
conda env create -f environment.yml
conda activate transportscape
python -m uvicorn app:app --host 127.0.0.1 --port 8402
```

Then open `http://127.0.0.1:8402`.

## Author

Santiago Aparicio — Department of Chemistry / ICCRAM, University of Burgos, Spain.
