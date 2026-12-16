"""Verify the archived dashboard and generate a compact validation artifact."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "reproduce" / "out2"
PUBLIC_FILES = (
    "checks",
    "departments",
    "monthly",
    "occdept",
    "occupations",
    "quartiles",
    "totals",
    "trend",
)


def verify_published_files():
    for name in PUBLIC_FILES:
        generated = OUT / "dash" / f"{name}.csv"
        published = ROOT / "data" / f"{name}.csv"
        if generated.read_bytes() != published.read_bytes():
            raise SystemExit(f"Published baseline mismatch: {name}.csv")
        print(f"PASS: {name}.csv")


def verify_tables():
    occupations = pd.read_csv(
        OUT / "dash" / "occupations.csv", dtype={"occ": str}
    )
    timing = pd.read_csv(
        ROOT / "data" / "timing_sensitivity.csv", dtype={"occ": str}
    )

    assert len(occupations) == 236 and occupations.occ.is_unique
    assert len(timing) == 711
    assert not timing.duplicated(["year", "scope", "occ"]).any()

    indexed = occupations.set_index("occ")
    for year in (2024, 2025, 2026):
        groups = timing[
            (timing.year == year)
            & (timing.scope == "Large occupational group")
        ]
        assert set(groups.occ) == set(occupations.occ)
        count_columns = [
            "report_hires",
            "report_exits",
            "effective_hires",
            "effective_exits",
        ]
        assert (groups[count_columns] >= 0).all().all()
        aligned = indexed.loc[groups.occ]
        suffix = str(year)[-2:]
        assert (
            aligned[f"hires{suffix}"].to_numpy()
            == groups.report_hires.to_numpy()
        ).all()
        assert (
            aligned[f"exits{suffix}"].to_numpy()
            == groups.report_exits.to_numpy()
        ).all()

    return occupations, timing


def write_summary(occupations, timing):
    totals = pd.read_csv(OUT / "dash" / "totals.csv")
    groups_2026 = timing[
        (timing.year == 2026)
        & (timing.scope == "Large occupational group")
    ]
    changes = (
        (groups_2026.report_hires >= groups_2026.report_exits)
        != (groups_2026.effective_hires >= groups_2026.effective_exits)
    ).sum()

    lines = [
        "# Generated archived-release validation summary",
        "",
        "Fixed October 2026 release; this is not a live OPM update.",
        "",
        f"- Large occupational groups: {len(occupations)}",
        (
            "- Groups below October 2024 employment: "
            f"{(occupations.n26 < occupations.n24).sum()}"
        ),
        (
            "- Groups changing hires-versus-exits classification in 2026: "
            f"{changes}"
        ),
        "",
        "| Period | Report hires / exits | Effective hires / exits |",
        "|---|---:|---:|",
    ]
    workforce = timing[timing.scope == "OPM-covered workforce"]
    for row in workforce.itertuples():
        lines.append(
            f"| {row.year} | {row.report_hires:,} / {row.report_exits:,} "
            f"| {row.effective_hires:,} / {row.effective_exits:,} |"
        )
    lines += [
        "",
        (
            "Effective-date 2026 figures are provisional. Timing counts are "
            "read from the published table; raw-source reproduction is a "
            "separate check."
        ),
    ]
    (OUT / "release_summary.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(totals.snapshot, totals.employment)
    ax.set(
        title="OPM-covered employment (archived release)",
        ylabel="Employees",
    )
    ax.ticklabel_format(axis="y", style="plain")
    fig.tight_layout()
    fig.savefig(OUT / "employment_summary.png", dpi=150)
    plt.close(fig)
    print("PASS: validation summary and chart generated")


if __name__ == "__main__":
    verify_published_files()
    occupation_table, timing_table = verify_tables()
    write_summary(occupation_table, timing_table)
