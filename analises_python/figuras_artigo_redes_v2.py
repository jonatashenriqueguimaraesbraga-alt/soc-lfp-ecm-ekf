# -*- coding: utf-8 -*-
# figuras_artigo_redes_v2.py
# Trabalho final de PSI534 (Redes Neurais) - figuras do ARTIGO, versao 2 (27/11/2026)
# Refaz as Figs. 2, 3 e 4 no padrao dos slides finais (v3), com os MESMOS dados ja salvos.
# Nao treina nada e nao muda nenhum numero: so le os .csv da rodada 9.
# Diferencas para a versao 1 (analise_redes.py):
#   - largura exata de 1 coluna do IEEEtran (252 pt = 3,5 pol), sem corte automatico
#     -> no LaTeX, width=\columnwidth deixa a fonte em 8 pt (escala 1:1)
#   - cores iguais as dos slides: comite/configuracao escolhida em vermelho, SoC verdadeiro preto,
#     redes sozinhas cinza; perfis val100 preto, FUDS verde, US06 roxo
#   - Fig. 4: TODAS as amostras de 1 s, linhas finas e continuas (sem media movel e sem tracejado),
#     SoC verdadeiro por cima; painel (c) amplia o erro do comite para mostrar a oscilacao
#   - legendas fora da area dos dados
#   - figura nova das curvas por epoca: le resultados/historico_treino_epocas.csv, extraido dos .pt salvos pelo
#     notebook (pasta modelos da rodada) por ler_historico_pt.py
# Uso: rodar depois do analise_redes.py (le resultados/sementes.csv); opcional: python figuras_artigo_redes_v2.py "<pasta resultados ekf>"
# Saida: analises_python/figuras/fig_*_v2.pdf e .png

# ===================== CONFIGURACOES (mudar so aqui) =====================
from pathlib import Path                      # caminhos de pastas
import sys                                    # argumento opcional (pasta-base)

PASTA_SCRIPT = Path(__file__).resolve().parent                      # pasta deste script (analises_python)
PASTA_EKF = PASTA_SCRIPT.parent / "matlab_cc_ekf" / "resultados ekf"   # pasta criada pelo MATLAB
if len(sys.argv) > 1:                                               # se passar um caminho ao rodar
    PASTA_EKF = Path(sys.argv[1])                                   # usa essa pasta 'resultados ekf'
PASTA_LSTM = PASTA_EKF / "resultados_lstm_v10_10s"                  # fonte (SO LEITURA)
PASTA_PREV = PASTA_LSTM / "previsoes"                               # previsoes das 10 redes e do comite
PASTA_RES = PASTA_SCRIPT / "resultados"                             # .csv gerados pelo analise_redes.py
PASTA_FIG = PASTA_SCRIPT / "figuras"                                # onde salvar as figuras v2
PERFIL_FIG = "fuds"                                                 # perfil da Fig. 4 (fixado antes)
SORTEIO_FIG = 1                                                     # sorteio da Fig. 4 (fixado antes)
LARG = 3.5                                                          # 1 coluna do IEEEtran (pol) = 252 pt
FONTE = 8                                                           # 8 pt no tamanho final
# ==========================================================================

import numpy as np                            # contas com vetores
import pandas as pd                           # leitura dos .csv
import matplotlib                             # graficos
matplotlib.use("Agg")                         # so salva arquivo, sem janela
import matplotlib.pyplot as plt               # funcoes de grafico
import matplotlib.ticker as mticker           # virgula decimal nos eixos
from matplotlib.patches import Patch          # quadradinhos da legenda das barras
from matplotlib.lines import Line2D           # linhas da legenda

plt.rcParams.update({
    "font.family": "serif",                                         # serifa, como o texto do artigo
    "font.serif": ["Times New Roman", "TeX Gyre Termes", "Liberation Serif", "DejaVu Serif"],
    "mathtext.fontset": "stix",                                     # simbolos parecidos com Times
    "font.size": FONTE, "axes.labelsize": FONTE, "axes.titlesize": FONTE,
    "xtick.labelsize": FONTE, "ytick.labelsize": FONTE, "legend.fontsize": FONTE,
    "axes.linewidth": 0.5, "xtick.major.width": 0.5, "ytick.major.width": 0.5,  # eixos finos
    "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "axes.grid": True, "grid.linewidth": 0.3, "grid.color": "0.85",  # grade clara e fina
    "axes.unicode_minus": True, "pdf.fonttype": 42, "savefig.dpi": 300,
    "hatch.linewidth": 0.5,
})
VERMELHO = "#D62728"                          # comite e configuracao escolhida (igual aos slides)
CINZA_T = "#c8c8c8"                           # barras de treino
CINZA_V = "#5a5a5a"                           # barras de validacao
CINZA_R = "0.70"                              # redes individuais nas curvas
PERFIL = {"val100": "black", "fuds": "#2CA02C", "us06": "#8E24AA"}   # cores dos perfis (slides)
MARCA = {"val100": "o", "fuds": "s", "us06": "^"}                    # marcador por perfil (P&B)
NOME = {"val100": "val100", "fuds": "FUDS", "us06": "US06"}           # nome na legenda


def virgula(ax, x=True, y=True):              # numeros dos eixos com virgula decimal
    f = mticker.FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",").replace("-", "\u2212"))
    if x: ax.xaxis.set_major_formatter(f)
    if y: ax.yaxis.set_major_formatter(f)


def pt(v, n=2):                               # 1.234 -> "1,23"
    return f"{v:.{n}f}".replace(".", ",")


def salvar(fig, nome):                        # PDF vetorial (LaTeX) + PNG (conferir); sem corte automatico
    PASTA_FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(PASTA_FIG / f"{nome}.pdf")
    fig.savefig(PASTA_FIG / f"{nome}.png", dpi=300)
    plt.close(fig)
    print("  figura salva:", nome)


# =============== Fig. 2: busca de hiperparametros ===============
def fig_grade():
    g = pd.read_csv(PASTA_LSTM / "escolha_hiperparametros.csv")
    g = g[g["etapa"].isin(["A_neuronios", "B_taxa"])]               # tira a etapa C (repete a escolhida)
    g = g.drop_duplicates(subset=["n_ocultos", "taxa_aprendizado"]).reset_index(drop=True)  # 128/0,001 uma vez
    rot_taxa = {0.0003: r"$3{\times}10^{-4}$", 0.001: r"$10^{-3}$", 0.003: r"$3{\times}10^{-3}$", 0.01: r"$10^{-2}$"}
    rot = [f"{n}\n{rot_taxa[round(t, 4)]}" for n, t in zip(g["n_ocultos"], g["taxa_aprendizado"])]
    fig, ax = plt.subplots(figsize=(LARG, 2.15))
    x = np.arange(len(g)); w = 0.38                                  # posicao e largura das barras
    ax.bar(x - w / 2, g["rmse_treino_pct"], w * 0.95, color=CINZA_T, edgecolor="black", lw=0.3, zorder=3)
    cor_v = [CINZA_V] * len(g); cor_v[-1] = VERMELHO                 # escolhida (128, 10^-2) em vermelho
    ax.bar(x + w / 2, g["rmse_val_pct"], w * 0.95, color=cor_v, edgecolor="black", lw=0.3, zorder=3)
    for xi, v, c in zip(x, g["rmse_val_pct"], cor_v):               # valor da validacao em cima da barra
        ax.text(xi + w / 2, v * 1.12, pt(v), ha="center", va="bottom", fontsize=7,
                color="black" if c == CINZA_V else VERMELHO)
    ax.set_yscale("log"); ax.set_ylim(0.2, 90); ax.set_yticks([0.3, 1, 3, 10, 30])
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",")))
    ax.yaxis.set_minor_locator(mticker.NullLocator())          # sem tracinhos menores no eixo log
    ax.set_xticks(x); ax.set_xticklabels(rot)
    ax.set_xlabel("Neurônios na camada LSTM e taxa de aprendizado", labelpad=1)
    ax.set_ylabel("RMSE (%)")
    ax.axvline(2.5, color="black", lw=0.5, ls=(0, (2, 2)))           # separa as duas etapas
    ax.text(1, 50, "Etapa 1: neurônios", ha="center"); ax.text(4, 50, "Etapa 2: taxa", ha="center")
    ax.grid(axis="x", visible=False)
    h = [Patch(facecolor=CINZA_T, edgecolor="black", lw=0.3), Patch(facecolor=CINZA_V, edgecolor="black", lw=0.3),
         Patch(facecolor=VERMELHO, edgecolor="black", lw=0.3)]
    fig.legend(h, ["Treino", "Validação", "Validação (escolhida)"], loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.5, 1.0), handlelength=1.2, columnspacing=1.0)
    fig.tight_layout(pad=0.3, rect=[0, 0, 1, 0.89])
    salvar(fig, "fig_grade_hiperparametros_v2")


# =============== Fig. 3: dez sementes (treino x validacao; teste) ===============
def fig_sementes():
    s = pd.read_csv(PASTA_RES / "sementes.csv").sort_values("semente_treino")
    m = pd.read_csv(PASTA_LSTM / "metricas_MC_todos_LSTM.csv")
    com = m[(m["metodo"] == "LSTM (comitê de 10)") & (m["cenario_sensor"] == "nominal")]
    rmse_com = {p: com[com["perfil"] == f"{p}_p3"]["rmse_pct"].mean() for p in PERFIL}  # media de 20 sorteios
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(LARG, 3.9), gridspec_kw={"height_ratios": [1, 1.15]})
    x = s["semente_treino"].to_numpy(); w = 0.38
    ruim = (s["rmse_val_pct"] > 3).to_numpy()                       # sementes 5 e 7 (treino instavel)
    a1.bar(x - w / 2, s["rmse_treino_pct"], w * 0.95, color=CINZA_T, edgecolor="black", lw=0.3, zorder=3)
    for xi, v, r in zip(x, s["rmse_val_pct"], ruim):
        a1.bar(xi + w / 2, v, w * 0.95, color="white" if r else CINZA_V, edgecolor="black",
               lw=0.5 if r else 0.3, hatch="////" if r else "", zorder=3)
    a1.set_ylim(0, 6.5); a1.set_xticks(x); a1.set_ylabel("RMSE (%)"); a1.grid(axis="x", visible=False)
    a1.set_xlabel("Semente (pesos iniciais)", labelpad=1); virgula(a1, x=False)
    a1.legend([Patch(facecolor=CINZA_T, edgecolor="black", lw=0.3), Patch(facecolor=CINZA_V, edgecolor="black", lw=0.3),
               Patch(facecolor="white", edgecolor="black", hatch="////", lw=0.5)],
              ["Treino", "Validação", "Validação (treino instável)"], loc="lower center",
              bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, handlelength=1.2, columnspacing=0.9)
    a1.text(-0.13, 1.02, "(a)", transform=a1.transAxes, va="bottom")
    for j, p in enumerate(("val100", "fuds", "us06")):              # pontos deslocados para nao se tamparem
        a2.plot(x + (j - 1) * 0.2, s[f"teste_{p}_pct"], ls="none", marker=MARCA[p], ms=3.6, color=PERFIL[p],
                mec="black", mew=0.3, label=NOME[p], zorder=3)
        a2.axhline(rmse_com[p], color=PERFIL[p], ls=(0, (4, 2)), lw=0.8, zorder=2)   # comite (reta: tracejado limpo)
    a2.set_yscale("log"); a2.set_ylim(0.12, 20); a2.set_yticks([0.2, 0.5, 1, 2, 5, 10])
    a2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",")))
    a2.yaxis.set_minor_locator(mticker.NullLocator())          # sem tracinhos menores no eixo log
    a2.set_xticks(x); a2.set_xlabel("Semente (pesos iniciais)", labelpad=1); a2.set_ylabel("RMSE no teste (%)")
    a2.grid(axis="x", visible=False)
    h, l = a2.get_legend_handles_labels()
    h.append(Line2D([], [], color="black", ls=(0, (4, 2)), lw=0.8)); l.append("Comitê")
    a2.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=4, frameon=False,
              handlelength=1.6, columnspacing=0.8, handletextpad=0.3)
    a2.text(-0.13, 1.02, "(b)", transform=a2.transAxes, va="bottom")
    fig.tight_layout(pad=0.3, h_pad=0.8)
    salvar(fig, "fig_sementes_v2")
    return rmse_com


# =============== Fig. 4: SoC no FUDS (todas as amostras) ===============
def fig_soc():
    d = pd.read_csv(PASTA_PREV / f"previsao_dados_lstm_teste_{PERFIL_FIG}_p3_nominal_r{SORTEIO_FIG}_1s.csv")
    t = d["t_min"].to_numpy()                                        # tempo em minutos (como nos slides)
    y = d["Soc"].to_numpy() * 100                                    # SoC verdadeiro (%)
    yc = d["Soc_lstm_media"].to_numpy() * 100                        # comite (media das 10 saidas)
    ec = y - yc                                                      # erro do comite: e = SoC - SoC_estimado
    rmse_c = np.sqrt(np.mean(ec ** 2))                               # RMSE deste sorteio (vai na legenda)
    fig, ax = plt.subplots(3, 1, figsize=(LARG, 4.0), sharex=True,
                           gridspec_kw={"height_ratios": [1.5, 1, 0.85]})
    for k in range(1, 11):                                           # 10 redes: cinza fino, todas as amostras
        yk = d[f"Soc_lstm_s{k}"].to_numpy() * 100
        ax[0].plot(t, yk, color=CINZA_R, lw=0.3, zorder=1)
        ax[1].plot(t, y - yk, color=CINZA_R, lw=0.3, zorder=1)
    passo = len(t) // 9                                              # ~9 marcadores no comite (ajuda em P&B)
    ax[0].plot(t, yc, color=VERMELHO, lw=0.45, marker="o", ms=2.6, markevery=(passo // 2, passo),
               mfc=VERMELHO, mec="white", mew=0.3, zorder=3)
    ax[0].plot(t, y, color="black", lw=0.5, zorder=4)                # verdadeiro por cima, fino e continuo
    ax[1].plot(t, ec, color=VERMELHO, lw=0.45, zorder=3)
    ax[2].plot(t, ec, color=VERMELHO, lw=0.4, zorder=3)              # erro do comite ampliado
    for a in ax[1:]:
        a.axhline(0, color="black", lw=0.4, zorder=2)
    ax[0].set_ylabel("SoC (%)"); ax[0].set_ylim(-3, 117); ax[0].set_yticks([0, 25, 50, 75, 100])
    ax[1].set_ylabel("Erro (%)"); ax[1].set_ylim(-28, 25); ax[1].set_yticks([-20, -10, 0, 10])
    ax[2].set_ylabel("Erro (%)"); ax[2].set_ylim(-6.5, 3.5); ax[2].set_yticks([-6, -4, -2, 0, 2])
    ax[2].set_xlabel("Tempo (min)", labelpad=1); ax[2].set_xlim(0, t[-1])
    ax[2].set_xticks([0, 30, 60, 90, 120, 150, 180])
    for a, r in zip(ax, ("(a) SoC", "(b) erro das 10 redes e do comitê", "(c) erro do comitê (escala ampliada)")):
        virgula(a); a.text(0.99, 0.95, r, transform=a.transAxes, va="top", ha="right",
                           bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    h = [Line2D([], [], color="black", lw=0.8), Line2D([], [], color=CINZA_R, lw=0.8),
         Line2D([], [], color=VERMELHO, lw=0.8, marker="o", ms=3, mfc=VERMELHO, mec="white", mew=0.3)]
    fig.legend(h, ["SoC verdadeiro", "10 redes", f"Comitê (RMSE {pt(rmse_c)}%)"], loc="upper center", ncol=3,
               frameon=False, bbox_to_anchor=(0.5, 1.0), handlelength=1.8, columnspacing=1.0)
    fig.tight_layout(pad=0.3, h_pad=0.35, rect=[0, 0, 1, 0.955])
    salvar(fig, "fig_soc_comite_fuds_v2")
    print(f"  FUDS sorteio {SORTEIO_FIG}: RMSE comite {rmse_c:.3f}%, MAE {np.mean(abs(ec)):.3f}%, "
          f"erro max {np.max(abs(ec)):.3f}%, erro min/max {ec.min():.2f}/{ec.max():.2f}")
    return rmse_c


# =============== Fig. 5 (nova): curvas de treino e validacao por epoca ===============
def fig_epocas():
    # historico lido dos .pt do Drive por ler_historico_pt.py (nada e treinado de novo)
    h = pd.read_csv(PASTA_RES / "historico_treino_epocas.csv")
    h = h[(h["n_ocultos"] == 128) & (np.isclose(h["taxa_aprendizado"], 0.01))]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(LARG, 3.6), sharex=True)
    g = h[h["semente"] == 1]                                         # rede da semente 1 (a da busca)
    be = int(g["melhor_epoca"].iloc[0])
    a1.plot(g["epoca"], g["rmse_treino_pct"], color="0.6", lw=0.5, zorder=2)
    a1.plot(g["epoca"], g["rmse_val_pct"], color="black", lw=0.5, zorder=3)
    vb = float(g.loc[g["epoca"] == be, "rmse_val_pct"].iloc[0])
    a1.axvline(be, color=VERMELHO, lw=0.6, ls=(0, (3, 2)), zorder=1)
    a1.plot(be, vb, "o", ms=3.5, color=VERMELHO, mec="white", mew=0.3, zorder=4)
    a1.text(be - 12, 2.3, f"época {be}", color=VERMELHO, fontsize=7, ha="right", va="center")  # rotulo curto
    a1.legend([Line2D([], [], color="0.6", lw=0.8), Line2D([], [], color="black", lw=0.8),
               Line2D([], [], color=VERMELHO, ls=(0, (3, 2)), lw=0.8)],
              ["Treino", "Validação", "Melhor época"], loc="lower center", bbox_to_anchor=(0.5, 1.0),
              ncol=3, frameon=False, handlelength=1.8, columnspacing=1.0)
    for sem, gs in h.groupby("semente"):                            # validacao das 10 sementes
        ruim = sem in (5, 7)
        a2.plot(gs["epoca"], gs["rmse_val_pct"], color="black" if ruim else CINZA_R,
                lw=0.5 if ruim else 0.4, zorder=3 if ruim else 2)
        b = int(gs["melhor_epoca"].iloc[0])
        a2.plot(b, float(gs.loc[gs["epoca"] == b, "rmse_val_pct"].iloc[0]), "o", ms=3, color=VERMELHO,
                mec="white", mew=0.3, zorder=5)
    for sem, dx, dy in ((5, 0, 1.6), (7, 8, 1.0)):                 # numero da semente no fim da curva
        gs = h[(h["semente"] == sem)].dropna(subset=["rmse_val_pct"])
        a2.text(gs["epoca"].iloc[-1] + dx, gs["rmse_val_pct"].iloc[-1] * dy, str(sem), fontsize=7,
                ha="left", va="center", bbox=dict(facecolor="white", edgecolor="none", pad=0.3))
    a2.legend([Line2D([], [], color=CINZA_R, lw=0.8), Line2D([], [], color="black", lw=0.8),
               Line2D([], [], ls="none", marker="o", ms=3.5, color=VERMELHO, mec="white", mew=0.3)],
              ["Validação (8 redes)", "Sementes 5 e 7", "Melhor época"], loc="lower center",
              bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False, handlelength=1.6, columnspacing=0.9)
    for a, r in zip((a1, a2), ("(a) semente 1", "(b) validação, 10 sementes")):
        a.set_yscale("log"); a.set_ylim(0.2, 150); a.set_yticks([0.3, 1, 3, 10, 30, 100])
        a.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",")))
        a.yaxis.set_minor_locator(mticker.NullLocator()); a.set_ylabel("RMSE (%)")
        a.text(0.01, 0.04, r, transform=a.transAxes, va="bottom", ha="left",
               bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    a2.set_xlabel("Época", labelpad=1); a2.set_xlim(0, h["epoca"].max() + 5); virgula(a2, y=False)
    fig.tight_layout(pad=0.3, h_pad=0.6)
    salvar(fig, "fig_curvas_epocas_v2")


if __name__ == "__main__":
    print("Fonte (so leitura):", PASTA_LSTM)
    fig_grade()
    rc = fig_sementes(); print("  comite nominal (media de 20 sorteios):", {k: round(v, 3) for k, v in rc.items()})
    fig_soc()
    if (PASTA_RES / "historico_treino_epocas.csv").exists():
        fig_epocas()
    print("Pronto.")
