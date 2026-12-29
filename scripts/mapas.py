"""Importa uma via para os modelos ou exporta mapas de uma rodada validada."""

from __future__ import annotations

import argparse
import sys
import tempfile
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def parser():
    command = argparse.ArgumentParser(description=__doc__)
    modes = command.add_subparsers(dest="mode", required=True)
    prepare = modes.add_parser(
        "importar", help="Cria config.json, fontes e grade em uma pasta nova"
    )
    prepare.add_argument("via", type=Path, help="GeoJSON, Shapefile, GeoPackage ou extrato OSM")
    prepare.add_argument(
        "--modelo", required=True, type=Path, help="config.json com os parâmetros físicos"
    )
    prepare.add_argument("--saida", required=True, type=Path)
    prepare.add_argument("--epsg", required=True, type=int, help="Código UTM de destino")
    prepare.add_argument("--passo", type=float, default=50, help="Espaçamento em metros")
    prepare.add_argument("--margem", type=float, default=100, help="Margem em metros")
    prepare.add_argument("--camada", help="Camada da via dentro do arquivo")
    prepare.add_argument("--feicao", type=int, help="Índice da linha, iniciando em 0")
    prepare.add_argument(
        "--dados-reais",
        action="store_true",
        help="Declare somente se a via, as emissões e a meteorologia forem reais",
    )

    export = modes.add_parser("exportar", help="Gera mapas usando saídas já existentes")
    export.add_argument("caso", type=Path)
    export.add_argument("--saida", required=True, type=Path, help="Pasta externa ao caso")
    export.add_argument(
        "--epsg", type=int, help="Para posicionamento ilustrativo de uma grade local"
    )
    export.add_argument("--origem", type=float, nargs=2, metavar=("LESTE", "NORTE"))
    export.add_argument(
        "--camada",
        action="append",
        default=[],
        metavar="NOME=ARQUIVO",
        help="Camada de contexto com CRS. Pode ser repetida.",
    )
    return command


def export_case(args):
    from rline_pipeline import GeoReference, PipelineValidationError, load_case_results
    from rline_pipeline._io import publish_file_set
    from rline_pipeline.maps import export_maps
    from rline_pipeline.provenance import (
        BASELINE_MANIFEST_FILENAME,
        RUN_MANIFEST,
        verify_baseline_manifest,
    )
    from rline_pipeline.spatial import MAP_FILES

    case = args.caso.resolve()
    target = args.saida.resolve()
    if target.is_relative_to(case) or case.is_relative_to(target / "mapas"):
        raise PipelineValidationError("Exporte em uma pasta separada do caso de origem")
    options = {}
    if not (case / "config.json").exists():
        from Caso_Pipeline.scripts._pipeline_common import (
            REFERENCE_AERMOD_TITLE,
            REFERENCE_CONFIG,
            REFERENCE_RLINE_METEOROLOGY_PATH,
        )

        options.update(
            config=REFERENCE_CONFIG,
            expected_aermod_title=REFERENCE_AERMOD_TITLE,
            expected_rline_meteorology_path=REFERENCE_RLINE_METEOROLOGY_PATH,
        )
    config, _, hourly, _, merged = load_case_results(case, **options)
    if config.georreferencia:
        if args.epsg is not None or args.origem:
            raise PipelineValidationError("O caso já tem georreferência definida em config.json")
    else:
        if args.epsg is None or not args.origem:
            raise PipelineValidationError("Caso local requer --epsg e --origem LESTE NORTE")
        config = replace(
            config, georreferencia=GeoReference(args.epsg, *args.origem, sintetico=True)
        )
    overlays = {}
    for item in args.camada:
        name, _, path = item.partition("=")
        if not path or name in overlays:
            raise PipelineValidationError("Use --camada nome=arquivo com nomes distintos")
        overlays[name] = Path(path)
    weather = case / "rodada_rline/ONSITE.SFC"
    if (case / BASELINE_MANIFEST_FILENAME).exists() and not (case / RUN_MANIFEST).exists():
        weather = verify_baseline_manifest(case).get("meteorology_sfc", weather)
    with tempfile.TemporaryDirectory(prefix="rline-atlas-") as tmp:
        staging = Path(tmp)
        export_maps(staging, config, merged, hourly, weather, overlays)
        publish_file_set((staging / name, target / name) for name in MAP_FILES)
    return target / "mapas/mapa.html"


def main():
    args = parser().parse_args()
    try:
        if args.mode == "importar":
            from rline_pipeline.spatial import import_road

            path = import_road(
                args.modelo,
                args.via,
                args.saida,
                epsg=args.epsg,
                step=args.passo,
                margin=args.margem,
                layer=args.camada,
                feature=args.feicao,
                synthetic=not args.dados_reais,
            )
            print(f"Caso gerado em {path}")
        else:
            print(f"Mapa gerado em {export_case(args)}")
    except ImportError as error:
        print(f"Instale o módulo de mapas com pip install -e '.[geo]' ({error})", file=sys.stderr)
        return 2
    except (ValueError, OSError, RuntimeError) as error:
        print(f"ERRO: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
