from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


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


def run():
    _, data_dir, images_dir = ensure_dirs()
    cities_xlsx = cities_xlsx_path(data_dir)
    dataset_path = pick_dataset(data_dir)
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    idx_cidade = 6
    idx_sim_nao = 31

    col_cidade = df.columns[idx_cidade]
    col_sim_nao = df.columns[idx_sim_nao]

    df["Região"] = df[col_cidade].astype(str).str.lower().map(cidade_regiao)
    df[col_sim_nao] = normalize_sim_nao(df[col_sim_nao])

    df = df[df["Região"].notna()]

    labels = ["Sim", "Não"]
    colors = {"Sim": "#4CAF50", "Não": "#F44336"}

    regioes = sorted([int(r) if isinstance(r, (int, float)) and float(r).is_integer() else r for r in df["Região"].dropna().unique()])

    sim_counts = []
    nao_counts = []
    for regiao in regioes:
        dados_regiao = df[df["Região"] == regiao]
        counts = dados_regiao[col_sim_nao].value_counts().reindex(labels, fill_value=0)
        sim_counts.append(int(counts.get("Sim", 0)))
        nao_counts.append(int(counts.get("Não", 0)))

    x = np.arange(len(regioes))
    width = 0.38

    fig, ax = plt.subplots(figsize=(12, 6), constrained_layout=True)
    fig.set_constrained_layout_pads(w_pad=0.6, h_pad=0.6, wspace=0.2, hspace=0.2)
    fig.suptitle("Acesso a Financiamento por Região", fontsize=18, y=0.98)

    bars_sim = ax.bar(x - width / 2, sim_counts, width, label="Sim", color=colors["Sim"]) 
    bars_nao = ax.bar(x + width / 2, nao_counts, width, label="Não", color=colors["Não"]) 

    ax.set_xticks(x)
    ax.set_xticklabels([f"Região {r}" for r in regioes])
    ax.set_xlabel("Regiões")
    ax.set_ylabel("Quantidade de registros")
    ax.grid(axis="y", linestyle=":", alpha=0.3)

    ymax = max(sim_counts + nao_counts) if len(sim_counts + nao_counts) > 0 else 0
    headroom = max(1, int(np.ceil(ymax * 0.2)))
    ax.set_ylim(0, ymax + headroom)

    for i, (bs, bn) in enumerate(zip(bars_sim, bars_nao)):
        total = sim_counts[i] + nao_counts[i]
        vs = bs.get_height()
        vn = bn.get_height()
        ps = (vs / total) * 100 if total else 0
        pn = (vn / total) * 100 if total else 0
        ax.annotate(f"{int(vs)} ({ps:.1f}%)", xy=(bs.get_x() + bs.get_width() / 2, vs), xytext=(0, 6), textcoords="offset points", ha="center", va="bottom", fontsize=10)
        ax.annotate(f"{int(vn)} ({pn:.1f}%)", xy=(bn.get_x() + bn.get_width() / 2, vn), xytext=(0, 6), textcoords="offset points", ha="center", va="bottom", fontsize=10)

    ax.legend(loc="upper right")

    fig_path = images_dir / "comparativo_regioes.png"
    fig.savefig(fig_path, dpi=500, bbox_inches="tight", pad_inches=0.6)
    plt.close(fig)


if __name__ == "__main__":
    run()
