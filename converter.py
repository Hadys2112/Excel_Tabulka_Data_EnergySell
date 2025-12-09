"""Utility for converting CSV market data into a unified Excel layout.

The script normalizes column names and ordering so the Excel output contains
one sheet with the expected columns:

Čas, aFFR +, aFFR -, aFFR rezervace €/MW (marginal), aFFR rezervace €/MW (average),
aFFR aktivace €/MWh, aFFR objem MWh (MW), mFFR +, mFFR -, mFFR rezervace €/MW (standard),
mFFR rezervace €/MW (specific), mFFR aktivace €/MWh, mFFR objem MWh (MW)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, MutableMapping, Sequence

import pandas as pd

# Each output column has a list of candidate input names that might already exist in
# incoming CSV exports. Matching is case-insensitive and ignores surrounding spaces.
COLUMN_MAPPING: Mapping[str, Sequence[str]] = {
    "Čas": ["čas", "cas", "time", "timestamp"],
    "aFFR +": ["affr +", "affr_plus", "affr+", "affr_plus_mw"],
    "aFFR -": ["affr -", "affr_minus", "affr-", "affr_minus_mw"],
    "aFFR rezervace €/MW (marginal)": [
        "affr rezervace marginal",
        "affr_marginal",
        "affr reservation marginal",
    ],
    "aFFR rezervace €/MW (average)": [
        "affr rezervace average",
        "affr_average",
        "affr reservation average",
    ],
    "aFFR aktivace €/MWh": ["affr aktivace", "affr_activation_eur_mwh", "affr activation"],
    "aFFR objem MWh (MW)": ["affr objem", "affr_volume", "affr volume"],
    "mFFR +": ["mffr +", "mffr_plus", "mffr+", "mffr_plus_mw"],
    "mFFR -": ["mffr -", "mffr_minus", "mffr-", "mffr_minus_mw"],
    "mFFR rezervace €/MW (standard)": ["mffr rezervace standard", "mffr_standard"],
    "mFFR rezervace €/MW (specific)": ["mffr rezervace specific", "mffr_specific"],
    "mFFR aktivace €/MWh": ["mffr aktivace", "mffr_activation_eur_mwh", "mffr activation"],
    "mFFR objem MWh (MW)": ["mffr objem", "mffr_volume", "mffr volume"],
}

OUTPUT_COLUMNS: List[str] = list(COLUMN_MAPPING.keys())


def _normalize(name: str) -> str:
    return " ".join(name.strip().lower().split())


def _build_reverse_lookup(mapping: Mapping[str, Sequence[str]]) -> Dict[str, str]:
    reverse: Dict[str, str] = {}
    for target, candidates in mapping.items():
        reverse[_normalize(target)] = target
        for candidate in candidates:
            reverse[_normalize(candidate)] = target
    return reverse


REVERSE_LOOKUP = _build_reverse_lookup(COLUMN_MAPPING)


def map_columns(source_columns: Iterable[str]) -> MutableMapping[str, str]:
    """Return a mapping from source column to target column.

    Raises:
        KeyError: when a source column cannot be mapped to a known target name.
    """
    mapping: MutableMapping[str, str] = {}
    for column in source_columns:
        normalized = _normalize(column)
        if normalized not in REVERSE_LOOKUP:
            raise KeyError(f"Nepodarilo sa namapovať stĺpec '{column}'.")
        mapping[column] = REVERSE_LOOKUP[normalized]
    return mapping


def convert_csv_to_excel(input_csv: Path, output_excel: Path, sheet_name: str = "Data") -> None:
    """Load data from CSV, normalize column names, and export to Excel.

    The output Excel file will contain a single sheet with columns ordered
    according to OUTPUT_COLUMNS. Missing columns raise an informative error
    so the user can adjust the input CSV or update `COLUMN_MAPPING`.
    """
    df = pd.read_csv(input_csv)

    column_map = map_columns(df.columns)
    renamed = df.rename(columns=column_map)

    missing = [col for col in OUTPUT_COLUMNS if col not in renamed.columns]
    if missing:
        missing_list = ", ".join(missing)
        raise ValueError(
            "Vstupné CSV neobsahuje všetky potrebné stĺpce: " f"{missing_list}."
        )

    ordered = renamed.reindex(columns=OUTPUT_COLUMNS)
    output_excel.parent.mkdir(parents=True, exist_ok=True)
    ordered.to_excel(output_excel, index=False, sheet_name=sheet_name)


def parse_args(argv: Sequence[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Prevedie CSV export do Excelu so stĺpcami Čas, aFFR a mFFR "
            "(rezervácie, aktivácie, objemy)."
        )
    )
    parser.add_argument("input_csv", type=Path, help="Cesta k vstupnému CSV súboru")
    parser.add_argument(
        "output_excel",
        type=Path,
        nargs="?",
        default=Path("vystup.xlsx"),
        help="Kam uložiť výsledný Excel (predvolene 'vystup.xlsx')",
    )
    parser.add_argument(
        "--sheet-name",
        default="Data",
        help="Názov listu vo výstupnom Exceli (predvolene 'Data')",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    try:
        convert_csv_to_excel(args.input_csv, args.output_excel, args.sheet_name)
    except (KeyError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
