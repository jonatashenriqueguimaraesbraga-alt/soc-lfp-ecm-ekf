# -*- coding: utf-8 -*-
# figuras_cenarios_redes.py
# Trabalho final de PSI534 (Redes Neurais) - figuras de cenarios (28/11/2026)
# Pedido do orientador no artigo de Controle: mostrar mais cenarios em grafico, nao so 1.
# Usa SO as previsoes ja salvas (rodada 9, sorteio 1); nada e treinado de novo.
# Saidas (nomes novos; as figuras antigas nao sao apagadas):
#   fig_soc_comite_fuds_v3  - FUDS nominal: SoC e erro (sem marcadores; erro = estimado - verdadeiro)
#   fig_erro_cenarios_r1    - erro do SoC no tempo: 3 cenarios (linhas) x 3 perfis (colunas), 2 colunas IEEE
# Antes de desenhar, confere que o RMSE do comite recalculado = metricas_MC_todos_LSTM.csv (sorteio 1).
# Uso: python figuras_cenarios_redes.py  (opcional: "<pasta resultados ekf>")

# ===================== CONFIGURACOES (mudar so aqui) =====================
from pathlib import Path                      # caminhos
import sys                                    # argumento opcional

PASTA_SCRIPT = Path(__file__).resolve().parent                          # pasta deste script (analises_python)
PASTA_EKF = PASTA_SCRIPT.parent / "matlab_cc_ekf" / "resultados ekf"   # pasta criada pelo MATLAB
if len(sys.argv) > 1:
    PASTA_EKF = Path(sys.argv[1])                                       # pasta 'resultados ekf' passada ao rodar
PASTA_LSTM = PASTA_EKF / "resultados_lstm_v10_10s"                      # fonte (SO LEITURA)
PASTA_FIG = PASTA_SCRIPT / "figuras"                                    # saida
SORTEIO = 1                                                             # sorteio mostrado (fixado antes)
LARG1, LARG2 = 3.5, 7.16                                                # 1 e 2 colunas do IEEEtran (pol)
# ==========================================================================

import numpy as np                            # contas
import pandas as pd                           # leitura dos .csv
import matplotlib                             # graficos
matplotlib.use("Agg")                         # sem janela
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.lines import Line2D

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "TeX Gyre Termes", "Liberation Serif"],
    "mathtext.fontset": "stix", "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
    "axes.linewidth": 0.5, "xtick.major.width": 0.5, "ytick.major.width": 0.5,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5,
    "axes.grid": True, "grid.linewidth": 0.3, "grid.color": "0.85", "pdf.fonttype": 42, "savefig.dpi": 300,
})
VERMELHO = "#D62728"                          # comite (igual aos slides de Redes)
CINZA_R = "0.72"                              # redes individuais
PERFIS = [("val100", "val100"), ("fuds", "FUDS"), ("us06", "US06")]
CENARIOS = [("nominal", "(a) Nominal"), ("ref_bias", "(b) $Bias$ de 0,15 A"), ("ref_ruido", "(c) Ruído de 0,2 A$^2$")]
vir = mticker.FuncFormatter(lambda v, p: f"{v:g}".replace(".", ",").replace("-", "\u2212"))


def pt(v, n=2):                               # 1.234 -> "1,23"
    return f"{v:.{n}f}".replace(".", ",")


def carrega(perfil, cen):                     # serie completa de 1 s (nunca tirada de figura)
    d = pd.read_csv(PASTA_LSTM / "previsoes" / f"previsao_dados_lstm_teste_{perfil}_p3_{cen}_r{SORTEIO}_1s.csv")
    t = d["t_min"].to_numpy(); y = 100 * d["Soc"].to_numpy()                         # tempo e SoC verdadeiro (%)
    yc = 100 * d["Soc_lstm_media"].to_numpy()                                        # comite
    yk = np.array([100 * d[f"Soc_lstm_s{k}"].to_numpy() for k in range(1, 11)])      # 10 redes
    return t, y, yc, yk


def confere(m):                               # RMSE recalculado x tabela de metricas (sorteio 1)
    com = m[m["metodo"] == "LSTM (comitê de 10)"]
    for p, _ in PERFIS:
        for cen, _ in CENARIOS:
            t, y, yc, _ = carrega(p, cen)
            r = np.sqrt(np.mean((yc - y) ** 2))
            r_tab = com[(com["perfil"] == f"{p}_p3") & (com["cenario_sensor"] == cen) & (com["semente"] == SORTEIO)]["rmse_pct"].iloc[0]
            assert abs(r - r_tab) < 1e-6, (p, cen, r, r_tab)
            print(f"  conferido {p:6s} {cen:9s}: RMSE comite sorteio {SORTEIO} = {r:.4f}% (tabela {r_tab:.4f}%)")


def salvar(fig, nome):
    PASTA_FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(PASTA_FIG / f"{nome}.pdf"); fig.savefig(PASTA_FIG / f"{nome}.png", dpi=300)
    plt.close(fig); print("  figura salva:", nome)


# ---------- FUDS nominal: SoC e erro (versao 3: sem marcadores, erro = estimado - verdadeiro) ----------
def fig_fuds():
    t, y, yc, yk = carrega("fuds", "nominal")
    ec = yc - y                                                     # erro do comite (estimado - verdadeiro)
    rmse_c = np.sqrt(np.mean(ec ** 2))
    fig, ax = plt.subplots(3, 1, figsize=(LARG1, 4.0), sharex=True, gridspec_kw={"height_ratios": [1.5, 1, 0.85]})
    for k in range(10):                                             # 10 redes: cinza fino, todas as amostras
        ax[0].plot(t, yk[k], color=CINZA_R, lw=0.3, zorder=1)
        ax[1].plot(t, yk[k] - y, color=CINZA_R, lw=0.3, zorder=1)
    ax[0].plot(t, yc, color=VERMELHO, lw=0.45, zorder=3)            # comite, sem marcadores
    ax[0].plot(t, y, color="black", lw=0.5, zorder=4)               # verdadeiro por cima
    ax[1].plot(t, ec, color=VERMELHO, lw=0.45, zorder=3)
    ax[2].plot(t, ec, color=VERMELHO, lw=0.4, zorder=3)
    for a in ax[1:]:
        a.axhline(0, color="black", lw=0.4, zorder=2)
    ax[0].set_ylabel("SoC (%)"); ax[0].set_ylim(-3, 117); ax[0].set_yticks([0, 25, 50, 75, 100])
    ax[1].set_ylabel("Erro do SoC (p.p.)"); ax[1].set_ylim(-17, 28); ax[1].set_yticks([-10, 0, 10, 20])
    ax[2].set_ylabel("Erro do SoC (p.p.)"); ax[2].set_ylim(-3.5, 6.5); ax[2].set_yticks([-2, 0, 2, 4, 6])
    ax[2].set_xlabel("Tempo (min)", labelpad=1); ax[2].set_xlim(0, t[-1]); ax[2].set_xticks([0, 30, 60, 90, 120, 150, 180])
    for a, r in zip(ax, ("(a) SoC", "(b) erro das 10 redes e do comitê", "(c) erro do comitê (escala ampliada)")):
        a.xaxis.set_major_formatter(vir); a.yaxis.set_major_formatter(vir)
        a.text(0.99, 0.95, r, transform=a.transAxes, va="top", ha="right", bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    h = [Line2D([], [], color="black", lw=0.8), Line2D([], [], color=CINZA_R, lw=0.8), Line2D([], [], color=VERMELHO, lw=0.8)]
    fig.legend(h, ["SoC verdadeiro", "10 redes", f"Comitê (RMSE {pt(rmse_c)}%)"], loc="upper center", ncol=3,
               frameon=False, bbox_to_anchor=(0.5, 1.0), handlelength=1.8, columnspacing=1.0)
    fig.tight_layout(pad=0.3, h_pad=0.35, rect=[0, 0, 1, 0.955])
    salvar(fig, "fig_soc_comite_fuds_v3")
    print(f"  FUDS: RMSE comite {rmse_c:.3f}%, erro max {np.abs(ec).max():.3f}, erro min/max {ec.min():.2f}/{ec.max():.2f}")


# ---------- erro no tempo: 3 cenarios x 3 perfis (2 colunas) ----------
def fig_grade():
    lim = {"nominal": (-6, 11), "ref_bias": (-6, 11), "ref_ruido": (-12, 33)}     # mesma escala por linha
    # v2 (28/11): altura 3,3 pol (era 3,75) para o artigo caber em 6 paginas no Overleaf;
    # um so rotulo do eixo y para a figura toda (os tres repetidos nao cabiam no painel menor)
    ALT = 3.3; TOP = round(1 - 0.53 / ALT, 4); BOT = round(0.345 / ALT, 4)
    fig, ax = plt.subplots(3, 3, figsize=(LARG2, ALT), sharey="row", sharex="col",
                           gridspec_kw=dict(hspace=0.45, wspace=0.08, left=0.06, right=0.99, top=TOP, bottom=BOT))
    for i, (cen, tit) in enumerate(CENARIOS):
        for j, (p, nome) in enumerate(PERFIS):
            a = ax[i, j]; t, y, yc, yk = carrega(p, cen)             # so o comite (as 10 redes estao na Fig. do FUDS)
            a.axhline(0, color="black", lw=0.4, zorder=2)
            a.plot(t, yc - y, color=VERMELHO, lw=0.4, zorder=3)
            if cen == "ref_bias":                                   # inicio do bias (metade do ensaio)
                a.axvline(t[-1] / 2, color="black", lw=0.5, ls=(0, (2, 2)), zorder=2)
            a.set_ylim(*lim[cen]); a.set_xlim(0, t[-1])
            a.xaxis.set_major_locator(mticker.MultipleLocator(10 if p == "val100" else 50))
            a.yaxis.set_major_locator(mticker.MultipleLocator(10 if cen == "ref_ruido" else 5))
            a.xaxis.set_major_formatter(vir); a.yaxis.set_major_formatter(vir)
            if i == 0: a.text(0.5, 1.2, nome, transform=a.transAxes, ha="center", va="bottom", fontsize=8.5)
            if i == 2: a.set_xlabel("Tempo (min)", labelpad=1)
        ax[i, 0].text(0.0, 1.03, tit, transform=ax[i, 0].transAxes, ha="left", va="bottom", fontweight="bold")
    fig.supylabel("Erro do SoC (p.p.)", x=0.008, y=(TOP + BOT) / 2, fontsize=8)
    h = [Line2D([], [], color=VERMELHO, lw=0.8), Line2D([], [], color="black", lw=0.6, ls=(0, (2, 2)))]
    fig.legend(h, ["Comitê de 10 redes (sorteio 1)", "Início do $bias$"], loc="upper center", ncol=3, frameon=False,
               bbox_to_anchor=(0.53, 1.0), handlelength=2.0, columnspacing=1.6)
    salvar(fig, "fig_erro_cenarios_r1_v2")   # a versao de 3,75 pol fica guardada


if __name__ == "__main__":
    print("Fonte (so leitura):", PASTA_LSTM)
    confere(pd.read_csv(PASTA_LSTM / "metricas_MC_todos_LSTM.csv"))
    fig_fuds()
    fig_grade()
    print("Pronto.")
