"""Executa os três modelos e compara a contribuição do trecho com o CO ambiente."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from rline_pipeline import PipelineValidationError, load_case_results  # noqa: E402
from rline_pipeline._io import atomic_write_text  # noqa: E402
from rline_pipeline.brazil import compare_station, input_hashes, prepare_copacabana  # noqa: E402
from rline_pipeline.provenance import RUN_MANIFEST, sha256_file, verify_run_manifest  # noqa: E402


def run(output):
    source = ROOT / "dados/brasil/copacabana"
    inputs = input_hashes(source)
    observations = prepare_copacabana(source, output)
    case, met = output / "case", output / "meteorology"
    env = dict(os.environ, DIR_DADOS_AERMET=str(met))
    for script, folder in (("run_aermet.sh", met), ("run_caso.sh", case)):
        subprocess.run(["bash", ROOT / "scripts" / script, folder], env=env, check=True)
    if input_hashes(source) != inputs:
        raise PipelineValidationError("Os dados de origem mudaram durante a execução")
    seal = verify_run_manifest(case)
    for name in ("ONSITE.SFC", "ONSITE.PFL"):
        if sha256_file(met / name) != seal["files"][f"rodada_aermod/{name}"]:
            raise PipelineValidationError(f"A meteorologia do caso diverge de {name}")
    _, aermod, hourly, _, _ = load_case_results(case)
    pairs, summary = compare_station(observations, hourly, aermod)
    csv_path = atomic_write_text(output / "comparacao.csv", pairs.to_csv(index=False))
    summary["fontes_sha256"] = inputs
    summary["manifesto_sha256"] = sha256_file(case / RUN_MANIFEST)
    summary["comparacao_csv_sha256"] = sha256_file(csv_path)
    summary["avisos"] = (
        (case / "resumo.txt")
        .read_text(encoding="utf-8")
        .split("Avisos AERMOD")[-1]
        .strip()
        .splitlines()
    )
    report = atomic_write_text(
        output / "comparacao.json",
        json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False) + "\n",
    )
    print(summary["interpretacao"])
    print(f"Relatório em {report}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, required=True, help="Nova pasta para esta execução")
    args = parser.parse_args()
    try:
        run(args.saida.resolve())
    except FileExistsError:
        parser.error("Destino existente. Escolha uma pasta nova com --saida ou BRASIL_DIR.")
    except (OSError, ValueError, ImportError, KeyError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
