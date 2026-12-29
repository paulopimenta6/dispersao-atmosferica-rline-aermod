"""Exportação geográfica a partir de resultados já validados no pipeline."""

from __future__ import annotations

import json
import math
import re
from dataclasses import asdict
from itertools import pairwise
from pathlib import Path

import numpy as np
import pandas as pd

from .analysis import DEFAULT_COORDINATE_TOLERANCE
from .config import CaseConfig, generate_grid
from .errors import PipelineValidationError
from .parsing import coordinate_mapping, parse_rline_meteorology_periods
from .plotting import receptor_table
from .spatial import read_vector, validate_georeference

# A ordem também é a ordem das bandas de estatisticas.tif.
VARIABLES = {
    "aermod_ug_m3": "AERMOD · média do período",
    "rline_ug_m3": "RLINE · média do período",
    "rline_max_ug_m3": "RLINE · máxima horária",
    "rline_p50_ug_m3": "RLINE · mediana horária",
    "rline_p95_ug_m3": "RLINE · percentil 95",
    "rline_p98_ug_m3": "RLINE · percentil 98",
    "diferenca_aermod_menos_rline_ug_m3": "AERMOD − RLINE",
    "diferenca_absoluta_ug_m3": "Diferença absoluta",
    "diferenca_relativa_pct": "Diferença relativa ao RLINE",
}
SIGNED = {"diferenca_aermod_menos_rline_ug_m3", "diferenca_relativa_pct"}


def concentration_layers(config: CaseConfig, merged: pd.DataFrame, rline: pd.DataFrame):
    """Reconcilia cada modelo com a grade original antes de ordenar as células."""
    grid = generate_grid(config.grid)[["X", "Y"]]
    mapping = coordinate_mapping(grid, merged[["X", "Y"]], tolerance=DEFAULT_COORDINATE_TOLERANCE)
    aligned = merged.iloc[mapping].reset_index(drop=True)
    aligned[["X", "Y"]] = grid
    table = receptor_table(aligned, config)
    pivot = rline.pivot(index=["X", "Y"], columns=["Year", "JD", "Hour"], values="C")
    mapping = coordinate_mapping(
        grid, pivot.index.to_frame(index=False), tolerance=DEFAULT_COORDINATE_TOLERANCE
    )
    hourly = pivot.iloc[mapping].sort_index(axis=1)
    values = hourly.to_numpy(dtype=float)
    if (
        values.shape != (len(grid), config.periodos_esperados)
        or not np.isfinite(values).all()
        or (values < 0).any()
    ):
        raise PipelineValidationError("Série horária RLINE incompleta ou inválida para mapeamento")
    table["rline_max_ug_m3"] = values.max(axis=1)
    for p, data in zip((50, 95, 98), np.percentile(values, [50, 95, 98], axis=1)):
        table[f"rline_p{p}_ug_m3"] = data
    delta = table.diferenca_aermod_menos_rline_ug_m3
    table["diferenca_absoluta_ug_m3"] = delta.abs()
    table["diferenca_relativa_pct"] = 100 * delta / table.rline_ug_m3.where(table.rline_ug_m3 > 0)
    table["sintetico"] = config.georreferencia.sintetico
    return table, hourly


def hourly_weather(source: Path, periods) -> list[dict]:
    if parse_rline_meteorology_periods(source) != set(periods):
        raise PipelineValidationError("Períodos de vento e de concentração divergentes")
    observations = {}
    for line in source.read_text(encoding="ascii").splitlines()[1:]:
        fields = line.split()
        if not fields:
            continue
        year, month, day, jd, hour = map(int, fields[:5])
        try:
            speed, direction = map(float, fields[15:17])
        except ValueError as error:
            raise PipelineValidationError("Vento ausente ou inválido em ONSITE.SFC") from error
        observations[year, jd, hour] = {
            "periodo": f"{year:04d}-{month:02d}-{day:02d} H{hour:02d}",
            "velocidade_m_s": speed if math.isfinite(speed) and 0 <= speed < 999 else None,
            "direcao_de_graus": direction if 0 < speed < 999 and 0 <= direction <= 360 else None,
        }
    return [observations[period] for period in periods]


def write_raster(path, config, bands):
    import rasterio
    from rasterio.transform import from_origin

    grid, ref = config.grid, config.georreferencia
    transform = from_origin(
        ref.origem_x_m + grid.xini - grid.xdelta / 2,
        ref.origem_y_m + grid.ymax + grid.ydelta / 2,
        grid.xdelta,
        grid.ydelta,
    )
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        width=grid.xn,
        height=grid.yn,
        count=len(bands),
        dtype="float64",
        nodata=np.nan,
        crs=f"EPSG:{ref.epsg}",
        transform=transform,
        compress="deflate",
        interleave="band",
        BIGTIFF="IF_SAFER",
    ) as dst:
        dst.update_tags(caso=config.nome, sintetico=str(ref.sintetico), AREA_OR_POINT="Point")
        for index, (name, column) in enumerate(bands.items(), 1):
            cells = np.asarray(column).reshape(grid.yn, grid.xn)
            dst.write(cells[::-1], index)
            dst.set_band_description(index, name)
            dst.set_band_unit(index, "%" if name.endswith("_pct") else "µg/m³")


def vector_layers(output, config, table, overlays):
    import geopandas as gpd
    from shapely.geometry import LineString, box

    ref, grid = config.georreferencia, config.grid
    points = gpd.GeoDataFrame(
        table, geometry=gpd.points_from_xy(table.leste_m, table.norte_m), crs=ref.epsg
    )
    xy = [(x + ref.origem_x_m, y + ref.origem_y_m) for x, y in config.road_vertices]
    road = gpd.GeoDataFrame(geometry=[LineString(pair) for pair in pairwise(xy)], crs=ref.epsg)
    road["trecho"] = road.index + 1
    road["comprimento_m"] = road.length
    road["largura_m"] = config.width
    road["aermod_g_m2_s"] = config.qs
    road["rline_g_m_s"] = config.emissao_rline
    road["rline_g_s"] = road.length * config.emissao_rline
    road["sintetico"] = ref.sintetico

    gpkg = output / "caso.gpkg"
    for name, data in [("receptores", points), ("rodovia", road)]:
        data.to_file(
            gpkg, layer=name, driver="GPKG", index=False, dataset_options={"VERSION": "1.3"}
        )
        data.to_crs(4326).to_file(
            output / f"{name}.geojson",
            driver="GeoJSON",
            index=False,
            RFC7946="YES",
            COORDINATE_PRECISION=9,
        )
    extra = {}
    bounds = box(
        points.leste_m.min() - grid.xdelta / 2,
        points.norte_m.min() - grid.ydelta / 2,
        points.leste_m.max() + grid.xdelta / 2,
        points.norte_m.max() + grid.ydelta / 2,
    )
    for name, path in overlays.items():
        if not re.fullmatch("[a-z][a-z0-9_]{0,49}", name) or name in {"receptores", "rodovia"}:
            raise PipelineValidationError(f"Nome de camada inválido ou reservado: {name}")
        layer = read_vector(path).to_crs(ref.epsg).clip(bounds)
        if layer.empty:
            raise PipelineValidationError(f"A camada {name} não intersecta a grade")
        layer.to_file(gpkg, layer=name, driver="GPKG", index=False)
        extra[name] = layer
    return road, extra


def export_maps(
    root: Path,
    config: CaseConfig,
    merged: pd.DataFrame,
    rline: pd.DataFrame,
    weather: Path,
    overlays: dict[str, Path] | None = None,
) -> None:
    """Escreve o conjunto completo em staging. A publicação cabe ao chamador."""
    if not config.georreferencia:
        raise PipelineValidationError("Informe o EPSG e a origem da grade para gerar mapas")
    validate_georeference(config)
    table, hourly = concentration_layers(config, merged, rline)
    wind = hourly_weather(weather, hourly.columns)
    output = root / "mapas"
    output.mkdir()
    try:
        from .atlas import draw_atlas, interactive_map

        road, extra = vector_layers(output, config, table, overlays or {})
        write_raster(output / "estatisticas.tif", config, {key: table[key] for key in VARIABLES})
        write_raster(
            output / "horas.tif",
            config,
            {item["periodo"]: values for item, (_, values) in zip(wind, hourly.items())},
        )
        draw_atlas(output, config, table, road, extra, wind)
        interactive_map(output, config, table, road, extra, hourly, wind)
    except ImportError as error:
        raise PipelineValidationError(
            "Instale o módulo de mapas com pip install -e '.[geo]'"
        ) from error
    metadata = {
        "caso": config.nome,
        "poluente": config.poluente,
        "meteorologia": asdict(config.meteorologia) if config.meteorologia else None,
        "georreferencia": asdict(config.georreferencia),
        "grade": asdict(config.grid),
        "receptores": len(table),
        "bandas_estatisticas": list(VARIABLES),
        "bandas_horarias_rline": wind,
        "diferenca_relativa_pct": "100 × (AERMOD − RLINE) / RLINE. Sem dado quando RLINE = 0.",
        "amostragem": "Centro da célula. Valores dos modelos sem interpolação espacial.",
        "vento": "Origem do vento em graus, referência única do SFC, horas 1–24.",
        "camadas_adicionais": list(extra),
    }
    (output / "metadados.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
