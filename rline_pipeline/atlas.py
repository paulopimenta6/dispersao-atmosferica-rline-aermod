"""Atlas estático e mapa Leaflet da grade projetada."""

from __future__ import annotations

import json
import math
from importlib.resources import files
from pathlib import Path

import folium
import matplotlib.pyplot as plt
import numpy as np
from branca.element import Element
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import FuncNorm, to_hex
from pyproj import Transformer

from .maps import SIGNED, VARIABLES

ROAD = "#07a99d"
CONTEXT = ["#8d46bb", "#da6f18", "#0969aa", "#a42356", "#3b8559"]


def scale(key, values):
    signed = key in SIGNED
    finite = values[np.isfinite(values)]
    limit = float(np.abs(finite).max()) if finite.size else 0
    limit = limit or 1
    return ("RdBu_r" if signed else "inferno", -limit if signed else 0, limit)


def _title(config):
    ref = config.georreferencia
    mode = "Dados sintéticos" if ref.sintetico else "Simulação"
    if config.poluente != "OTHER":
        mode += f" · {config.poluente}"
    return f"{config.nome}   /   {mode}   /   EPSG:{ref.epsg}   /   {config.periodos_esperados} h"


def _plot_context(axis, extra):
    for index, (name, layer) in enumerate(extra.items()):
        color = CONTEXT[index % len(CONTEXT)]
        if layer.geom_type.str.contains("Polygon").all():
            layer.boundary.plot(ax=axis, color=color, linewidth=1.3, label=name)
        else:
            layer.plot(ax=axis, color=color, markersize=12, label=name, alpha=0.85)


def draw_atlas(output: Path, config, table, road, extra, wind):
    grid = config.grid
    xs = table.leste_m.unique()
    ys = table.norte_m.unique()
    extent = (
        xs[0] - grid.xdelta / 2,
        xs[-1] + grid.xdelta / 2,
        ys[0] - grid.ydelta / 2,
        ys[-1] + grid.ydelta / 2,
    )
    title = _title(config)
    road_xy = np.array(config.road_vertices) + [
        config.georreferencia.origem_x_m,
        config.georreferencia.origem_y_m,
    ]
    with PdfPages(output / "atlas.pdf") as pdf:
        fig, axes = plt.subplots(3, 3, figsize=(14, 11), layout="constrained")
        try:
            fig.suptitle(title, weight="bold", color="#143643")
            for axis, (key, name) in zip(axes.flat, VARIABLES.items()):
                values = table[key].to_numpy().reshape(grid.yn, grid.xn)
                cmap, low, high = scale(key, values)
                norm = FuncNorm((np.cbrt, lambda x: x**3), vmin=low, vmax=high)
                image = axis.imshow(
                    values,
                    origin="lower",
                    extent=extent,
                    interpolation="nearest",
                    cmap=cmap,
                    norm=norm,
                    aspect="equal",
                )
                axis.set_title(name, fontsize=11)
                axis.set_facecolor("#e0e6ea")
                axis.ticklabel_format(useOffset=False, style="plain")
                axis.tick_params(labelsize=8)
                axis.set(xlabel="Leste (m)", ylabel="Norte (m)")
                axis.set_autoscale_on(False)
                axis.plot(*road_xy.T, color=ROAD, linewidth=1.25, linestyle="--")
                if np.isfinite(values).any():
                    bar = fig.colorbar(
                        image,
                        ax=axis,
                        shrink=0.78,
                        pad=0.025,
                        label="%" if key.endswith("_pct") else "µg/m³",
                    )
                    bar.ax.tick_params(labelsize=8)
                    ticks = norm.inverse(np.linspace(0, 1, 5))
                    bar.set_ticks(ticks, labels=[f"{tick:.3g}" for tick in ticks])
                    if not np.nanmax(np.abs(values)):
                        bar.set_ticks([0])
                else:
                    axis.text(0.5, 0.85, "Sem dados", ha="center", transform=axis.transAxes)
            fig.supxlabel(
                "Eixo da via em verde    ·    Cinza = sem valor definido"
                "    ·    Uma célula por receptor    ·    Cores em escala de raiz cúbica",
                fontsize=10,
            )
            fig.savefig(output / "atlas.png", dpi=145)
            pdf.savefig(fig)
        finally:
            plt.close(fig)

        fig = plt.figure(figsize=(12, 7), layout="constrained")
        try:
            fig.suptitle(title, weight="bold", color="#143643")
            axis = fig.add_subplot(111, projection="3d")
            x, y = np.meshgrid(xs, ys)
            z = table.rline_ug_m3.to_numpy().reshape(grid.yn, grid.xn)
            surface = axis.plot_surface(
                x, y, z, cmap="inferno", rcount=150, ccount=150, vmin=0, vmax=float(z.max()) or 1
            )
            axis.set_box_aspect((4, 3, 3), zoom=0.83)
            axis.set(
                xlabel="Leste (m)",
                ylabel="Norte (m)",
                zlabel="Média RLINE (µg/m³)",
                title="Superfície 3D · ligação visual entre receptores",
            )
            axis.ticklabel_format(useOffset=False, style="plain")
            axis.tick_params(labelsize=8)
            axis.view_init(elev=31, azim=-55)
            fig.colorbar(surface, ax=axis, shrink=0.62, label="µg/m³")
            fig.savefig(output / "superficie_3d.png", dpi=145)
            pdf.savefig(fig)
        finally:
            plt.close(fig)

        fig, (axis, polar) = plt.subplots(1, 2, figsize=(12, 6), layout="constrained")
        try:
            fig.suptitle(title, weight="bold", color="#143643")
            axis.set(
                xlim=extent[:2],
                ylim=extent[2:],
                xlabel="Leste (m)",
                ylabel="Norte (m)",
                title="Emissão RLINE por trecho (g/s)",
            )
            axis.ticklabel_format(useOffset=False, style="plain")
            axis.tick_params(labelsize=8)
            _plot_context(axis, extra)
            road.plot(
                ax=axis,
                column="rline_g_s",
                cmap="plasma",
                linewidth=5,
                legend=True,
                vmin=0,
                legend_kwds={"shrink": 0.6},
            )
            if extra:
                axis.legend(fontsize=8)
            polar.remove()
            rose = fig.add_subplot(122, projection="polar")
            rose.set_theta_zero_location("N")
            rose.set_theta_direction(-1)
            rose.set_title("Origem do vento · referência do SFC", pad=18)
            rose.set_xticks(np.arange(8) * np.pi / 4, ["N", "NE", "L", "SE", "S", "SO", "O", "NO"])
            valid = [w for w in wind if w["direcao_de_graus"] is not None]
            if valid:
                points = rose.scatter(
                    np.radians([w["direcao_de_graus"] for w in valid]),
                    [w["velocidade_m_s"] for w in valid],
                    c=[w["velocidade_m_s"] for w in valid],
                    cmap="viridis",
                    vmin=0,
                    alpha=0.85,
                )
                rose.set_ylim(bottom=0)
                fig.colorbar(points, ax=rose, shrink=0.6, label="m/s")
            fig.supxlabel(
                f"Emissão linear uniforme de {config.emissao_rline:g} g/(m·s)   ·   "
                f"Vento com direção válida em {len(valid)}/{len(wind)} horas",
                fontsize=10,
            )
            pdf.savefig(fig)
        finally:
            plt.close(fig)


def interactive_map(output, config, table, road, extra, hourly, wind):
    grid, ref = config.grid, config.georreferencia
    transform = Transformer.from_crs(ref.epsg, 4326, always_xy=True)
    # Limita o volume no navegador. GeoTIFF e GeoPackage conservam a grade completa.
    indices = np.arange(len(table))
    if len(table) > 10000:
        rows = np.linspace(0, grid.yn - 1, min(100, grid.yn), dtype=int)
        columns = np.linspace(0, grid.xn - 1, min(100, grid.xn), dtype=int)
        indices = indices.reshape(grid.yn, grid.xn)[np.ix_(rows, columns)].ravel()
    selected = table.iloc[indices]
    cells = []
    for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1), (0, 0)]:
        lon, lat = transform.transform(
            selected.leste_m.to_numpy() + i * grid.xdelta / 2,
            selected.norte_m.to_numpy() + j * grid.ydelta / 2,
        )
        cells.append(np.column_stack([lat, lon]))
    positions = np.stack(cells, axis=1).round(8)
    ymin, xmin = positions.min(axis=(0, 1))
    ymax, xmax = positions.max(axis=(0, 1))
    m = folium.Map(
        tiles=None,
        control_scale=True,
        zoom_control=False,
        location=[(ymin + ymax) / 2, (xmin + xmax) / 2],
    )
    m.default_js = [pair for pair in m.default_js if pair[0] == "leaflet"]
    m.default_css = [pair for pair in m.default_css if pair[0] == "leaflet_css"]
    folium.TileLayer("OpenStreetMap", name="Ruas").add_to(m)
    folium.TileLayer("Esri.WorldImagery", name="Satélite", show=False).add_to(m)
    folium.FeatureGroup(name="Sem fundo", overlay=False, show=False).add_to(m)
    m.fit_bounds([[ymin, xmin], [ymax, xmax]], padding=(35, 35))
    for i, (name, layer) in enumerate(extra.items()):
        color = CONTEXT[i % len(CONTEXT)]
        geometry = layer.to_crs(4326)[["geometry"]].__geo_interface__
        folium.GeoJson(
            geometry,
            name=name,
            style_function=lambda _, c=color: {
                "color": c,
                "weight": 2,
                "fillOpacity": 0.12,
            },
            marker=folium.CircleMarker(radius=5, fill=True, fill_opacity=0.9, color=color),
        ).add_to(m)
    streets = folium.FeatureGroup(name="Via e emissão").add_to(m)
    for feature in road.to_crs(4326).itertuples():
        folium.PolyLine(
            [(y, x) for x, y in feature.geometry.coords],
            color=ROAD,
            weight=5,
            tooltip=f"Trecho {feature.trecho} · {feature.rline_g_s:.4g} g/s"
            f" · {feature.rline_g_m_s:g} g/(m·s)",
        ).add_to(streets)
    folium.LayerControl(collapsed=False).add_to(m)
    variables = []
    for key, name in VARIABLES.items():
        values = table[key].to_numpy()
        palette, low, high = scale(key, values)
        variables.append(
            {
                "name": name,
                "unit": "%" if key.endswith("_pct") else "µg/m³",
                "palette": palette,
                "low": low,
                "high": high,
                "values": [float(v) if np.isfinite(v) else None for v in values[indices]],
            }
        )
    time_step = max(1, math.ceil(len(indices) * len(wind) / 2_000_000))
    data = {
        "title": _title(config),
        "cells": positions.tolist(),
        "variables": variables,
        "total": len(table),
        "wind": wind[::time_step],
        "timeStep": time_step,
        "hours": hourly.iloc[indices, ::time_step].to_numpy().T.tolist(),
        "maxHourly": float(table.rline_max_ug_m3.max()) or 1,
        "palettes": {
            name: [to_hex(plt.get_cmap(name)(v)) for v in np.linspace(0, 1, 101)]
            for name in ["inferno", "RdBu_r"]
        },
    }
    resources = files("rline_pipeline")
    root = m.get_root()
    root.header.add_child(Element("<title>Dispersão viária · " + config.nome + "</title>"))
    root.html.add_child(Element(resources.joinpath("map_panel.html").read_text(encoding="utf-8")))
    script = resources.joinpath("map_panel.js").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    script = script.replace("__MAP__", m.get_name()).replace("__DATA__", payload)
    m.get_root().script.add_child(Element(script))
    m.save(str(output / "mapa.html"))
