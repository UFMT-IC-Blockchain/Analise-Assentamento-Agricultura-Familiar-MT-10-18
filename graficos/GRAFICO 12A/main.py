from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import ConnectionPatch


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


def normalize_programas(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip()
    mask_empty = s.isna() | (s == "") | (s.str.lower() == "nan") | (s.str.lower() == "none") | (s.str.lower() == "null")
    s[mask_empty] = "Outro"
    s_lower = s.str.lower()
    s[s_lower == "other"] = "Outros"
    return s


def split_items(series: pd.Series) -> pd.Series:
    s = series.astype(str)
    items = s.str.split(",").explode().str.strip()
    items = items[items.notna() & (items != "")]
    items_lower = items.str.lower()
    items.loc[items_lower == "other"] = "Outros"
    return items


def run():
    _, data_dir, images_dir = ensure_dirs()
    cities_xlsx = cities_xlsx_path(data_dir)
    dataset_path = pick_dataset(data_dir)
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    idx_cidade = 6
    idx_sim_nao = 28
    idx_programas = 29

    col_cidade = df.columns[idx_cidade]
    col_sim_nao = df.columns[idx_sim_nao]
    col_programas = df.columns[idx_programas]

    df["Região"] = df[col_cidade].astype(str).str.lower().map(cidade_regiao)
    df[col_sim_nao] = normalize_sim_nao(df[col_sim_nao])
    df[col_programas] = normalize_programas(df[col_programas])

    labels = ["Sim", "Não"]
    colors = {"Sim": "#4CAF50", "Não": "#F44336"}

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao) or len(dados_regiao) == 0:
            continue

        counts = dados_regiao[col_sim_nao].value_counts().reindex(labels, fill_value=0)
        dados_sim = dados_regiao[dados_regiao[col_sim_nao] == "Sim"]
        programas_items = split_items(dados_sim[col_programas])
        programas_counts = programas_items.value_counts().sort_values(ascending=False)

        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao

        h = max(6, 1.2 + 0.40 * max(1, len(programas_counts)))
        fig, (ax_bar, ax_pie) = plt.subplots(1, 2, figsize=(12, h + 0.6), gridspec_kw={"width_ratios": [1, 1.2]}, constrained_layout=True)
        fig.set_constrained_layout_pads(w_pad=0.6, h_pad=0.6, wspace=0.3, hspace=0.2)
        fig.suptitle(f"Auxílio governamental – Região {regiao_label}", fontsize=18, y=0.98)

        x = np.arange(len(labels))
        vals = [counts.get(l, 0) for l in labels]
        bar_colors = [colors[l] for l in labels]
        ax_bar.bar(x, vals, color=bar_colors)
        ax_bar.set_xticks(x)
        ax_bar.set_xticklabels(labels)
        ax_bar.set_ylabel("Quantidade de registros")
        ax_bar.grid(axis="y", linestyle=":", alpha=0.3)
        ymax = max(vals) if len(vals) > 0 else 0
        headroom = max(1, int(np.ceil(ymax * 0.2)))
        ax_bar.set_ylim(0, ymax + headroom)

        total = sum(vals)
        for i, v in enumerate(vals):
            pct = (v / total) * 100 if total else 0
            ax_bar.annotate(
                f"{int(v)} ({pct:.1f}%)",
                xy=(i, v),
                xytext=(0, 6),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=10,
            )

        categorias = list(programas_counts.index)
        valores = programas_counts.values
        n = len(categorias)
        cmap = plt.get_cmap("tab20")
        pie_colors = [cmap(i / max(1, n)) for i in range(n)]
        wedges, texts, autotexts = ax_pie.pie(
            valores,
            labels=None,
            autopct=lambda pct: f"{pct:.1f}%" if pct > 0 else "",
            startangle=90,
            colors=pie_colors,
            pctdistance=0.80,
        )

        for autotext in autotexts:
            if autotext.get_text() != "":
                autotext.set_color("black")
                autotext.set_fontsize(10)
                autotext.set_bbox(dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3))

        ax_pie.set_title("Detalhamento do 'Sim'", fontsize=12)

        patches = [plt.Rectangle((0, 0), 1, 1, color=pie_colors[i]) for i in range(n)]
        fig.legend(
            patches,
            categorias,
            loc="lower center",
            bbox_to_anchor=(0.5, 0.06),
            ncol=min(n, 4),
            fontsize=11,
            frameon=False,
        )
        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            fig.text(0.5, 0.01, f"Cidades com registros contabilizados na região {regiao_label} - {cidades_legenda_text}", ha='center', va='bottom', fontsize=10)

        if counts.get("Sim", 0) > 0 and len(wedges) > 0:
            bx = x[labels.index("Sim")]
            by = vals[labels.index("Sim")]
            ang = (wedges[0].theta2 + wedges[0].theta1) / 2.0
            cx = np.cos(np.deg2rad(ang))
            cy = np.sin(np.deg2rad(ang))
            con = ConnectionPatch(
                xyA=(bx, by), coordsA=ax_bar.transData,
                xyB=(cx * wedges[0].r, cy * wedges[0].r), coordsB=ax_pie.transData,
                arrowstyle="-",
                lw=1.2, color="#455A64",
            )
            fig.add_artist(con)

        fig_path = images_dir / f"regiao_{regiao_label}.png"
        fig.savefig(fig_path, dpi=500, bbox_inches="tight", pad_inches=0.6)
        plt.close(fig)


if __name__ == "__main__":
    run()
