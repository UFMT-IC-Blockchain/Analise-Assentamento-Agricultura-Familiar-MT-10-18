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


def split_items_upper_after_comma(series: pd.Series) -> pd.Series:
    s = series.astype(str)
    items = s.str.split(r",\s+(?=(?:[A-ZÁÂÃÀÉÊÍÓÔÕÚÜÇ]|[Oo][Tt][Hh][Ee][Rr]))", regex=True).explode()
    items = items.astype(str).str.strip()
    items_lower = items.str.lower()
    items.loc[items_lower == "other"] = "Outros"
    items.loc[items_lower.isin(["nan", "none", "null"]) | (items == "")] = "Não informado"
    items = items[items.notna() & (items != "")]
    return items


def normalize_categorical(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip()
    s_lower = s.str.lower()
    mask_empty = s.isna() | (s == "") | s_lower.isin(["nan", "none", "null"])
    s[mask_empty] = "Não informado"
    s[s_lower == "other"] = "Outros"
    return s


def run():
    _, data_dir, images_dir = ensure_dirs()
    cities_xlsx = cities_xlsx_path(data_dir)
    dataset_path = pick_dataset(data_dir)
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    idx_cidade = 6  # Coluna G
    idx_produtos = 165  # Coluna FJ (zero-based)
    idx_finalidade = 166  # Coluna FK (zero-based)

    col_cidade = df.columns[idx_cidade]
    col_produtos = df.columns[idx_produtos]
    col_finalidade = df.columns[idx_finalidade]

    df["Região"] = df[col_cidade].astype(str).str.lower().map(cidade_regiao)

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao) or len(dados_regiao) == 0:
            continue

        produtos_items = split_items_upper_after_comma(dados_regiao[col_produtos])
        contagem_produtos = produtos_items.value_counts().sort_values(ascending=False)

        s_finalidade = normalize_categorical(dados_regiao[col_finalidade])
        contagem_finalidade = s_finalidade.value_counts().sort_values(ascending=False)
        contagem_finalidade = contagem_finalidade[contagem_finalidade.index != "Não informado"]

        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao

        n_prod = len(contagem_produtos)
        n_fin = len(contagem_finalidade)
        h = max(8, 2.0 + 0.55 * max(n_prod, n_fin))

        fig, (ax_prod, ax_fin) = plt.subplots(
            1,
            2,
            figsize=(14, h),
            constrained_layout=True,
        )
        fig.set_constrained_layout_pads(w_pad=0.6, h_pad=0.6, wspace=0.3, hspace=0.2)
        fig.suptitle(
            f"Extrativismo: Produtos e Finalidade – Região {regiao_label}",
            fontsize=18,
            y=0.98,
        )

        categorias_prod = list(contagem_produtos.index)
        valores_prod = contagem_produtos.values
        if n_prod > 0:
            cmap_prod = plt.get_cmap("Set3")
            colors_prod = [cmap_prod(i / max(1, n_prod)) for i in range(n_prod)]
            wedges_p, texts_p = ax_prod.pie(
                valores_prod,
                labels=None,
                startangle=90,
                colors=colors_prod,
                wedgeprops=dict(width=0.42, edgecolor="white"),
            )
            total = int(np.sum(valores_prod))
            small_threshold = 5.0
            right_side = []
            left_side = []
            internals = []
            for i, w in enumerate(wedges_p):
                if total <= 0:
                    continue
                v = float(valores_prod[i])
                if v <= 0:
                    continue
                pct = (v / total) * 100.0
                ang = (w.theta1 + w.theta2) / 2.0
                cx = np.cos(np.deg2rad(ang))
                cy = np.sin(np.deg2rad(ang))
                rx = cx * (w.r * 0.92)
                ry = cy * (w.r * 0.92)
                if pct < small_threshold:
                    rf = 1.25
                    tx = cx * (w.r * rf)
                    ty = cy * (w.r * rf)
                    ha = "left" if tx > 0 else "right"
                    item = {"tx": tx, "ty": ty, "rx": rx, "ry": ry, "ha": ha, "pct": pct}
                    if tx > 0:
                        right_side.append(item)
                    else:
                        left_side.append(item)
                else:
                    internals.append({"ix": cx * (w.r * 0.70), "iy": cy * (w.r * 0.70), "pct": pct})

            def distribute(items, min_gap=0.10):
                if not items:
                    return []
                items = sorted(items, key=lambda d: d["ty"]) 
                res = []
                for it in items:
                    if res and it["ty"] - res[-1]["ty"] < min_gap:
                        it["ty"] = res[-1]["ty"] + min_gap
                    res.append(it)
                return res

            r_base = wedges_p[0].r if len(wedges_p) else 1.0
            top_margin = r_base * 0.22
            min_ty = r_base * 0.60
            for arr in (right_side, left_side):
                for it in arr:
                    if it["ty"] > 0:
                        it["ty"] = max(it["ty"] - top_margin, min_ty)
            right_side = distribute(right_side)
            left_side = distribute(left_side)

            for it in right_side + left_side:
                ax_prod.annotate(
                    f"{it['pct']:.1f}%",
                    xy=(it["rx"], it["ry"]),
                    xytext=(it["tx"], it["ty"]),
                    ha=it["ha"],
                    va="center",
                    fontsize=10,
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3),
                    arrowprops=dict(arrowstyle="-", lw=0.8, color="black"),
                )

            for it in internals:
                ax_prod.text(
                    it["ix"],
                    it["iy"],
                    f"{it['pct']:.1f}%",
                    ha="center",
                    va="center",
                    fontsize=10,
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="black", lw=0.3),
                )
            patches_p = [plt.Rectangle((0, 0), 1, 1, color=colors_prod[i]) for i in range(n_prod)]
            categorias_prod_wrapped = [textwrap.fill(str(lbl), width=22, break_long_words=False) for lbl in categorias_prod]
            ax_prod.legend(
                patches_p,
                categorias_prod_wrapped,
                loc="upper center",
                bbox_to_anchor=(0.5, -0.16),
                ncol=min(n_prod, 2),
                fontsize=11,
                frameon=False,
            )
        else:
            ax_prod.text(0.5, 0.5, "Sem registros", ha="center", va="center")
        ax_prod.set_title("Produtos obtidos por extrativismo", fontsize=12, pad=26)

        categorias_fin = list(contagem_finalidade.index)
        valores_fin = contagem_finalidade.values
        if n_fin > 0:
            total = int(np.sum(valores_fin))
            order = np.argsort(valores_fin)[::-1]
            categorias_fin_ord = [categorias_fin[i] for i in order]
            valores_fin_ord = valores_fin[order]
            labels_wrapped = [textwrap.fill(str(lbl), width=28, break_long_words=False) for lbl in categorias_fin_ord]
            cmap_fin = plt.get_cmap("tab20")
            colors_fin = [cmap_fin(i / max(1, n_fin)) for i in range(n_fin)]
            colors_fin_ord = [colors_fin[i] for i in order]
            y = np.arange(len(categorias_fin_ord))
            ax_fin.barh(y, valores_fin_ord, color=colors_fin_ord)
            ax_fin.set_yticks(y)
            ax_fin.set_yticklabels(labels_wrapped)
            ax_fin.invert_yaxis()
            ax_fin.grid(axis="x", linestyle=":", alpha=0.3)
            xmax = int(np.max(valores_fin_ord)) if len(valores_fin_ord) else 0
            head = max(1, int(np.ceil(xmax * 0.30)))
            ax_fin.set_xlim(0, xmax + head)
            for i, v in enumerate(valores_fin_ord):
                pct = (v / total) * 100 if total else 0
                ax_fin.annotate(
                    f"{int(v)} ({pct:.1f}%)",
                    xy=(v, i),
                    xytext=(6, 0),
                    textcoords="offset points",
                    ha="left",
                    va="center",
                    fontsize=10,
                )
        else:
            ax_fin.text(0.5, 0.5, "Sem registros", ha="center", va="center")
        ax_fin.set_title("Finalidade", fontsize=12)

        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            fig.text(0.5, 0.01, f"Cidades com registros contabilizados na região {regiao_label} - {cidades_legenda_text}", ha='center', va='bottom', fontsize=10)
        fig_path = images_dir / f"regiao_{regiao_label}.png"
        fig.savefig(fig_path, dpi=500, bbox_inches="tight", pad_inches=0.6)
        plt.close(fig)


if __name__ == "__main__":
    run()
