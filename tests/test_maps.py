"""Regressões para a orientação da grade, dados horários e entradas viárias."""

import json
import re
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from PIL import Image

from rline_pipeline import (
    GeoReference,
    GridConfig,
    PipelineValidationError,
    generate_case,
    load_case_config,
    merge_one_to_one,
    validate_case_config,
)
from rline_pipeline.generation import validate_generated_case_inputs
from rline_pipeline.maps import VARIABLES, export_maps, hourly_weather
from rline_pipeline.provenance import _RUN_FILES, verify_run_manifest, write_run_seal
from rline_pipeline.spatial import MAP_FILES, import_road, road_distances

gpd = pytest.importorskip("geopandas")
rasterio = pytest.importorskip("rasterio")
pytest.importorskip("folium")

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "casos/caso1_referencia/config.json"
REFERENCE = GeoReference(31983, 333000, 7395000, True)


@pytest.mark.parametrize(
    "changes",
    [
        {"epsg": 4326},
        {"epsg": 3857},
        {"epsg": 999999},
        {"origem_x_m": -46.6, "origem_y_m": -23.5},
        {"vertices_m": ((0, 0), (0, 0))},
        {"vertices_m": ((0, 0), (5, 30))},
    ],
)
def test_geo_requires_consistent_projected_inputs(changes):
    config = replace(load_case_config(TEMPLATE), georreferencia=replace(REFERENCE, **changes))
    with pytest.raises(PipelineValidationError):
        validate_case_config(config)


def test_import_preserves_segments_and_changes_in_origin_invalidate_maps(tmp_path):
    case = import_road(
        TEMPLATE,
        ROOT / "docs/exemplos/via-sintetica.geojson",
        tmp_path / "curva",
        epsg=31983,
        step=50,
        margin=40,
    )
    config = load_case_config(case / "config.json")
    validate_generated_case_inputs(case, config)
    assert len(config.road_vertices) == 3
    np.testing.assert_allclose(config.fim_rodovia, (132.969, -20.635), atol=0.002)
    assert config.grid.numero_receptores == 30
    assert (case / "controles_aermod/RLINE_TEST.INP").read_text().count("LOCATION") == 2
    assert (case / "rodada_rline/Source_Road.txt").read_text().count("HWY ") == 2
    distance, projected = road_distances(config, [-10, 0], [0, 0])
    np.testing.assert_allclose(distance, [10, 0])
    assert not np.isfinite(projected[0]) and projected[1] == 0
    (case / "mapas").mkdir()
    (case / "mapas/metadados.json").write_text("{}")
    (case / "mapas/mapa.html").write_text("old")
    raw = json.loads((case / "config.json").read_text())
    raw["georreferencia"]["origem_x_m"] += 100
    (case / "config.json").write_text(json.dumps(raw))
    generate_case(case / "config.json")
    assert not (case / "mapas/mapa.html").exists()


def test_import_requires_unique_continuous_road_and_safe_destination(tmp_path):
    from shapely.geometry import LineString, MultiLineString, Point

    path = tmp_path / "roads.geojson"
    lines = [LineString([(0, 0), (0, 1)]), LineString([(2, 2), (2, 3)])]
    gpd.GeoDataFrame(geometry=[Point(1, 1), MultiLineString(lines)], crs=4326).to_file(path)
    output = tmp_path / "case"
    for options, reason in [
        ({}, "Selecione --feicao"),
        ({"feature": 2}, "inexistente"),
        ({"feature": 0}, "uma linha"),
        ({"feature": 1}, "contínua"),
        ({"margin": 0}, "positivos"),
    ]:
        parameters = {"epsg": 31983, "step": 50, "margin": 40, **options}
        with pytest.raises(PipelineValidationError, match=reason):
            import_road(TEMPLATE, path, output, **parameters)
    assert not output.exists()
    with pytest.raises(PipelineValidationError, match="pasta nova"):
        import_road(TEMPLATE, path, tmp_path, epsg=31983, step=50, margin=40)


def test_missing_or_misaligned_wind_cannot_be_published(tmp_path):
    weather = tmp_path / "short.SFC"
    weather.write_text("header\n1988 3 1 61 1\n")
    with pytest.raises(PipelineValidationError, match="divergentes"):
        hourly_weather(weather, [(1988, 61, 2)])
    with pytest.raises(PipelineValidationError, match="Vento ausente"):
        hourly_weather(weather, [(1988, 61, 1)])


def test_export_aligns_points_rasters_periods_and_zero_denominators(tmp_path):
    config = replace(
        load_case_config(TEMPLATE),
        georreferencia=REFERENCE,
        grid=GridConfig(0, 2, 40, -10, 2, 20),
        comprimento=40,
        transecto_x=0,
        periodos_esperados=2,
    )
    points = pd.DataFrame({"X": [0, 40, 0, 40], "Y": [-10, -10, 10, 10]})
    first, second = [0, 2, 4, 6], [0, 6, 8, 10]
    rline = pd.concat(
        [
            points.assign(Year=1988, JD=61, Hour=hour, C=values)
            for hour, values in [(2, second), (1, first)]
        ]
    )
    merged = merge_one_to_one(points.assign(conc=[1, 2, 7, 8]), points.assign(C=[0, 4, 6, 8]))
    weather = tmp_path / "wind.SFC"
    weather.write_text(
        "header\n1988 3 1 61 2 " + "0 " * 10 + "2.5 180\n1988 3 1 61 1 " + "0 " * 10 + "0 999\n"
    )
    context = tmp_path / "school.geojson"
    gpd.GeoDataFrame(geometry=gpd.points_from_xy([333010], [7395001]), crs=31983).to_crs(
        4326
    ).to_file(context)
    export_maps(tmp_path, config, merged.iloc[::-1], rline, weather, {"escolas": context})
    output = tmp_path / "mapas"
    pdf = (output / "atlas.pdf").read_bytes()
    assert pdf.startswith(b"%PDF-") and len(re.findall(rb"/Type\s*/Page\b", pdf)) == 3
    for name in ("atlas.png", "superficie_3d.png"):
        with Image.open(output / name) as picture:
            assert picture.format == "PNG" and min(picture.size) > 500
            picture.verify()
    with rasterio.open(output / "estatisticas.tif") as raster:
        assert raster.crs.to_epsg() == 31983
        assert raster.descriptions == tuple(VARIABLES)
        assert raster.xy(0, 0) == (333000, 7395010)
        assert raster.xy(1, 1) == (333040, 7394990)
        np.testing.assert_allclose(raster.read(2), [[6, 8], [0, 4]])
        np.testing.assert_allclose(raster.read(5), [[7.8, 9.8], [0, 5.8]])
        assert np.isnan(raster.read(9)[1, 0])
        assert raster.read(9)[1, 1] == -50
    with rasterio.open(output / "horas.tif") as raster:
        assert raster.descriptions == ("1988-03-01 H01", "1988-03-01 H02")
        np.testing.assert_allclose(raster.read(1), [[4, 6], [0, 2]])
    metadata = json.loads((output / "metadados.json").read_text())
    assert metadata["bandas_horarias_rline"][0]["direcao_de_graus"] is None
    assert metadata["bandas_horarias_rline"][1]["velocidade_m_s"] == 2.5
    assert len(gpd.read_file(output / "caso.gpkg", layer="escolas")) == 1
    assert gpd.read_file(output / "receptores.geojson").crs.to_epsg() == 4326
    assert gpd.read_file(output / "caso.gpkg", layer="rodovia").rline_g_s[0] == pytest.approx(0.8)
    html = (output / "mapa.html").read_text()
    assert "escolas" in html and "H02" in html and "Dados sintéticos" in html
    for name in _RUN_FILES | {"config.json"}:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(name)
    write_run_seal(tmp_path, weather)
    assert set(MAP_FILES) <= verify_run_manifest(tmp_path)["files"].keys()
    (output / "horas.tif").write_bytes(b"changed")
    with pytest.raises(PipelineValidationError, match="horas.tif"):
        verify_run_manifest(tmp_path)
