from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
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

def normalize_categoria(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip()
    mask_empty = s.isna() | (s == "") | (s.str.lower() == "nan") | (s.str.lower() == "none") | (s.str.lower() == "null")
    s[mask_empty] = "Outro"
    s_lower = s.str.lower()
    s[s_lower == "other"] = "Outros"
    return s

def run():
    _, data_dir, images_dir = ensure_dirs()
    cities_xlsx = cities_xlsx_path(data_dir)
    dataset_path = pick_dataset(data_dir)
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    idx_cidade = 6
    idx_categoria = 26

    col_cidade = df.columns[idx_cidade]
    col_categoria = df.columns[idx_categoria]

    df["Região"] = df[col_cidade].astype(str).str.lower().map(cidade_regiao)
    df[col_categoria] = normalize_categoria(df[col_categoria])

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao) or len(dados_regiao) == 0:
            continue

        contagem = dados_regiao[col_categoria].value_counts().sort_values(ascending=False)
        categorias = list(contagem.index)
        valores = contagem.values

        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao

        n = len(categorias)
        fig, ax = plt.subplots(figsize=(8, 8.6), constrained_layout=True)
        fig.set_constrained_layout_pads(w_pad=0.6, h_pad=0.6, wspace=0.2, hspace=0.2)
        fig.suptitle(f"Situação do imóvel – Região {regiao_label}", fontsize=18, y=0.98)

        cmap = plt.get_cmap("tab20")
        colors = [cmap(i / max(1, n)) for i in range(n)]
        wedges, texts, autotexts = ax.pie(
            valores,
            labels=None,
            autopct=lambda pct: f"{pct:.1f}%" if pct > 0 else "",
            startangle=90,
            colors=colors,
            pctdistance=0.78,
            wedgeprops={"width": 0.42, "linewidth": 0.6, "edgecolor": "white"},
        )

        for autotext in autotexts:
            if autotext.get_text() != "":
                autotext.set_color("black")
                autotext.set_fontsize(10)
                autotext.set_bbox(dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3))

        ax.text(0, 0, f"Região {regiao_label}", ha="center", va="center", fontsize=11, weight="bold")

        patches = [plt.Rectangle((0, 0), 1, 1, color=colors[i]) for i in range(n)]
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

        fig_path = images_dir / f"regiao_{regiao_label}.png"
        fig.savefig(fig_path, dpi=600, bbox_inches="tight", pad_inches=0.75)
        plt.close(fig)

if __name__ == "__main__":
    run()
