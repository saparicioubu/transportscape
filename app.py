"""FastAPI app: HBA/HBD selection (built-in database) + molar ratio + temperature ->
ideal-mixing density baseline, plus real measured density/viscosity (with Arrhenius
temperature extrapolation) when the requested system matches a literature-known one
(reline, glyceline, ethaline).

No background job system (all calculations sub-second), same synchronous pattern as
EutectiScape/EcoScape.
"""
from __future__ import annotations

import base64
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend import component_db as cdb
from backend import plotting
from backend import transport as tp

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="TransportScape")


@app.get("/api/components")
def list_components():
    out = []
    for key, c in cdb.COMPONENT_DATABASE.items():
        out.append({
            "key": key, "name": c.name, "smiles": c.smiles, "typical_role": c.typical_role,
            "pure_density_g_cm3": c.pure_density_g_cm3, "source": c.source,
        })
    return {"components": out}


class ComputeRequest(BaseModel):
    hba_key: str
    hbd_key: str
    ratio1: float = 1.0
    ratio2: float = 2.0
    temperature_k: float = 298.15


@app.post("/api/transport/compute")
def compute(req: ComputeRequest):
    try:
        hba = cdb.get_component(req.hba_key)
        hbd = cdb.get_component(req.hbd_key)
        result = tp.compute_transport(hba, hbd, req.ratio1, req.ratio2, req.temperature_k)
    except (KeyError, tp.TransportError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    system_label = f"{hba.name} : {hbd.name} ({req.ratio1:g}:{req.ratio2:g})"

    known_json = None
    plot_png_b64 = None
    if result.known_system is not None:
        k = result.known_system
        known_json = {
            "hba": k.hba, "hbd": k.hbd, "ratio": list(k.hba_hbd_ratio),
            "measured_density_298k_g_cm3": k.measured_density_298k_g_cm3,
            "measured_viscosity_298k_cp": k.measured_viscosity_298k_cp,
            "viscosity_ea_kj_mol": k.viscosity_ea_kj_mol,
            "source": k.source,
        }
        if k.viscosity_ea_kj_mol is not None:
            png = plotting.plot_viscosity_vs_temperature(
                system_label, k.measured_viscosity_298k_cp, k.viscosity_ea_kj_mol, req.temperature_k,
            )
            plot_png_b64 = base64.b64encode(png).decode("ascii")

    return {
        "system_label": system_label,
        "mole_fractions": {"hba": result.x_hba, "hbd": result.x_hbd},
        "ideal_density_g_cm3": result.ideal_density_g_cm3,
        "known_system_comparison": known_json,
        "measured_density_g_cm3": result.measured_density_g_cm3,
        "density_deviation_percent": result.density_deviation_percent,
        "viscosity_298k_cp": result.viscosity_298k_cp,
        "viscosity_at_t_cp": result.viscosity_at_t_cp,
        "viscosity_extrapolated": result.viscosity_extrapolated,
        "viscosity_unavailable_reason": result.viscosity_unavailable_reason,
        "notes": result.notes,
        "plot_png_b64": plot_png_b64,
    }


app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")
