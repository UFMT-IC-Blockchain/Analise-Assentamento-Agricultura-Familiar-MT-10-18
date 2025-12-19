from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

def ensure_dirs():
    root = Path(__file__).resolve().parents[2]
    data_dir = root / "data"
    images_dir = Path(__file__).resolve().parent / "imagens"
    data_dir.mkdir(parents=True, exist_ok=True)
    images_dir.mkdir(parents=True, exist_ok=True)
    return root, data_dir, images_dir

def cities_xlsx_path(data_dir):
    path = data_dir / "cidades_regioes.xlsx"
    if not path.exists():
        raise FileNotFoundError("Arquivo cidades_regioes.xlsx não encontrado em data.")
    return path

def pick_dataset(data_dir):
    files = [p for p in data_dir.glob("*.xlsx") if p.name.lower() != "cidades_regioes.xlsx"]
    if not files:
        raise FileNotFoundError("Nenhum arquivo de dados .xlsx encontrado em data.")
    return files[0]

def load_data(dataset_path, cities_xlsx):
    df = pd.read_excel(dataset_path)
    city_map_df = pd.read_excel(cities_xlsx)
    cidade_regiao = dict((str(r["Cidade"]).lower(), int(r["Regiao"])) for _, r in city_map_df.iterrows())
    return df, cidade_regiao

def run():
    _, data_dir, images_dir = ensure_dirs()
    cities_xlsx = cities_xlsx_path(data_dir)
    dataset_path = pick_dataset(data_dir)
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)
    idx_cidade = 6
    idx_membros = 24
    col_cidade = df.columns[idx_cidade]
    col_membros = df.columns[idx_membros]
    df["Região"] = df[col_cidade].astype(str).str.lower().map(cidade_regiao)
    df[col_membros] = df[col_membros].astype(str).str.strip()
    ordem_membros = ["Zero", "Apenas eu", "2 a 3 pessoas", "4 a 5 pessoas", "Mais de 5 pessoas"]
    cores = {
        "Zero": "#BDBDBD",
        "Apenas eu": "#FFEB3B",
        "2 a 3 pessoas": "#64B5F6",
        "4 a 5 pessoas": "#00897B",
        "Mais de 5 pessoas": "#F06292",
    }
    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao) or len(dados_regiao) == 0:
            continue
        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        n = len(cidades)
        if n == 0:
            continue
        cols = min(n, 4)
        rows = int(np.ceil(n / cols))
        if n == 1:
            fig, axes = plt.subplots(1, 1, figsize=(7, 8.4), constrained_layout=True)
            axes = np.array([axes])
        else:
            fig, axes = plt.subplots(rows, cols, figsize=(5*cols, 5*rows + 1.6), constrained_layout=True)
        fig.set_constrained_layout_pads(w_pad=0.6, h_pad=0.6, wspace=0.2, hspace=0.2)
        axes = np.array(axes).reshape(rows, cols)
        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao
        fig.suptitle(f"Quantidade de pessoas envolvidas nas atividades produtivas – Região {regiao_label}", fontsize=18, y=0.96)
        for ax, cidade in zip(axes.flatten(), cidades):
            dados_cidade = dados_regiao[dados_regiao[col_cidade] == cidade]
            contagem = dados_cidade[col_membros].value_counts().reindex(ordem_membros, fill_value=0)
            pct_dist = 1.15 if n == 1 else 1.2
            wedges, texts, autotexts = ax.pie(
                contagem,
                autopct=lambda pct: f"{pct:.1f}%" if pct > 0 else "",
                startangle=90,
                colors=[cores[c] for c in ordem_membros],
                pctdistance=pct_dist
            )
            for autotext in autotexts:
                if autotext.get_text() != "":
                    autotext.set_color("black")
                    autotext.set_fontsize(10)
                    autotext.set_bbox(dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3))
            city_text_y = -1.25 if n == 1 else -1.35
            ax.text(0, city_text_y, cidade, ha='center', va='center', fontsize=11, weight='bold')
        for empty_ax in axes.flatten()[n:]:
            empty_ax.axis('off')
        patches = [plt.Rectangle((0,0),1,1, color=cores[c]) for c in ordem_membros]
        legend_y = 0.01 if n == 1 else 0.06
        fig.legend(patches, ordem_membros, title="Quantidade de Membros", loc="lower center", bbox_to_anchor=(0.5, legend_y), ncol=len(ordem_membros), fontsize=11, title_fontsize=12, frameon=False)
        cidades_legenda_text = ", ".join(cidades)
        footer_y = 0.002 if n == 1 else 0.01
        fig.text(0.5, footer_y, f"Cidades com registros contabilizados na região {regiao_label} - {cidades_legenda_text}", ha='center', va='bottom', fontsize=10)
        fig_path = images_dir / f"regiao_{regiao_label}.png"
        fig.savefig(fig_path, dpi=200, bbox_inches="tight", pad_inches=0.5)
        plt.close(fig)

if __name__ == "__main__":
    run()
