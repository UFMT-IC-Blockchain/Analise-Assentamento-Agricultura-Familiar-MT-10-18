from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import ConnectionPatch
from matplotlib.ticker import MaxNLocator


def ensure_dirs():
    root = Path(__file__).resolve().parents[2]
    data_dir = root / "data"
    images_dir = Path(__file__).resolve().parent / "imagens"
    data_dir.mkdir(parents=True, exist_ok=True)
    images_dir.mkdir(parents=True, exist_ok=True)
    return root, data_dir, images_dir


def cities_xlsx_path(data_dir: Path) -> Path:
    path = data_dir / "cidades_regioes.xlsx"
    if not path.exists():
        raise FileNotFoundError("Arquivo cidades_regioes.xlsx não encontrado em data.")
    return path


def pick_dataset(data_dir: Path) -> Path:
    files = [p for p in data_dir.glob("*.xlsx") if p.name.lower() != "cidades_regioes.xlsx"]
    if not files:
        raise FileNotFoundError("Nenhum arquivo de dados .xlsx encontrado em data.")
    return files[0]


def load_data(dataset_path: Path, cities_xlsx: Path):
    df = pd.read_excel(dataset_path)
    city_map_df = pd.read_excel(cities_xlsx)
    cidade_regiao = dict((str(r["Cidade"]).lower(), int(r["Regiao"])) for _, r in city_map_df.iterrows())
    return df, cidade_regiao


def normalize_sim_nao(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip().str.lower()
    map_vals = {
        "sim": "Sim",
        "s": "Sim",
        "yes": "Sim",
        "y": "Sim",
        "true": "Sim",
        "1": "Sim",
        "não": "Não",
        "nao": "Não",
        "n": "Não",
        "no": "Não",
        "false": "Não",
        "0": "Não",
    }
    return s.map(map_vals)


def normalize_motivos(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip()
    mask_empty = s.isna() | (s == "") | (s.str.lower() == "nan") | (s.str.lower() == "none") | (s.str.lower() == "null")
    s[mask_empty] = "Outro"
    return s

def bar_of_pie(ax_pie, ax_bar, counts_pie, labels_pie, motivos_counts, regiao_label):
    explode = [0.0, 0.12] if counts_pie.get("Não", 0) > 0 else [0.0, 0.0]
    colors_pie = {"Sim": "#4CAF50", "Não": "#F44336"}
    sizes = [counts_pie.get(l, 0) for l in labels_pie]

    wedges, texts, autotexts = ax_pie.pie(
        sizes,
        labels=None,
        autopct=lambda pct: f"{pct:.1f}%" if pct > 0 else "",
        startangle=90,
        explode=explode,
        colors=[colors_pie[l] for l in labels_pie],
        pctdistance=1.15,
    )
    for autotext in autotexts:
        if autotext.get_text() != "":
            autotext.set_color("black")
            autotext.set_fontsize(10)
            autotext.set_bbox(dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3))

    patches = [plt.Rectangle((0, 0), 1, 1, color=colors_pie[l]) for l in labels_pie]
    ax_pie.legend(patches, labels_pie, loc="lower center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=False)

    ax_pie.set_title(f"Região {regiao_label}")

    ax_bar.grid(axis="x", linestyle=":", alpha=0.3)
    ax_bar.set_xlabel("Quantidade de registros (Não)")

    y_labels = list(motivos_counts.index)
    y_pos = np.arange(len(y_labels))
    values = motivos_counts.values
    cmap = plt.get_cmap("tab20")
    bar_colors = [cmap(i / max(1, len(values))) for i in range(len(values))]
    ax_bar.barh(y_pos, values, color=bar_colors)
    ax_bar.set_yticks(y_pos)
    ax_bar.set_yticklabels(y_labels)
    ax_bar.invert_yaxis()

    total_nao = counts_pie.get("Não", 0)
    max_v = int(max(values)) if len(values) > 0 else 0
    margin_const = 3
    margin_units = max(1, int(np.ceil(max_v * 0.12)) + margin_const)
    ax_bar.set_xlim(0, max_v + margin_units)
    ax_bar.xaxis.set_major_locator(MaxNLocator(integer=True))

    if total_nao > 0:
        for i, v in enumerate(values):
            pct = (v / total_nao) * 100 if total_nao else 0
            ax_bar.annotate(
                f"{int(v)} ({pct:.1f}%)",
                xy=(v, i),
                xytext=(6, 0),
                textcoords="offset points",
                ha="left",
                va="center",
                fontsize=9,
                clip_on=True,
            )
    else:
        ax_bar.text(0.5, 0.5, "Sem registros de 'Não'", transform=ax_bar.transAxes, ha="center", va="center")

    if total_nao > 0 and len(wedges) == 2:
        wedge_nao = wedges[labels_pie.index("Não")]
        ang = (wedge_nao.theta2 + wedge_nao.theta1) / 2.0
        x = np.cos(np.deg2rad(ang))
        y = np.sin(np.deg2rad(ang))
        con = ConnectionPatch(
            xyA=(x * wedge_nao.r, y * wedge_nao.r), coordsA=ax_pie.transData,
            xyB=(0, len(y_labels) - 1 if len(y_labels) > 0 else 0), coordsB=ax_bar.transData,
            arrowstyle="-",
            lw=1.2, color="#455A64",
        )
        fig = ax_pie.get_figure()
        fig.add_artist(con)


def run():
    _, data_dir, images_dir = ensure_dirs()
    cities_xlsx = cities_xlsx_path(data_dir)
    dataset_path = pick_dataset(data_dir)
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    idx_cidade = 6
    idx_sim_nao = 25
    idx_motivos = 27

    col_cidade = df.columns[idx_cidade]
    col_sim_nao = df.columns[idx_sim_nao]
    col_motivos = df.columns[idx_motivos]

    df["Região"] = df[col_cidade].astype(str).str.lower().map(cidade_regiao)
    df[col_sim_nao] = normalize_sim_nao(df[col_sim_nao])
    df[col_motivos] = normalize_motivos(df[col_motivos])

    labels_pie = ["Sim", "Não"]

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao) or len(dados_regiao) == 0:
            continue

        counts = dados_regiao[col_sim_nao].value_counts().reindex(labels_pie, fill_value=0)
        dados_nao = dados_regiao[dados_regiao[col_sim_nao] == "Não"]
        motivos_counts = dados_nao[col_motivos].value_counts().sort_values(ascending=False)

        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao

        h = max(6, 1.2 + 0.45 * max(1, len(motivos_counts)))
        fig, (ax_pie, ax_bar) = plt.subplots(1, 2, figsize=(12, h + 0.6), gridspec_kw={"width_ratios": [1, 1.2]}, constrained_layout=True)
        fig.set_constrained_layout_pads(w_pad=0.6, h_pad=0.6, wspace=0.3, hspace=0.2)
        fig.suptitle(f"Pessoa responsável pela propriedade – Região {regiao_label}", fontsize=18, y=0.98)

        bar_of_pie(ax_pie, ax_bar, counts.to_dict(), labels_pie, motivos_counts, regiao_label)
        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            fig.text(0.5, 0.01, f"Cidades com registros contabilizados na região {regiao_label} - {cidades_legenda_text}", ha='center', va='bottom', fontsize=10)

        fig_path = images_dir / f"regiao_{regiao_label}.png"
        fig.savefig(fig_path, dpi=400, bbox_inches="tight", pad_inches=0.5)
        plt.close(fig)


if __name__ == "__main__":
    run()
