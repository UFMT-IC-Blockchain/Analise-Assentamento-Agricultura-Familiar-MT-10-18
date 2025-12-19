from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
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


def split_items_by(series: pd.Series, sep: str) -> pd.Series:
    s = series.astype(str)
    items = s.str.split(sep).explode().str.strip()
    items = items[items.notna() & (items != "")]
    return items

def split_options_upper_after_comma(series: pd.Series) -> pd.Series:
    s = series.astype(str)
    items = s.str.split(r",\s+(?=(?:[A-ZÁÂÃÀÉÊÍÓÔÕÚÜÇ]|[Oo][Tt][Hh][Ee][Rr]))", regex=True).explode()
    items = items.astype(str).str.strip()
    items_lower = items.str.lower()
    items.loc[items_lower == "other"] = "Outros"
    items.loc[items_lower.isin(["nan", "none", "null"]) | (items == "")] = "Não informado"
    items = items[items.notna() & (items != "")]
    return items


def run():
    _, data_dir, images_dir = ensure_dirs()
    cities_xlsx = cities_xlsx_path(data_dir)
    dataset_path = pick_dataset(data_dir)
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    idx_cidade = 6
    idx_meio = 41  # Coluna AP
    idx_problemas = 42  # Coluna AQ

    col_cidade = df.columns[idx_cidade]
    col_meio = df.columns[idx_meio]
    col_problemas = df.columns[idx_problemas]

    df["Região"] = df[col_cidade].astype(str).str.lower().map(cidade_regiao)

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao) or len(dados_regiao) == 0:
            continue

        sr_meio = dados_regiao[col_meio]
        s_meio = sr_meio.astype(str).str.strip()
        s_meio_lower = s_meio.str.lower()
        mask_empty_meio = sr_meio.isna() | (s_meio == "") | (s_meio_lower == "nan") | (s_meio_lower == "none") | (s_meio_lower == "null")
        s_meio.loc[s_meio_lower == "other"] = "Outros"
        s_meio[mask_empty_meio] = "Não informado"
        contagem_meios = s_meio.value_counts().sort_values(ascending=False)

        problemas_items = split_options_upper_after_comma(dados_regiao[col_problemas])
        contagem_problemas = problemas_items.value_counts().sort_values(ascending=False)

        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao

        n_meios = len(contagem_meios)
        n_prob = len(contagem_problemas)
        h = max(8, 2.0 + 0.55 * max(n_meios, n_prob))

        fig, (ax_meios, ax_prob) = plt.subplots(
            1,
            2,
            figsize=(14, h),
            constrained_layout=True,
        )
        fig.set_constrained_layout_pads(w_pad=0.6, h_pad=0.6, wspace=0.3, hspace=0.2)
        fig.suptitle(f"Transporte da Produção e Principais Dificuldades Logísticas da Unidade Familiar – Região {regiao_label}", fontsize=18, y=0.98)

        categorias_meios = list(contagem_meios.index)
        valores_meios = contagem_meios.values
        if n_meios > 0:
            cmap_meios = plt.get_cmap("Set3")
            colors_meios = [cmap_meios(i / max(1, n_meios)) for i in range(n_meios)]
            wedges_m, texts_m, autotexts_m = ax_meios.pie(
                valores_meios,
                labels=None,
                autopct=lambda pct: f"{pct:.1f}%" if pct > 0 else "",
                startangle=90,
                colors=colors_meios,
                pctdistance=0.80,
            )
            for autotext in autotexts_m:
                if autotext.get_text() != "":
                    autotext.set_color("black")
                    autotext.set_fontsize(10)
                    autotext.set_bbox(dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3))
            patches_m = [plt.Rectangle((0, 0), 1, 1, color=colors_meios[i]) for i in range(n_meios)]
            categorias_meios_wrapped = [textwrap.fill(str(lbl), width=20, break_long_words=False) for lbl in categorias_meios]
            ax_meios.legend(
                patches_m,
                categorias_meios_wrapped,
                loc="upper center",
                bbox_to_anchor=(0.5, -0.16),
                ncol=min(n_meios, 2),
                fontsize=11,
                frameon=False,
            )
        else:
            ax_meios.text(0.5, 0.5, "Sem registros", ha="center", va="center")
        ax_meios.set_title("Meio de transporte", fontsize=12)

        categorias_prob = list(contagem_problemas.index)
        valores_prob = contagem_problemas.values
        if n_prob > 0:
            total = int(np.sum(valores_prob))
            order = np.argsort(valores_prob)[::-1]
            categorias_prob_ord = [categorias_prob[i] for i in order]
            valores_prob_ord = valores_prob[order]
            labels_wrapped = [textwrap.fill(str(lbl), width=28, break_long_words=False) for lbl in categorias_prob_ord]
            cmap_prob = plt.get_cmap("tab20")
            colors_prob = [cmap_prob(i / max(1, n_prob)) for i in range(n_prob)]
            colors_prob_ord = [colors_prob[i] for i in order]
            y = np.arange(len(categorias_prob_ord))
            ax_prob.barh(y, valores_prob_ord, color=colors_prob_ord)
            ax_prob.set_yticks(y)
            ax_prob.set_yticklabels(labels_wrapped)
            ax_prob.invert_yaxis()
            ax_prob.grid(axis="x", linestyle=":", alpha=0.3)
            xmax = int(np.max(valores_prob_ord)) if len(valores_prob_ord) else 0
            head = max(1, int(np.ceil(xmax * 0.30)))
            ax_prob.set_xlim(0, xmax + head)
            for i, v in enumerate(valores_prob_ord):
                pct = (v / total) * 100 if total else 0
                ax_prob.annotate(
                    f"{int(v)} ({pct:.1f}%)",
                    xy=(v, i),
                    xytext=(6, 0),
                    textcoords="offset points",
                    ha="left",
                    va="center",
                    fontsize=10,
                )
        else:
            ax_prob.text(0.5, 0.5, "Sem registros", ha="center", va="center")
        ax_prob.set_title("Problemas no transporte e venda", fontsize=12)

        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            fig.text(0.5, 0.01, f"Cidades com registros contabilizados na região {regiao_label} - {cidades_legenda_text}", ha='center', va='bottom', fontsize=10)
        fig_path = images_dir / f"regiao_{regiao_label}.png"
        fig.savefig(fig_path, dpi=500, bbox_inches="tight", pad_inches=0.6)
        plt.close(fig)


if __name__ == "__main__":
    run()
