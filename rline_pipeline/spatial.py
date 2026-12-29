"""Referencial da grade e importação de eixos viários para os dois modelos."""

from __future__ import annotations

import json
import math
from itertools import pairwise
from pathlib import Path

import numpy as np

from .config import CaseConfig
from .errors import ConfigValidationError, PipelineValidationError

MAP_FILES = (
    "mapas/atlas.png",
    "mapas/atlas.pdf",
    "mapas/superficie_3d.png",
    "mapas/estatisticas.tif",
    "mapas/horas.tif",
    "mapas/receptores.geojson",
    "mapas/rodovia.geojson",
    "mapas/caso.gpkg",
    "mapas/mapa.html",
    "mapas/metadados.json",
)


def projected_crs(epsg: int):
    try:
        from pyproj import CRS
        from pyproj.exceptions import CRSError
    except ImportError as error:
        raise ConfigValidationError(
            "Instale as dependências com pip install -e '.[geo]'"
        ) from error
    try:
        crs = CRS.from_epsg(epsg)
    except CRSError as error:
        raise ConfigValidationError(f"EPSG inválido: {epsg}") from error
    if (
        not crs.is_projected
        or not crs.utm_zone
        or [a.direction for a in crs.axis_info] != ["east", "north"]
        or any(a.unit_conversion_factor != 1 for a in crs.axis_info)
    ):
        raise ConfigValidationError("Escolha um EPSG UTM em metros com eixos leste e norte")
    return crs


def validate_georeference(config: CaseConfig) -> None:
    ref = config.georreferencia
    crs = projected_crs(ref.epsg)
    from pyproj import Transformer
    from pyproj.exceptions import ProjError

    grid = config.grid
    vertices = config.road_vertices
    if ref.vertices_m:
        if any(a == b for a, b in pairwise(vertices)):
            raise ConfigValidationError("vertices_m contém um segmento de comprimento zero")
        length = math.fsum(math.dist(a, b) for a, b in pairwise(vertices))
        if not math.isclose(length, config.comprimento, abs_tol=0.001):
            raise ConfigValidationError("comprimento diverge da soma dos segmentos de vertices_m")
        if vertices[0][1] != config.y_rodovia:
            raise ConfigValidationError("y_rodovia deve ser o Y do primeiro vértice")
        if any(
            not (grid.xini <= x <= grid.xmax and grid.yini <= y <= grid.ymax) for x, y in vertices
        ):
            raise ConfigValidationError("A grade deve abranger todos os vertices_m da via")
    corners = [(x, y) for x in (grid.xini, grid.xmax) for y in (grid.yini, grid.ymax)]
    to_lonlat = Transformer.from_crs(crs, 4326, always_xy=True)
    west, south, east, north = crs.area_of_use.bounds
    for x, y in [*corners, *vertices, (0, 0)]:
        try:
            lon, lat = to_lonlat.transform(ref.origem_x_m + x, ref.origem_y_m + y, errcheck=True)
        except ProjError as error:
            raise ConfigValidationError("Coordenadas inválidas para a projeção") from error
        if not (west <= lon <= east and south <= lat <= north):
            raise ConfigValidationError(f"Origem, via ou grade fora da área de uso EPSG:{ref.epsg}")


def road_distances(config: CaseConfig, x, y):
    """Distância ao eixo finito e ao trecho cuja projeção cai dentro dos extremos."""
    x, y = np.asarray(x), np.asarray(y)
    if not (config.georreferencia and config.georreferencia.vertices_m):
        dx = x - x.clip(0, config.comprimento)
        dy = y - config.y_rodovia
        return np.hypot(dx, dy), np.where(dx == 0, abs(dy), np.inf)
    distance = np.full(x.shape, np.inf)
    projected = np.full(x.shape, np.inf)
    for (x0, y0), (x1, y1) in pairwise(config.road_vertices):
        dx, dy = x1 - x0, y1 - y0
        t = ((x - x0) * dx + (y - y0) * dy) / (dx**2 + dy**2)
        nearest = np.clip(t, 0, 1)
        separation = np.hypot(x - x0 - nearest * dx, y - y0 - nearest * dy)
        distance = np.minimum(distance, separation)
        projected = np.minimum(projected, np.where((t >= 0) & (t <= 1), separation, np.inf))
    return distance, projected


def read_vector(path: Path, *, layer: str | None = None):
    import geopandas as gpd

    if not path.is_file():
        raise PipelineValidationError(f"Arquivo vetorial ausente: {path}")
    try:
        data = gpd.read_file(path, layer=layer, engine="pyogrio")
    except (ValueError, RuntimeError, OSError) as error:
        raise PipelineValidationError(f"Falha ao abrir {path}: {error}") from error
    if data.empty or data.crs is None:
        raise PipelineValidationError(f"Camada vazia ou sem sistema de referência: {path}")
    return data


def import_road(
    template: Path,
    road: Path,
    destination: Path,
    *,
    epsg: int,
    step: float,
    margin: float,
    layer: str | None = None,
    feature: int | None = None,
    synthetic: bool = True,
) -> Path:
    """Cria um caso novo. A geometria projetada fica autocontida no config.json."""
    import tempfile

    from shapely import force_2d, line_merge

    from .config import load_case_config
    from .generation import generate_case

    if destination.exists():
        raise PipelineValidationError(f"Use uma pasta nova para importar a via: {destination}")
    if not (math.isfinite(step) and step > 0 and math.isfinite(margin) and margin > 0):
        raise PipelineValidationError("Passo e margem devem ser positivos e finitos")
    load_case_config(template)
    raw = json.loads(template.read_text(encoding="utf-8"))
    if road.suffix.lower() in {".osm", ".pbf"} and not layer:
        layer = "lines"
    roads = read_vector(road, layer=layer)
    if feature is None and len(roads) != 1:
        raise PipelineValidationError(f"Selecione --feicao entre 0 e {len(roads) - 1}")
    index = 0 if feature is None else feature
    if index < 0 or index >= len(roads):
        raise PipelineValidationError("Índice de feição inexistente")
    geometry = roads.iloc[[index]].to_crs(projected_crs(epsg)).geometry.iloc[0]
    if geometry is None or geometry.geom_type not in {"LineString", "MultiLineString"}:
        raise PipelineValidationError("A via deve ser uma linha")
    line = line_merge(force_2d(geometry))
    if line.geom_type != "LineString" or line.is_empty or not line.is_valid:
        raise PipelineValidationError("Selecione uma via linear contínua e válida")
    x0, y0 = line.coords[0]
    vertices = [(round(x - x0, 3), round(y - y0, 3)) for x, y in line.coords]
    grid = {}
    for axis, values in zip(("x", "y"), zip(*vertices)):
        low = math.floor((min(values) - margin) / step)
        high = math.ceil((max(values) + margin) / step)
        grid.update({axis + "ini": low * step, axis + "n": high - low + 1, axis + "delta": step})
    raw.update(
        nome=destination.name,
        descricao=f"Via importada de {road.name}, feição {index}. Parâmetros de {raw['nome']}.",
        comprimento=math.fsum(math.dist(a, b) for a, b in pairwise(vertices)),
        y_rodovia=0,
        grid=grid,
        transecto_x=0,
        georreferencia={
            "epsg": epsg,
            "origem_x_m": x0,
            "origem_y_m": y0,
            "vertices_m": vertices,
            "sintetico": synthetic,
        },
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        stage = Path(temp) / "caso"
        stage.mkdir()
        config = stage / "config.json"
        config.write_text(
            json.dumps(raw, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
        generate_case(config)
        stage.rename(destination)
    return destination
