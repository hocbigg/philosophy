#!/usr/bin/env python3
"""Regenerate every README figure: python3 figures/make_all.py"""
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for name in ("fig_page_curve", "fig_somos_register", "fig_dp_reduction", "fig_riemann_gue", "fig_self_horizon", "fig_capacity_ladder", "fig_nariai_horizons", "fig_nariai_flux", "fig_nariai_detector"):
    runpy.run_path(str(HERE / f"{name}.py"), run_name="__main__")
