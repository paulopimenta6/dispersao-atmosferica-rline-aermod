"""Recorte de Copacabana. Convenções de hora e de unidade em docs/BRASIL.md."""

import calendar
from datetime import date
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from .errors import PipelineValidationError
from .generation import generate_case
from .provenance import sha256_file


def _hourly(path, clock, start, count, bounds):
    frame = pd.read_csv(path)
    if not {clock, *bounds}.issubset(frame.columns):
        raise PipelineValidationError(f"Colunas incompletas em {path.name}")
    expected = pd.date_range(start, periods=count, freq="h").strftime("%Y-%m-%dT%H:%M")
    if frame[clock].tolist() != expected.tolist():
        raise PipelineValidationError(f"Confira sequência de horas e fuso em {path.name}")
    for name, (low, high) in bounds.items():
        values = pd.to_numeric(frame[name], errors="coerce")
        if not (np.isfinite(values) & values.between(low, high)).all():
            raise PipelineValidationError(f"Valor inválido em {path.name}, coluna {name}")
        frame[name] = values
    return frame


def _weather(study, day, folder, obs, era):
    station, assumptions = study["estacao"], study["hipoteses"]
    location = f"{-station['longitude']}W {-station['latitude']}S"
    dates = f"{day:%Y/%m/%d} TO {day:%Y/%m/%d}"
    # Registros locais no centro de cada hora. ERA5 cobre os dois extremos UTC.
    lines = []
    for i, row in enumerate(obs.itertuples()):
        height = (era.altura_m[i] + era.altura_m[i + 1]) / 2
        sky = round((era.nuvens_pct[i] + era.nuvens_pct[i + 1]) / 20)
        lines.append(
            f"{day:%d %m %y} {i + 1} {assumptions['altura_sensor_m']} {row.temp_c} "
            f"{row.direcao_graus} {row.velocidade_ms} {height} {sky} {round(row.pressao_hpa * 10)}\n"
        )
    folder.mkdir()
    (folder / "ONSITE.MET").write_text("".join(lines), encoding="ascii")
    (folder / "ONSITE_S1.INP").write_text(
        f"""JOB
    REPORT ONSITE_S1_REPORT.TXT
    MESSAGES ONSITE_S1_MESSAGE.TXT
ONSITE
    DATA ONSITE.MET
    QAOUT ONSITE_QAOUT.TXT
    XDATES {dates}
    LOCATION {station["codigo"]} {location} 0
    READ 1 OSDY OSMO OSYR OSHR HT01 TT01 WD01 WS01 MHGT TSKC PRES
    FORMAT 1 FREE
    THRESHOLD 0.3
""",
        encoding="ascii",
    )
    (folder / "ONSITE_S2.INP").write_text(
        f"""JOB
    REPORT ONSITE_S2_REPORT.RPT
    MESSAGES ONSITE_S2_MESSAGE.TXT
ONSITE
    QAOUT ONSITE_QAOUT.TXT
METPREP
    OUTPUT ONSITE.SFC
    PROFILE ONSITE.PFL
    XDATES {dates}
    LOCATION MYSITE {location} 3
    FREQ_SECT ANNUAL 1
    SECTOR 1 0 360
    SITE_CHAR 1 1 {assumptions["albedo"]} {assumptions["razao_bowen"]} {assumptions["rugosidade_m"]}
""",
        encoding="ascii",
    )


def prepare_copacabana(source: Path, output: Path) -> pd.DataFrame:
    """Prepara as entradas em uma pasta nova e devolve as observações da estação."""
    from pyproj import Transformer

    study = json.loads((source / "estudo.json").read_text(encoding="utf-8"))
    day = date.fromisoformat(study["dia_local"])
    station, inventory = study["estacao"], study["inventario"]
    if inventory["ano"] != day.year:
        raise PipelineValidationError("Ano do inventário diverge da data da estação")
    obs = _hourly(
        source / "monitorar.csv",
        "data_local",
        f"{day} 00:30",
        24,
        {
            "estacao": (station["codigo"], station["codigo"]),
            "co_ppm": (0, np.inf),
            "temp_c": (-30, 50),
            "pressao_hpa": (900, 1099.9),
            "velocidade_ms": (0.3, 50),
            "direcao_graus": (0, 360),
        },
    )
    era = _hourly(
        source / "era5.csv",
        "data_utc",
        f"{day} 03:00",
        25,
        {
            "altura_m": (1, 4000),
            "nuvens_pct": (0, 100),
        },
    )
    x0, y0 = Transformer.from_crs(4326, study["epsg"], always_xy=True).transform(
        station["longitude"], station["latitude"], errcheck=True
    )
    vertices = [
        (round(x - x0, 4), round(y - y0, 4)) for x, y in (inventory["inicio_m"], inventory["fim_m"])
    ]
    length = math.dist(*vertices)
    width = study["hipoteses"]["largura_m"]
    if length <= 0 or width <= 0:
        raise PipelineValidationError("Trecho sem comprimento ou largura positiva")
    seconds = (365 + calendar.isleap(day.year)) * 86400
    config = {
        "schema_version": 1,
        "nome": study["nome"],
        "descricao": f"Contribuição de CO de {inventory['via']} em {day}. Sem fundo urbano.",
        "poluente": "CO",
        "comprimento": length,
        "width": width,
        "qs": inventory["co_t_ano"] * 1e6 / (seconds * length * width),
        "y_rodovia": vertices[0][1],
        "transecto_x": 0,
        "periodos_esperados": 24,
        "grid": {"xini": -100, "xn": 5, "xdelta": 50, "yini": -100, "yn": 5, "ydelta": 50},
        "georreferencia": {
            "epsg": study["epsg"],
            "origem_x_m": x0,
            "origem_y_m": y0,
            "vertices_m": vertices,
            "sintetico": False,
        },
        "meteorologia": {
            "estacao": station["codigo"],
            "ano": day.year,
            "altitude_base_m": study["hipoteses"]["altitude_base_m"],
        },
    }
    output.mkdir(parents=True, exist_ok=False)
    _weather(study, day, output / "meteorology", obs, era)
    case = output / "case"
    case.mkdir()
    path = case / "config.json"
    path.write_text(
        json.dumps(config, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8"
    )
    generate_case(path)
    return obs


def compare_station(obs: pd.DataFrame, hourly: pd.DataFrame, period: pd.DataFrame):
    """Alinha o receptor (0,0) ao MonitorAr por ano, dia juliano e hora final."""
    station = hourly.loc[(hourly.X == 0) & (hourly.Y == 0)]
    times = pd.to_datetime(obs.data_local).dt
    keys = ["Year", "JD", "Hour"]
    pairs = obs.assign(Year=times.year, JD=times.dayofyear, Hour=times.hour + 1).merge(
        station[[*keys, "C"]], how="outer", on=keys, validate="one_to_one"
    )
    if len(pairs) != 24 or pairs[["data_local", "C"]].isna().any().any():
        raise PipelineValidationError("Horas RLINE da estação incompatíveis com o MonitorAr")
    pairs = pairs.rename(columns={"C": "rline_trecho_ug_m3"})
    pairs["co_ambiente_ug_m3"] = (
        pairs.co_ppm * 28.01 * pairs.pressao_hpa * 100 / (8.314462618 * (pairs.temp_c + 273.15))
    )
    pairs["diferenca_ug_m3"] = pairs.rline_trecho_ug_m3 - pairs.co_ambiente_ug_m3
    summary = {
        "interpretacao": "Comparação descritiva. Um trecho sem fundo urbano e CO ambiente total. "
        "Não usar para validação regulatória.",
        "horas": len(pairs),
        "co_ambiente_medio_ug_m3": float(pairs.co_ambiente_ug_m3.mean()),
        "rline_trecho_medio_ug_m3": float(pairs.rline_trecho_ug_m3.mean()),
        "aermod_trecho_periodo_ug_m3": float(
            period.loc[(period.X == 0) & (period.Y == 0), "conc"].item()
        ),
        "diferenca_media_rline_menos_ambiente_ug_m3": float(pairs.diferenca_ug_m3.mean()),
        "diferenca_absoluta_media_ug_m3": float(pairs.diferenca_ug_m3.abs().mean()),
    }
    return pairs, summary


def input_hashes(source: Path):
    return {
        name: sha256_file(source / name) for name in ("estudo.json", "monitorar.csv", "era5.csv")
    }
