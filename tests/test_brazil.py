"""Entradas de Copacabana e pareamento independente da ordem dos resultados."""

from dataclasses import replace
import json
from pathlib import Path
import shutil

import pandas as pd
import pytest

from rline_pipeline import MeteorologyConfig, PipelineValidationError, load_case_config
from rline_pipeline.brazil import compare_station, input_hashes, prepare_copacabana
from rline_pipeline.parsing import parse_rline_meteorology_periods

SOURCE = Path(__file__).resolve().parents[1] / "dados/brasil/copacabana"
MET = MeteorologyConfig(1, 2013, 0)


@pytest.mark.parametrize(
    "change, reason",
    [
        ({"estacao": 2}, "OS_ID"),
        ({"ano": 1988}, "Ano do SFC"),
    ],
)
def test_sfc_matches_declared_station_and_year(tmp_path, change, reason):
    surface = tmp_path / "ONSITE.SFC"
    surface.write_text("OS_ID: 0001 VERSION: 26135\n2013 7 2 183 1\n")
    assert parse_rline_meteorology_periods(surface, expected=MET) == {(2013, 183, 1)}
    with pytest.raises(PipelineValidationError, match=reason):
        parse_rline_meteorology_periods(surface, expected=replace(MET, **change))


def test_copacabana_mass_balance_and_periods(tmp_path):
    pytest.importorskip("pyproj")
    output = tmp_path / "rio"
    obs = prepare_copacabana(SOURCE, output)
    config = load_case_config(output / "case/config.json")
    assert config.meteorologia == MET and config.poluente == "CO"
    assert config.georreferencia.origem_x_m == pytest.approx(686537.013, abs=0.001)
    assert config.georreferencia.origem_y_m == pytest.approx(7459198.403, abs=0.001)
    assert config.emissao_rline * config.comprimento * (365 * 86400) == pytest.approx(710000)
    control = (output / "case/controles_aermod/RLINE_TEST.INP").read_text()
    assert "SITEDATA   1  2013" in control and "POLLUTID   CO" in control
    rows = (output / "meteorology/ONSITE.MET").read_text().splitlines()
    assert len(rows) == 24
    assert rows[0].split() == "02 07 13 1 10 20.98 99.67 0.83 655.0 10 10182".split()
    assert rows[-1].split()[3] == "24"
    assert len(input_hashes(SOURCE)) == 3
    with pytest.raises(FileExistsError):
        prepare_copacabana(SOURCE, output)
    hourly = pd.DataFrame(dict(X=0, Y=0, Year=2013, JD=183, Hour=range(1, 25), C=range(24)))
    period = pd.DataFrame({"X": [0, 10], "Y": [0, 0], "conc": [8.0, 18.0]})
    pairs, summary = compare_station(obs, hourly.iloc[::-1], period)
    assert pairs.rline_trecho_ug_m3.tolist() == list(range(24))
    assert pairs.co_ambiente_ug_m3[0] == pytest.approx(23.325127)
    assert pairs.co_ambiente_ug_m3[1] == 0 and pairs.diferenca_ug_m3[1] == 1
    assert summary["aermod_trecho_periodo_ug_m3"] == 8
    assert summary["rline_trecho_medio_ug_m3"] == 11.5
    with pytest.raises(PipelineValidationError, match="Horas RLINE"):
        compare_station(obs, hourly.assign(JD=184), period)


@pytest.mark.parametrize(
    "file, before, after, reason",
    [
        ("estudo.json", '"ano": 2013', '"ano": 2014', "inventário"),
        ("estudo.json", '"largura_m": 12', '"largura_m": 0', "largura"),
        ("era5.csv", "T03:00", "T04:00", "fuso"),
        ("era5.csv", "620.0", "nan", "altura_m"),
        ("monitorar.csv", "pressao_hpa", "pressao", "Colunas"),
        ("monitorar.csv", "3218257,1,", "3218257,2,", "estacao"),
        ("monitorar.csv", "0.02", "-1", "co_ppm"),
    ],
)
def test_reject_invalid_observations_before_writing(tmp_path, file, before, after, reason):
    pytest.importorskip("pyproj")
    source = shutil.copytree(SOURCE, tmp_path / "data")
    path = source / file
    path.write_text(path.read_text().replace(before, after, 1))
    with pytest.raises(PipelineValidationError, match=reason):
        prepare_copacabana(source, tmp_path / "output")
    assert not (tmp_path / "output").exists()


def test_station_required_for_real_data(tmp_path):
    pytest.importorskip("pyproj")
    template = SOURCE.parents[2] / "casos/caso1_referencia/config.json"
    config = json.loads(template.read_text())
    config["georreferencia"] = dict(
        epsg=31983, origem_x_m=333000, origem_y_m=7395000, sintetico=False
    )
    path = tmp_path / "config.json"
    path.write_text(json.dumps(config))
    with pytest.raises(PipelineValidationError, match="meteorologia"):
        load_case_config(path)
