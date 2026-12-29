from pathlib import Path
import shutil

import numpy as np
import pandas as pd
import pytest

from rline_pipeline.field import export_field_comparisons
from rline_pipeline.errors import PipelineValidationError


def test_archived_field_comparisons(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1] / "RLINE_v1_2.Evaluation_Data/Evaluation_data"
    report = export_field_comparisons(root, tmp_path)
    results = report["experiments"]
    assert (tmp_path / "campo.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n")
    assert [
        (r["rows"], r["paired"], r["missing_observed"], r["date_mismatch"])
        for r in results.values()
    ] == [(392, 360, 11, 21), (217, 212, 5, 0), (1248, 1248, 0, 0)]
    cal = pd.read_csv(tmp_path / "caltrans.csv")
    assert cal.iloc[0].modelado == pytest.approx(61.1112228)
    assert cal.iloc[6].observado == (2662 + 3384 + 2909 + 2516) / 4
    assert cal.loc[~cal.data_compativel, "periodo"].unique().tolist() == [38, 39, 40]
    assert not cal.loc[~cal.data_compativel, "incluido"].any()
    assert cal.loc[cal.observado.eq(0), "incluido"].any()
    idaho = pd.read_csv(tmp_path / "idaho-falls.csv")
    first = idaho[idaho.incluido].iloc[0]
    assert first.observado == 7.576
    assert first.modelado == pytest.approx(6.8960674157)
    ral = pd.read_csv(tmp_path / "raleigh.csv")
    assert ral.iloc[0].modelado == pytest.approx(202.375088806)
    assert ral.iloc[0].observado == pytest.approx(175.99425)
    assert ral.iloc[:6].intervalo_na_hora.tolist() == [1, 1, 2, 2, 3, 3]
    assert ral.iloc[:2].estacao.tolist() == ["ORS1", "ORS2"]
    assert "README_RLINE_Raleigh.pdf" in results["raleigh"]["inputs_sha256"]


def test_field_plot_includes_zeros_and_uses_csv_selection(tmp_path, monkeypatch):
    from rline_pipeline import plotting

    frame = pd.DataFrame({"observado": [0, 1, 99], "modelado": [2, 0, 0],
                          "incluido": [True, True, False]})
    frame.to_csv(tmp_path / "caltrans.csv", index=False)
    frame.assign(incluido=False).to_csv(tmp_path / "raleigh.csv", index=False)
    records = {"caltrans": dict(species="SF6", unit="ppt", mean_bias=0.5, mean_absolute_error=1.5),
               "raleigh": dict(species="NO", unit="ppb", mean_bias=None, mean_absolute_error=None)}

    def check_figure(figure, _destination):
        cal, ral = figure.axes
        figure.canvas.draw()
        renderer = figure.canvas.get_renderer()
        for axis in figure.axes:
            assert axis.xaxis.label.get_window_extent(renderer).y0 >= 0
            assert axis.title.get_window_extent(renderer).y1 < figure._suptitle.get_window_extent(renderer).y0
        np.testing.assert_array_equal(cal.collections[0].get_offsets(), [[0, 2], [1, 0]])
        assert cal.get_xscale() == cal.get_yscale() == "linear"
        assert cal.get_xlim() == cal.get_ylim()
        assert "2/3" in cal.get_title() and "0/3" in ral.get_title()
        assert "Viés 0.500 ppt" in cal.get_xlabel()
        assert "Erro absoluto médio 1.500 ppt" in cal.get_xlabel()
        assert not ral.collections and "indisponível" in ral.get_xlabel()

    monkeypatch.setattr(plotting, "_save_figure", check_figure)
    plotting.render_field_plot(tmp_path, records, tmp_path / "campo.png")


def test_negative_group_cannot_be_masked_by_other_traffic_direction(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1] / "RLINE_v1_2.Evaluation_Data/Evaluation_data"
    inputs = tmp_path / "inputs"
    shutil.copytree(root / "CALTRANS_RLINE", inputs / "CALTRANS_RLINE")
    modeled = inputs / "CALTRANS_RLINE/CALTRANS99_Output.csv"
    modeled.write_text(modeled.read_text().replace("0.963721E+04", "-99.000", 1))
    output = tmp_path / "report"
    with pytest.raises(PipelineValidationError, match="negativo"):
        export_field_comparisons(inputs, output)
    assert not output.exists()
