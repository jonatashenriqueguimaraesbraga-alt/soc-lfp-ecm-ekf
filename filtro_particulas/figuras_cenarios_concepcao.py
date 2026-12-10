# -*- coding: utf-8 -*-
# figuras_cenarios_concepcao.py
# Trabalho final de Concepcao de Veiculos Inteligentes (EKF x FP) - figuras novas e refeitas (28/11/2026)
# Pedido do orientador no artigo de Controle: mostrar mais cenarios e mais sorteios em grafico.
# Usa SO resultados ja salvos pelo teste_final_fp.m (nenhuma simulacao nova):
#   fp_teste.mat        -> series completas de 1 s do sorteio 1 (18 casos: 3 perfis x 3 cenarios x SoC0 100/90%)
#   fp_teste_todos.csv  -> metricas de todos os 20 sorteios
# Antes de desenhar, confere que o RMSE e o erro maximo recalculados das series = fp_teste_todos.csv.
# Saidas (nomes novos; as figuras antigas nao sao apagadas):
#   figA_soc_fuds_nominal_SoC0_90_v2      - Fig. A refeita (sem marcadores, linhas finas, verdadeiro preto)
#   figB_soc_fuds_ref_bias_SoC0_100_v2    - Fig. B refeita
#   figE_erro_cenarios_r1                 - erro no tempo: 4 cenarios x 3 perfis (2 colunas)
#   figF_sorteios_nominal_SoC0_90         - RMSE e erro final dos 20 sorteios (nominal, SoC0 90%)
# 07/12/2026: so as cores mudaram (CC #D62728, EKF #1F77B4, FP #FF7F0E); tracejados, tamanhos e dados iguais
# Uso: python figuras_cenarios_concepcao.py  (opcional: "<pasta resultados>" "<pasta de saida>")

# ===================== CONFIGURACOES (mudar so aqui) =====================
from pathlib import Path
import sys
RES = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "resultados"   # filtro_particulas/resultados (criada pelo teste_final_fp.m)
SAIDA = Path(sys.argv[2]) if len(sys.argv) > 2 else RES / "figuras_artigo"                         # saida
LARG1, LARG2 = 3.5, 7.16                       # 1 e 2 colunas do IEEEtran (pol)
# ==========================================================================

import numpy as np
import pandas as pd
import scipy.io as sio
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator
from matplotlib.lines import Line2D

# estilo do artigo de Controle (fig_cenarios.py): Times 8 pt, tracos para dentro, grade clara, legenda com moldura
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "TeX Gyre Termes", "Liberation Serif"],
    "mathtext.fontset": "stix", "font.size": 8, "axes.labelsize": 8.5, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 7.5, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.direction": "in", "ytick.direction": "in",
    "xtick.top": True, "ytick.right": True, "axes.grid": True, "grid.linewidth": 0.3, "grid.color": "0.82",
    "pdf.fonttype": 42})
# cores iguais as dos slides e do video (07/12/2026): verdadeiro preto, CC vermelho, EKF azul, FP laranja;
# estilo de linha diferente para leitura em P&B
COR = {"verd": "black", "CC": "#D62728", "EKF": "#1F77B4", "FP": "#FF7F0E"}
LS = {"CC": (0, (5, 2)), "EKF": (0, (6, 1.5, 1.2, 1.5)), "FP": "-"}
LW = {"CC": 0.85, "EKF": 0.85, "FP": 0.6}
MK = {"CC": "s", "EKF": "o", "FP": "^"}        # so na figura dos sorteios (pontos), nunca nas curvas
CHAVE = {"CC": "Soc_cc", "EKF": "Soc_ekf", "FP": "Soc_fp"}
vir = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",").replace("-", "−"))
pct = lambda x: f"{x:.2f}".replace(".", ",")
PERFIS = [("val100", "val100"), ("fuds", "FUDS"), ("us06", "US06")]

S = sio.loadmat(RES / "fp_teste.mat", squeeze_me=True, struct_as_record=False)["series"]   # sorteio 1
TAB = pd.read_csv(RES / "fp_teste_todos.csv")                                              # 20 sorteios


def caso(p, cen, s0):                          # series de um caso (tudo em %)
    for x in S:
        if x.perfil == p and x.cenario == cen and int(x.Soc0_est_pct) == s0:
            v = 100 * x.Soc_ref
            return x.t_min, v, {m: 100 * getattr(x, CHAVE[m]) for m in CHAVE}, x.I_med
    raise KeyError((p, cen, s0))


def confere():                                 # RMSE e erro maximo das series x tabela (sorteio 1)
    mx = 0
    for x in S:
        v = 100 * x.Soc_ref
        for m in CHAVE:
            e = 100 * getattr(x, CHAVE[m]) - v
            q = TAB[(TAB.perfil == x.perfil) & (TAB.cenario == x.cenario) & (TAB.Soc0_est_pct == x.Soc0_est_pct)
                    & (TAB.sorteio == 1) & (TAB.metodo == m)].iloc[0]
            d = max(abs(np.sqrt(np.mean(e ** 2)) - q.rmse_pct), abs(np.abs(e).max() - q.erro_max_pct))
            assert d < 1e-6, (x.perfil, x.cenario, x.Soc0_est_pct, m, d)
            mx = max(mx, d)
    print(f"  conferido: 18 casos x 3 metodos, diferenca maxima de RMSE/erro maximo = {mx:.1e} p.p.")


def rmse(e): return float(np.sqrt(np.mean(e ** 2)))


def curvas(a, t, v, est, erro=True):           # desenha CC, EKF, FP (todas as amostras) e o verdadeiro
    h = {}
    for m in ("CC", "EKF", "FP"):
        y = est[m] - v if erro else est[m]
        h[m], = a.plot(t, y, color=COR[m], lw=LW[m], ls=LS[m], zorder={"CC": 3, "EKF": 4, "FP": 5}[m])
    if not erro:
        h["verd"], = a.plot(t, v, color=COR["verd"], lw=0.6, zorder=6)
    return h


def faixa(a):                                  # faixa de +-2 p.p. e linha do zero no grafico de erro
    a.axhspan(-2, 2, color="0.92", zorder=0, lw=0); a.axhline(0, color="0.45", lw=0.5, zorder=1)


def salvar(fig, nome):
    SAIDA.mkdir(parents=True, exist_ok=True)
    fig.savefig(SAIDA / f"{nome}.pdf"); fig.savefig(SAIDA / f"{nome}.png", dpi=300); plt.close(fig)
    print("  figura salva:", nome)


# ---------- Fig. A refeita: FUDS nominal, SoC0 90% ----------
def figA():
    t, v, est, I = caso("fuds", "nominal", 90); r = {m: rmse(est[m] - v) for m in est}
    fig = plt.figure(figsize=(LARG1, 5.3))
    gs = fig.add_gridspec(5, 1, height_ratios=[0.8, 1.1, 0.9, 0.2, 0.9], hspace=0.3, left=0.15, right=0.97, top=0.89, bottom=0.07)
    a = [fig.add_subplot(gs[k]) for k in (0, 1, 2, 4)]                  # linha 3 vazia: espaco entre (c) e (d)
    a[0].plot(t, I, color="0.35", lw=0.3); a[0].set_ylabel("Corrente (A)"); a[0].set_xlim(0, t[-1]); a[0].set_ylim(-0.1, 3)
    h = curvas(a[1], t, v, est, erro=False); a[1].set_ylabel("SoC (%)"); a[1].set_xlim(0, t[-1]); a[1].set_ylim(-5, 115)
    a[1].yaxis.set_major_locator(MultipleLocator(25))
    faixa(a[2]); curvas(a[2], t, v, est); a[2].set_ylabel("Erro do SoC (p.p.)"); a[2].set_xlim(0, t[-1]); a[2].set_ylim(-12.5, 12.5)
    faixa(a[3]); curvas(a[3], t, v, est); a[3].set_ylabel("Erro do SoC (p.p.)"); a[3].set_xlim(0, 10); a[3].set_ylim(-12.5, 12.5)
    for k, tit in enumerate(("(a) Corrente medida", "(b) SoC", "(c) Erro do SoC", "(d) Erro do SoC nos primeiros 10 min")):
        a[k].text(0.0, 1.03, tit, transform=a[k].transAxes, ha="left", va="bottom")
        a[k].xaxis.set_major_formatter(vir); a[k].yaxis.set_major_formatter(vir)
        if k == 2: a[k].set_xlabel("Tempo (min)", labelpad=1)
        if k < 2: plt.setp(a[k].get_xticklabels(), visible=False)          # (a), (b) e (c) tem o mesmo eixo
    a[3].set_xlabel("Tempo (min)", labelpad=1)
    for k in (2, 3): a[k].yaxis.set_major_locator(MultipleLocator(5))
    fig.legend([h["verd"], h["CC"], h["EKF"], h["FP"]], ["SoC verdadeiro", f"CC (RMSE {pct(r['CC'])}%)",
               f"EKF (RMSE {pct(r['EKF'])}%)", f"FP (RMSE {pct(r['FP'])}%)"], loc="upper center", bbox_to_anchor=(0.56, 0.998),
               ncol=2, frameon=True, fancybox=False, edgecolor="0.3", framealpha=1, handlelength=2.6, columnspacing=1.0, borderpad=0.35)
    salvar(fig, "figA_soc_fuds_nominal_SoC0_90_v2"); return r


# ---------- Fig. B refeita: FUDS com bias, SoC0 100% ----------
def figB():
    t, v, est, _ = caso("fuds", "ref_bias", 100); r = {m: rmse(est[m] - v) for m in est}; tb = t[-1] / 2
    fig = plt.figure(figsize=(LARG1, 3.55))
    gs = fig.add_gridspec(2, 1, height_ratios=[1.1, 1], hspace=0.38, left=0.15, right=0.97, top=0.765, bottom=0.11)
    a1 = fig.add_subplot(gs[0]); a2 = fig.add_subplot(gs[1])
    h = curvas(a1, t, v, est, erro=False); a1.axhline(0, color="0.45", lw=0.5, zorder=1)
    a1.set_ylabel("SoC (%)"); a1.set_ylim(-20, 108); a1.yaxis.set_major_locator(MultipleLocator(20))
    faixa(a2); curvas(a2, t, v, est); a2.set_ylabel("Erro do SoC (p.p.)"); a2.set_ylim(-20, 4); a2.yaxis.set_major_locator(MultipleLocator(5))
    for a, tit in ((a1, "(a) SoC"), (a2, "(b) Erro do SoC")):
        a.axvline(tb, color="black", lw=0.6, ls=(0, (2, 2)), zorder=2); a.set_xlim(0, t[-1])
        a.text(0.0, 1.03, tit, transform=a.transAxes, ha="left", va="bottom")
        a.xaxis.set_major_formatter(vir); a.yaxis.set_major_formatter(vir); a.xaxis.set_major_locator(MultipleLocator(50))
    a2.set_xlabel("Tempo (min)", labelpad=1)
    hb = Line2D([], [], color="black", lw=0.6, ls=(0, (2, 2)))
    fig.legend([h["verd"], h["CC"], h["EKF"], h["FP"], hb], ["SoC verdadeiro", f"CC (RMSE {pct(r['CC'])}%)",
               f"EKF (RMSE {pct(r['EKF'])}%)", f"FP (RMSE {pct(r['FP'])}%)", "Início do $bias$"], loc="upper center",
               bbox_to_anchor=(0.56, 0.998), ncol=2, frameon=True, fancybox=False, edgecolor="0.3", framealpha=1,
               handlelength=2.6, columnspacing=1.0, borderpad=0.35)
    salvar(fig, "figB_soc_fuds_ref_bias_SoC0_100_v2"); return r


# ---------- Fig. E nova: erro no tempo, 4 cenarios x 3 perfis (sorteio 1) ----------
def figE():
    linhas = [("nominal", 100, "(a) Nominal, SoC inicial 100%", (-3, 2), 1),
              ("nominal", 90, "(b) Nominal, SoC inicial 90%", (-12.5, 12.5), 5),
              ("ref_bias", 100, "(c) $Bias$ de 0,15 A, SoC inicial 100%", (-20, 3), 5),
              ("ref_ruido", 100, "(d) Ruído de 0,2 A$^2$, SoC inicial 100%", (-3, 3), 1)]
    fig, ax = plt.subplots(4, 3, figsize=(LARG2, 5.4), sharey="row", sharex="col",
                           gridspec_kw=dict(hspace=0.5, wspace=0.08, left=0.07, right=0.99, top=0.885, bottom=0.075))
    tab = {}
    for i, (cen, s0, tit, yl, passo) in enumerate(linhas):
        for j, (p, nome) in enumerate(PERFIS):
            a = ax[i, j]; t, v, est, _ = caso(p, cen, s0); faixa(a); curvas(a, t, v, est)
            if cen == "ref_bias": a.axvline(t[-1] / 2, color="black", lw=0.6, ls=(0, (2, 2)), zorder=2)
            tab[(p, cen, s0)] = {m: round(rmse(est[m] - v), 2) for m in est}
            a.set_ylim(*yl); a.set_xlim(0, t[-1]); a.yaxis.set_major_locator(MultipleLocator(passo))
            a.xaxis.set_major_locator(MultipleLocator(10 if p == "val100" else 50))
            a.xaxis.set_major_formatter(vir); a.yaxis.set_major_formatter(vir)
            if i == 0: a.text(0.5, 1.24, nome, transform=a.transAxes, fontsize=8.5, ha="center", va="bottom")
            if j == 0: a.set_ylabel("Erro do SoC (p.p.)")
            if i == 3: a.set_xlabel("Tempo (min)", labelpad=1)
        ax[i, 0].text(0.0, 1.04, tit, transform=ax[i, 0].transAxes, ha="left", va="bottom", fontweight="bold")
    h = [Line2D([], [], color=COR[m], lw=LW[m] + 0.1, ls=LS[m]) for m in ("CC", "EKF", "FP")] + \
        [Line2D([], [], color="black", lw=0.6, ls=(0, (2, 2)))]
    fig.legend(h, ["CC", "EKF", "FP", "Início do $bias$"], loc="upper center", bbox_to_anchor=(0.53, 0.997), ncol=4,
               frameon=True, fancybox=False, edgecolor="0.3", handlelength=2.8, columnspacing=1.6, borderpad=0.35)
    salvar(fig, "figE_erro_cenarios_r1"); return tab


# ---------- Fig. F nova: os 20 sorteios, nominal, SoC0 90% ----------
def figF():
    q = TAB[(TAB.cenario == "nominal") & (TAB.Soc0_est_pct == 90)]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(LARG1, 3.4), sharex=True,
                                 gridspec_kw=dict(hspace=0.3, left=0.15, right=0.97, top=0.86, bottom=0.08))
    rng = np.random.default_rng(0)                                       # so para espalhar os pontos na horizontal
    for j, (p, _) in enumerate(PERFIS):
        for d, m in zip((-0.25, 0.0, 0.25), ("CC", "EKF", "FP")):
            x = q[(q.perfil == p) & (q.metodo == m)].sort_values("sorteio")
            assert len(x) == 20
            xs = j + d + rng.uniform(-0.06, 0.06, 20)
            kw = dict(ls="none", marker=MK[m], ms=3.2, mfc="none" if m == "CC" else COR[m], mec=COR[m], mew=0.6, zorder=3)
            a1.plot(xs, x.rmse_pct, **kw); a2.plot(xs, x.erro_final_pct, **kw)
    a1.set_yscale("log"); a1.set_ylim(0.03, 60); a1.set_ylabel("RMSE (%)")
    a1.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace(".", ",")))
    faixa(a2); a2.set_ylim(-12.5, 6.5); a2.yaxis.set_major_locator(MultipleLocator(5)); a2.yaxis.set_major_formatter(vir)
    a2.set_ylabel("Erro final do SoC (p.p.)")
    a2.set_xticks([0, 1, 2]); a2.set_xticklabels([n for _, n in PERFIS]); a2.set_xlim(-0.5, 2.5)
    for a, tit in ((a1, "(a) RMSE de cada sorteio"), (a2, "(b) Erro no fim do perfil, com a faixa de $\\pm$2 p.p.")):
        a.text(0.0, 1.03, tit, transform=a.transAxes, ha="left", va="bottom"); a.grid(axis="x", visible=False)
    h = [Line2D([], [], ls="none", marker=MK[m], ms=3.5, mfc="none" if m == "CC" else COR[m], mec=COR[m], mew=0.6) for m in ("CC", "EKF", "FP")]
    fig.legend(h, ["CC", "EKF", "FP"], loc="upper center", bbox_to_anchor=(0.56, 0.998), ncol=3, frameon=True,
               fancybox=False, edgecolor="0.3", handlelength=1.2, columnspacing=1.6, borderpad=0.35)
    salvar(fig, "figF_sorteios_nominal_SoC0_90")


if __name__ == "__main__":
    confere()
    print("  Fig A RMSE:", figA())
    print("  Fig B RMSE:", figB())
    print("  Fig E RMSE:", figE())
    figF()
    print("Pronto.")
