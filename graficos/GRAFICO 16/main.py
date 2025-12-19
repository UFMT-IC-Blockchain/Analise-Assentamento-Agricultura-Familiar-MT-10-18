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


def normalize_categoria(series: pd.Series) -> pd.Series:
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
    idx_acesso = 36
    idx_origem = 37
    idx_dispon = 38
    idx_irrig = 39

    col_cidade = df.columns[idx_cidade]
    col_acesso = df.columns[idx_acesso]
    col_origem = df.columns[idx_origem]
    col_dispon = df.columns[idx_dispon]
    col_irrig = df.columns[idx_irrig]

    df["Região"] = df[col_cidade].astype(str).str.lower().map(cidade_regiao)
    df[col_acesso] = normalize_sim_nao(df[col_acesso])
    df[col_dispon] = normalize_sim_nao(df[col_dispon])
    df[col_irrig] = normalize_sim_nao(df[col_irrig])
    df[col_origem] = normalize_categoria(df[col_origem])

    labels = ["Sim", "Não"]
    colors_sim_nao = {"Sim": "#4CAF50", "Não": "#F44336"}

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao) or len(dados_regiao) == 0:
            continue

        counts_acesso = dados_regiao[col_acesso].value_counts().reindex(labels, fill_value=0)
        counts_dispon = dados_regiao[col_dispon].value_counts().reindex(labels, fill_value=0)
        counts_irrig = dados_regiao[col_irrig].value_counts().reindex(labels, fill_value=0)

        origem_items = split_items(dados_regiao[col_origem])
        contagem_origem = origem_items.value_counts().sort_values(ascending=False)
        categorias_origem = list(contagem_origem.index)
        valores_origem = contagem_origem.values
        n_origem = len(categorias_origem)

        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao

        h = max(10, 8 + 0.20 * max(0, n_origem - 8))
        fig, axes = plt.subplots(2, 2, figsize=(16, h), constrained_layout=True)
        fig.set_constrained_layout_pads(w_pad=0.5, h_pad=0.6, wspace=0.25, hspace=0.35)
        fig.suptitle(f"Panorama de acesso à água e irrigação – Região {regiao_label}", fontsize=18, y=0.98)

        ax_acesso = axes[0][0]
        vals_acesso = [int(counts_acesso.get(l, 0)) for l in labels]
        if sum(vals_acesso) > 0:
            colors_acesso = [colors_sim_nao[l] for l in labels]
            wedges_a, texts_a, autotexts_a = ax_acesso.pie(
                vals_acesso,
                labels=None,
                autopct=lambda pct: f"{pct:.1f}%" if pct > 0 else "",
                startangle=90,
                colors=colors_acesso,
                pctdistance=0.80,
                radius=1.0,
                wedgeprops={"linewidth": 0.8, "edgecolor": "white"},
            )
            for autotext in autotexts_a:
                if autotext.get_text() != "":
                    autotext.set_color("black")
                    autotext.set_fontsize(10)
                    autotext.set_bbox(dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3))
            patches_a = [plt.Rectangle((0, 0), 1, 1, color=colors_acesso[i]) for i in range(len(labels))]
            ax_acesso.legend(patches_a, labels, loc="lower center", bbox_to_anchor=(0.5, -0.08), ncol=2, fontsize=11, frameon=False)
        else:
            ax_acesso.text(0.5, 0.5, "Sem registros", ha="center", va="center")
        ax_acesso.set_title("Acesso à água", fontsize=12)

        ax_origem = axes[0][1]
        pos = ax_origem.get_position()
        ax_origem.set_position([pos.x0, pos.y0 - 0.06, pos.width, pos.height])
        if n_origem > 0:
            cmap_origem = plt.get_cmap("Set3")
            colors_origem = [cmap_origem(i / max(1, n_origem)) for i in range(n_origem)]
            wedges_o, texts_o, autotexts_o = ax_origem.pie(
                valores_origem,
                labels=None,
                autopct=lambda pct: f"{pct:.1f}%" if pct >= 5 else "",
                startangle=90,
                colors=colors_origem,
                pctdistance=0.80,
                radius=1.0,
                wedgeprops={"linewidth": 0.8, "edgecolor": "white"},
            )
            total_origem = sum(valores_origem)
            small = []
            for i, w in enumerate(wedges_o):
                pct = (valores_origem[i] / total_origem) * 100 if total_origem else 0
                if pct > 0 and pct < 5:
                    ang = (w.theta2 + w.theta1) / 2.0
                    small.append((i, w, pct, ang))
            small.sort(key=lambda t: t[3])
            left = [s for s in small if 90 <= s[3] <= 270]
            right = [s for s in small if s[3] < 90 or s[3] > 270]
            step = 0.11
            for k, (i, w, pct, ang) in enumerate(right):
                cx = np.cos(np.deg2rad(ang))
                cy = np.sin(np.deg2rad(ang))
                v_bias = (-0.50 * w.r) if (cy > 0 and abs(cx) < 0.35) else ((-0.30 * w.r) if cy > 0 else (0.30 * w.r if cy < 0 else 0.0))
                ytxt = cy * w.r * 1.40 + k * step * w.r + v_bias
                ytxt = max(-0.65 * w.r, ytxt)
                ax_origem.annotate(
                    f"{pct:.1f}%",
                    xy=(cx * w.r * 0.92, cy * w.r * 0.92),
                    xytext=(cx * w.r * 1.40 + 0.12 * w.r, ytxt),
                    textcoords="data",
                    arrowprops={"arrowstyle": "-", "lw": 0.8, "color": "#455A64"},
                    ha="left",
                    va="center",
                    fontsize=9,
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#455A64", lw=0.3),
                )
            for k, (i, w, pct, ang) in enumerate(left):
                cx = np.cos(np.deg2rad(ang))
                cy = np.sin(np.deg2rad(ang))
                v_bias = (-0.50 * w.r) if (cy > 0 and abs(cx) < 0.35) else ((-0.30 * w.r) if cy > 0 else (0.30 * w.r if cy < 0 else 0.0))
                ytxt = cy * w.r * 1.40 + k * step * w.r + v_bias
                ytxt = max(-0.65 * w.r, ytxt)
                ax_origem.annotate(
                    f"{pct:.1f}%",
                    xy=(cx * w.r * 0.92, cy * w.r * 0.92),
                    xytext=(cx * w.r * 1.40 - 0.12 * w.r, ytxt),
                    textcoords="data",
                    arrowprops={"arrowstyle": "-", "lw": 0.8, "color": "#455A64"},
                    ha="right",
                    va="center",
                    fontsize=9,
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#455A64", lw=0.3),
                )
            for autotext in autotexts_o:
                if autotext.get_text() != "":
                    autotext.set_color("black")
                    autotext.set_fontsize(10)
                    autotext.set_bbox(dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3))
            patches_o = [plt.Rectangle((0, 0), 1, 1, color=colors_origem[i]) for i in range(n_origem)]
            ax_origem.legend(patches_o, categorias_origem, loc="lower center", bbox_to_anchor=(0.5, -0.12), ncol=min(n_origem, 4), fontsize=10, frameon=False)
        else:
            ax_origem.text(0.5, 0.5, "Sem registros", ha="center", va="center")
        ax_origem.set_title("Origem da água", fontsize=12, pad=30)

        ax_dispon = axes[1][0]
        vals_dispon = [int(counts_dispon.get(l, 0)) for l in labels]
        if sum(vals_dispon) > 0:
            colors_dispon = [colors_sim_nao[l] for l in labels]
            wedges_d, texts_d, autotexts_d = ax_dispon.pie(
                vals_dispon,
                labels=None,
                autopct=lambda pct: f"{pct:.1f}%" if pct > 0 else "",
                startangle=90,
                colors=colors_dispon,
                pctdistance=0.80,
                radius=1.0,
                wedgeprops={"linewidth": 0.8, "edgecolor": "white"},
            )
            for autotext in autotexts_d:
                if autotext.get_text() != "":
                    autotext.set_color("black")
                    autotext.set_fontsize(10)
                    autotext.set_bbox(dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3))
            patches_d = [plt.Rectangle((0, 0), 1, 1, color=colors_dispon[i]) for i in range(len(labels))]
            ax_dispon.legend(patches_d, labels, loc="lower center", bbox_to_anchor=(0.5, -0.08), ncol=2, fontsize=11, frameon=False)
        else:
            ax_dispon.text(0.5, 0.5, "Sem registros", ha="center", va="center")
        ax_dispon.set_title("Disponibilidade no ano todo", fontsize=12)

        ax_irrig = axes[1][1]
        vals_irrig = [int(counts_irrig.get(l, 0)) for l in labels]
        if sum(vals_irrig) > 0:
            colors_irrig = [colors_sim_nao[l] for l in labels]
            wedges_i, texts_i, autotexts_i = ax_irrig.pie(
                vals_irrig,
                labels=None,
                autopct=lambda pct: f"{pct:.1f}%" if pct > 0 else "",
                startangle=90,
                colors=colors_irrig,
                pctdistance=0.80,
                radius=1.0,
                wedgeprops={"linewidth": 0.8, "edgecolor": "white"},
            )
            for autotext in autotexts_i:
                if autotext.get_text() != "":
                    autotext.set_color("black")
                    autotext.set_fontsize(10)
                    autotext.set_bbox(dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3))
            patches_i = [plt.Rectangle((0, 0), 1, 1, color=colors_irrig[i]) for i in range(len(labels))]
            ax_irrig.legend(patches_i, labels, loc="lower center", bbox_to_anchor=(0.5, -0.08), ncol=2, fontsize=11, frameon=False)
        else:
            ax_irrig.text(0.5, 0.5, "Sem registros", ha="center", va="center")
        ax_irrig.set_title("Possui sistema de irrigação", fontsize=12)

        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            fig.text(0.5, 0.01, f"Cidades com registros contabilizados na região {regiao_label} - {cidades_legenda_text}", ha='center', va='bottom', fontsize=10)
        fig_path = images_dir / f"regiao_{regiao_label}.png"
        fig.savefig(fig_path, dpi=600, bbox_inches="tight", pad_inches=0.75)
        plt.close(fig)


if __name__ == "__main__":
    run()
