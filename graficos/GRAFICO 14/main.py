from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import ConnectionPatch
import textwrap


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


def normalize_sim_nao_fuzzy(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip().str.lower()
    sim_mask = s.str.startswith("sim") | s.isin(["s", "y", "yes", "true", "1"])
    nao_mask = s.str.startswith("não") | s.str.startswith("nao") | s.isin(["n", "no", "false", "0"])
    out = pd.Series(index=s.index, dtype=object)
    out[sim_mask] = "Sim"
    out[nao_mask] = "Não"
    return out

def split_items(series: pd.Series) -> pd.Series:
    s = series.astype(str)
    items = s.str.split(",").explode().str.strip()
    items = items[items.notna() & (items != "")]
    return items


def run():
    _, data_dir, images_dir = ensure_dirs()
    cities_xlsx = cities_xlsx_path(data_dir)
    dataset_path = pick_dataset(data_dir)
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    idx_cidade = 6
    idx_eletrificacao = 32
    idx_solar = 33
    idx_meios = 34

    col_cidade = df.columns[idx_cidade]
    col_eletrificacao = df.columns[idx_eletrificacao]
    col_solar = df.columns[idx_solar]
    col_meios = df.columns[idx_meios]

    df["Região"] = df[col_cidade].astype(str).str.lower().map(cidade_regiao)
    df[col_eletrificacao] = normalize_sim_nao(df[col_eletrificacao])
    # Não normalizar as opções de energia solar; usar categorias originais da planilha

    labels = ["Sim", "Não"]
    colors = {"Sim": "#4CAF50", "Não": "#F44336"}

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao) or len(dados_regiao) == 0:
            continue

        counts_eletr = dados_regiao[col_eletrificacao].value_counts().reindex(labels, fill_value=0)
        dados_eletr = dados_regiao[dados_regiao[col_eletrificacao] == "Sim"]
        solar_counts = dados_eletr[col_solar].value_counts().reindex(labels, fill_value=0)

        meios_items = split_items(dados_regiao[col_meios])
        contagem_meios = meios_items.value_counts().sort_values(ascending=False)

        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao

        h = max(6, 1.2 + 0.35 * max(1, len(contagem_meios)))
        fig, (ax_bar, ax_pie_solar, ax_pie_meios) = plt.subplots(
            1,
            3,
            figsize=(16, h),
            gridspec_kw={"width_ratios": [1.0, 1.0, 1.0]},
            constrained_layout=True,
        )
        fig.set_constrained_layout_pads(w_pad=0.6, h_pad=0.6, wspace=0.3, hspace=0.2)
        fig.suptitle(f"Energia e comunicação – Região {regiao_label}", fontsize=18, y=0.98)

        x = np.arange(len(labels))
        vals = [int(counts_eletr.get(l, 0)) for l in labels]
        bar_colors = [colors[l] for l in labels]
        ax_bar.bar(x, vals, color=bar_colors)
        ax_bar.set_xticks(x)
        ax_bar.set_xticklabels(labels)
        ax_bar.set_ylabel("Quantidade de registros")
        ax_bar.set_title("Eletrificação", fontsize=12)
        ax_bar.grid(axis="y", linestyle=":", alpha=0.3)
        ymax = max(vals) if len(vals) > 0 else 0
        headroom = max(1, int(np.ceil(ymax * 0.2)))
        ax_bar.set_ylim(0, ymax + headroom)

        total_eletr = sum(vals)
        for i, v in enumerate(vals):
            pct = (v / total_eletr) * 100 if total_eletr else 0
            ax_bar.annotate(
                f"{int(v)} ({pct:.1f}%)",
                xy=(i, v),
                xytext=(0, 6),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=10,
            )

        # Contar categorias originais de energia solar apenas entre quem tem eletrificação "Sim"
        s_solar_orig = dados_eletr[col_solar].astype(str)
        s_solar_valid = s_solar_orig[s_solar_orig.str.lower() != "nan"]
        contagem_solar = s_solar_valid.value_counts().sort_values(ascending=False)
        categorias_solar = list(contagem_solar.index)
        valores_solar = contagem_solar.values
        n_solar = len(categorias_solar)
        if n_solar > 0:
            cmap_solar = plt.get_cmap("Pastel2")
            solar_colors = [cmap_solar(i / max(1, n_solar)) for i in range(n_solar)]
            wedges_solar, texts_solar, autotexts_solar = ax_pie_solar.pie(
                valores_solar,
                labels=None,
                autopct=lambda pct: f"{pct:.1f}%" if pct > 0 else "",
                startangle=90,
                colors=solar_colors,
                pctdistance=0.80,
            )
            for autotext in autotexts_solar:
                if autotext.get_text() != "":
                    autotext.set_color("black")
                    autotext.set_fontsize(10)
                    autotext.set_bbox(dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3))
            patches_solar = [plt.Rectangle((0, 0), 1, 1, color=solar_colors[i]) for i in range(n_solar)]
            categorias_solar_wrapped = [textwrap.fill(str(lbl), width=22, break_long_words=False) for lbl in categorias_solar]
            ax_pie_solar.legend(
                patches_solar,
                categorias_solar_wrapped,
                loc="upper center",
                bbox_to_anchor=(0.5, -0.18),
                ncol=1,
                fontsize=11,
                frameon=False,
            )
            ax_pie_solar.set_title("Energia solar (no 'Sim')", fontsize=12)
            bx = x[labels.index("Sim")]
            by = vals[labels.index("Sim")]
            r_solar = wedges_solar[0].r if len(wedges_solar) > 0 else 1.0
            angB = 165.0
            cx = np.cos(np.deg2rad(angB))
            cy = np.sin(np.deg2rad(angB))
            xyB = (cx * r_solar, cy * r_solar)
            con = ConnectionPatch(
                xyA=(bx, by), coordsA=ax_bar.transData,
                xyB=xyB, coordsB=ax_pie_solar.transData,
                arrowstyle="-",
                lw=1.2, color="#455A64",
            )
            fig.add_artist(con)
        else:
            ax_pie_solar.text(0.5, 0.5, "Sem registros", ha="center", va="center")
            ax_pie_solar.set_title("Energia solar (no 'Sim')", fontsize=12)

        categorias_meios = list(contagem_meios.index)
        valores_meios = contagem_meios.values
        n_meios = len(categorias_meios)
        cmap_meios = plt.get_cmap("Set3")
        colors_meios = [cmap_meios(i / max(1, n_meios)) for i in range(n_meios)]
        if n_meios > 0:
            wedges_meios, texts_meios, autotexts_meios = ax_pie_meios.pie(
                valores_meios,
                labels=None,
                autopct=lambda pct: f"{pct:.1f}%" if pct > 0 else "",
                startangle=90,
                colors=colors_meios,
                pctdistance=0.80,
            )
            for autotext in autotexts_meios:
                if autotext.get_text() != "":
                    autotext.set_color("black")
                    autotext.set_fontsize(10)
                    autotext.set_bbox(dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3))
            patches_meios = [plt.Rectangle((0, 0), 1, 1, color=colors_meios[i]) for i in range(n_meios)]
            categorias_meios_wrapped = [textwrap.fill(str(lbl), width=18, break_long_words=False) for lbl in categorias_meios]
            ax_pie_meios.legend(
                patches_meios,
                categorias_meios_wrapped,
                loc="upper center",
                bbox_to_anchor=(0.5, -0.16),
                ncol=min(n_meios, 2),
                fontsize=11,
                frameon=False,
            )
        else:
            ax_pie_meios.text(0.5, 0.5, "Sem registros", ha="center", va="center")
        ax_pie_meios.set_title("Meios de comunicação", fontsize=12)
        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            fig.text(0.5, 0.01, f"Cidades com registros contabilizados na região {regiao_label} - {cidades_legenda_text}", ha='center', va='bottom', fontsize=10)
        fig_path = images_dir / f"regiao_{regiao_label}.png"
        fig.savefig(fig_path, dpi=500, bbox_inches="tight", pad_inches=0.6)
        plt.close(fig)


if __name__ == "__main__":
    run()

