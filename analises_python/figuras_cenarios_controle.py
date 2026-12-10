"""Figuras do artigo final (PESI004) a partir dos dados salvos de teste (sorteio 1), 28/11/2026.
Uso: python figuras_cenarios_controle.py  (opcional: "<pasta resultados ekf>"); saida em analises_python/figuras.
CC e EKF: cc_ekf.py (copia de cc_passo/ekf_passo do MATLAB; RMSE identico ao metricas_comparacao_todos.csv);
LSTM: comite de 10 redes (previsoes salvas do Colab). Nenhuma simulacao nem treino novo.
Saidas: Fig. 4 (SoC e erro, FUDS, 90%), Fig. 5 (erro: 4 cenarios x 3 perfis), Fig. 6 (EKF, US06, 90%, 20 sorteios)."""
import numpy as np, pandas as pd, matplotlib, sys
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator
from pathlib import Path
PASTA_SCRIPT = Path(__file__).resolve().parent                     # pasta deste script (analises_python)
sys.path.insert(0, str(PASTA_SCRIPT)); from cc_ekf import cc, ekf
B = (sys.argv[1] if len(sys.argv) > 1 else str(PASTA_SCRIPT.parent / "matlab_cc_ekf" / "resultados ekf")).rstrip("/\\") + "/"   # pasta criada pelo MATLAB
FIG = PASTA_SCRIPT / "figuras"; FIG.mkdir(exist_ok=True)           # saida das figuras
COR = {"verd":"black","CC":"#D62728","EKF":"#1F77B4","LSTM":"#2CA02C"}
LS_CC, LS_EKF = (0,(5,2)), (0,(6,1.5,1.2,1.5))
plt.rcParams.update({"font.family":"serif","font.serif":["Times New Roman","TeX Gyre Termes","Liberation Serif"],
    "mathtext.fontset":"stix","font.size":8,"axes.labelsize":8.5,"xtick.labelsize":8,"ytick.labelsize":8,
    "legend.fontsize":7.5,"axes.linewidth":0.6,"xtick.major.width":0.6,"ytick.major.width":0.6,
    "xtick.major.size":2.5,"ytick.major.size":2.5,"xtick.direction":"in","ytick.direction":"in",
    "xtick.top":True,"ytick.right":True,"axes.grid":True,"grid.linewidth":0.3,"grid.color":"0.82","pdf.fonttype":42})
vir = FuncFormatter(lambda v,_: f"{v:g}".replace(".",",").replace("-","−"))
pct = lambda x: f"{x:.2f}".replace(".",",")
PASTA = {"val100":"dados_lstm","fuds":"dados_lstm_v10","us06":"dados_lstm_v10"}

def carrega(p, cen, r=1):
    d = pd.read_csv(B+f"{PASTA[p]}/dados_lstm_teste_{p}_p3_{cen}_r{r}_1s.csv")
    pr = pd.read_csv(B+f"resultados_lstm_v10_10s/previsoes/previsao_dados_lstm_teste_{p}_p3_{cen}_r{r}_1s.csv")
    return d.t_min.values, d.I_medido.values, d.Vt_medido.values, 100*d.Soc.values, 100*pr.Soc_lstm_media.values

def estima(p, cen, s0):
    t, I, V, s, l = carrega(p, cen)
    return t, s, {"CC":100*cc(I,s0/100), "EKF":100*ekf(I,V,s0/100), "LSTM":l}

def desenha_erros(ax, t, s, est, passo=10):
    k = slice(None, None, passo)
    ax.axhline(0, color="0.45", lw=0.6, zorder=1)
    ax.plot(t, est["LSTM"]-s, color=COR["LSTM"], lw=0.4, zorder=2)        # LSTM: todas as amostras
    ax.plot(t[k], (est["CC"]-s)[k], color=COR["CC"], lw=0.85, ls=LS_CC, zorder=3)
    e = est["EKF"]-s; ax.plot(t, e, color=COR["EKF"], lw=0.85, ls=LS_EKF, zorder=4)   # EKF: todas as amostras (preserva o pico inicial)

def rmse(e): return float(np.sqrt(np.mean(e**2)))

# ---------------- Fig. 4: FUDS, nominal, SoC inicial assumido 90% (sorteio 1) ----------------
def fig4(saida):
    t, s, est = estima("fuds","nominal",90)
    r = {k: rmse(v-s) for k,v in est.items()}
    fig = plt.figure(figsize=(3.5,3.75))
    gs = fig.add_gridspec(2,1,height_ratios=[1.25,1],hspace=0.12,left=0.15,right=0.97,top=0.85,bottom=0.115)
    a1 = fig.add_subplot(gs[0]); a2 = fig.add_subplot(gs[1], sharex=a1); k = slice(None,None,10)
    hL, = a1.plot(t, est["LSTM"], color=COR["LSTM"], lw=0.45, zorder=2)
    hC, = a1.plot(t[k], est["CC"][k], color=COR["CC"], lw=0.85, ls=LS_CC, zorder=3)
    hE, = a1.plot(t, est["EKF"], color=COR["EKF"], lw=0.85, ls=LS_EKF, zorder=4)
    hV, = a1.plot(t[k], s[k], color=COR["verd"], lw=0.8, zorder=5)
    a1.set_ylabel("SoC (%)"); a1.set_ylim(-10,115); a1.yaxis.set_major_locator(MultipleLocator(20)); plt.setp(a1.get_xticklabels(), visible=False)
    desenha_erros(a2, t, s, est)
    a2.set_ylabel("Erro do SoC (p.p.)"); a2.set_xlabel("Tempo (min)"); a2.set_ylim(-12.5,12.5); a2.yaxis.set_major_locator(MultipleLocator(5))
    a2.set_xlim(0,t[-1]); a2.xaxis.set_major_locator(MultipleLocator(50))
    for a in (a1,a2): a.xaxis.set_major_formatter(vir); a.yaxis.set_major_formatter(vir)
    fig.legend([hV,hC,hE,hL],["SoC verdadeiro",f"CC (RMSE {pct(r['CC'])}%)",f"EKF (RMSE {pct(r['EKF'])}%)",f"LSTM, comitê (RMSE {pct(r['LSTM'])}%)"],
               loc="upper center",bbox_to_anchor=(0.56,0.995),ncol=2,frameon=True,fancybox=False,edgecolor="0.3",framealpha=1,handlelength=2.6,columnspacing=1.0,borderpad=0.35)
    fig.savefig(saida); return r, float(est["EKF"].max())

# ---------------- Fig. 5: erro no tempo, 4 cenarios (linhas) x 3 perfis (colunas), sorteio 1 ----------------
def fig5(saida):
    perfis = [("val100","val100"),("fuds","FUDS"),("us06","US06")]
    linhas = [("nominal",100,"(a) Nominal, SoC inicial 100%",(-4,10)),
              ("nominal",90,"(b) Nominal, SoC inicial 90%",(-12.5,12.5)),
              ("ref_bias",100,"(c) Bias de 0,15 A",(-20,10)),
              ("ref_ruido",100,"(d) Ruído de 0,2 A²",(-10,32))]
    fig, ax = plt.subplots(4,3,figsize=(7.16,5.6),sharey="row",sharex="col",
                           gridspec_kw=dict(hspace=0.42,wspace=0.08,left=0.07,right=0.99,top=0.885,bottom=0.075))
    tab = {}
    for i,(cen,s0,tit,yl) in enumerate(linhas):
        for j,(p,nome) in enumerate(perfis):
            t, s, est = estima(p,cen,s0); a = ax[i,j]; desenha_erros(a,t,s,est)
            tab[(cen,s0,p)] = {k: round(rmse(v-s),2) for k,v in est.items()}
            a.set_ylim(*yl); a.set_xlim(0,t[-1]); a.xaxis.set_major_formatter(vir); a.yaxis.set_major_formatter(vir)
            a.xaxis.set_major_locator(MultipleLocator(10 if p=="val100" else 50))
            if i==0: a.text(0.5,1.24,nome,transform=a.transAxes,fontsize=8.5,ha="center",va="bottom")
            if j==0: a.set_ylabel("Erro do SoC (p.p.)")
            if i==3: a.set_xlabel("Tempo (min)")
        ax[i,0].text(0.0,1.04,tit,transform=ax[i,0].transAxes,fontsize=8,ha="left",va="bottom",fontweight="bold")
    h = [plt.Line2D([],[],color=COR["CC"],lw=0.85,ls=LS_CC), plt.Line2D([],[],color=COR["EKF"],lw=0.85,ls=LS_EKF), plt.Line2D([],[],color=COR["LSTM"],lw=0.8)]
    fig.legend(h,["CC","EKF","LSTM (comitê de 10 redes)"],loc="upper center",bbox_to_anchor=(0.53,0.997),ncol=3,frameon=True,fancybox=False,edgecolor="0.3",handlelength=2.8,columnspacing=1.6,borderpad=0.35)
    fig.savefig(saida); return tab

# ---------------- Fig. 6: EKF no US06, nominal, SoC inicial assumido 90%, 20 sorteios ----------------
def fig6(saida, m):
    fig, a = plt.subplots(figsize=(3.5,2.05)); fig.subplots_adjust(left=0.15,right=0.97,top=0.84,bottom=0.2)
    div = []
    for r in range(1,21):
        d = pd.read_csv(B+f"dados_lstm_v10/dados_lstm_teste_us06_p3_nominal_r{r}_1s.csv")
        e = 100*(ekf(d.I_medido.values,d.Vt_medido.values,0.9)-d.Soc.values); t = d.t_min.values
        r_py = rmse(e); r_mat = m[(m.perfil=="us06_p3")&(m.cenario_sensor=="nominal")&(m.Soc0_est_pct==90)&(m.metodo=="EKF (Tabela 11)")&(m.semente==r)].rmse_pct.values[0]
        assert abs(r_py-r_mat) < 1e-6, (r, r_py, r_mat)
        diverge = r_py > 10
        if diverge: div.append(r)
        a.plot(t, e, color=("#0B2E59" if diverge else COR["EKF"]), lw=(0.8 if diverge else 0.45), alpha=(1 if diverge else 0.55), zorder=(3 if diverge else 2))
    a.axhline(0,color="0.45",lw=0.6,zorder=1)
    a.set_xlim(0,t[-1]); a.set_ylim(-32,12); a.xaxis.set_major_locator(MultipleLocator(50)); a.yaxis.set_major_locator(MultipleLocator(10))
    a.xaxis.set_major_formatter(vir); a.yaxis.set_major_formatter(vir); a.set_xlabel("Tempo (min)"); a.set_ylabel("Erro do SoC (p.p.)")
    h = [plt.Line2D([],[],color=COR["EKF"],lw=0.8,alpha=0.7), plt.Line2D([],[],color="#0B2E59",lw=0.8)]
    fig.legend(h,[f"{20-len(div)} sorteios", f"{len(div)} sorteios que divergiram"],loc="upper center",bbox_to_anchor=(0.56,0.995),ncol=2,frameon=True,fancybox=False,edgecolor="0.3",handlelength=2.4,borderpad=0.35)
    fig.savefig(saida); return div

if __name__ == "__main__":
    m = pd.read_csv(B+"comparacao_AF/metricas_comparacao_todos.csv")
    print("Fig4", fig4(FIG/"soc_fuds_nominal_r1_SoC0_90_v3.pdf"))
    print("Fig5", fig5(FIG/"erro_cenarios_r1.pdf"))
    print("Fig6 divergentes:", fig6(FIG/"ekf_us06_SoC0_90_20sorteios.pdf", m))

# ---------------- Fig. 7: SoC no tempo, FUDS, bias e ruido (sorteio 1) ----------------
def fig7(saida):
    fig = plt.figure(figsize=(3.5,4.1))
    gs = fig.add_gridspec(2,1,hspace=0.32,left=0.15,right=0.97,top=0.83,bottom=0.1)
    tab = {}
    for i,(cen,tit) in enumerate([("ref_bias","(a) Bias de 0,15 A"),("ref_ruido","(b) Ruído de 0,2 A²")]):
        a = fig.add_subplot(gs[i]); t, s, est = estima("fuds",cen,100); k = slice(None,None,10)
        hL, = a.plot(t, est["LSTM"], color=COR["LSTM"], lw=0.4, zorder=2)
        hC, = a.plot(t[k], est["CC"][k], color=COR["CC"], lw=0.85, ls=LS_CC, zorder=3)
        hE, = a.plot(t, est["EKF"], color=COR["EKF"], lw=0.85, ls=LS_EKF, zorder=4)
        hV, = a.plot(t[k], s[k], color=COR["verd"], lw=0.8, zorder=5)
        tab[cen] = {kk: round(rmse(v-s),2) for kk,v in est.items()}
        a.set_xlim(0,t[-1]); a.set_ylim(-20,110); a.xaxis.set_major_locator(MultipleLocator(50)); a.yaxis.set_major_locator(MultipleLocator(20))
        a.xaxis.set_major_formatter(vir); a.yaxis.set_major_formatter(vir); a.set_ylabel("SoC (%)")
        a.text(0.0,1.03,tit,transform=a.transAxes,fontsize=8,ha="left",va="bottom",fontweight="bold")
        if i==1: a.set_xlabel("Tempo (min)")
    fig.legend([hV,hC,hE,hL],["SoC verdadeiro","CC","EKF","LSTM (comitê)"],loc="upper center",bbox_to_anchor=(0.56,0.995),ncol=2,
               frameon=True,fancybox=False,edgecolor="0.3",handlelength=2.6,columnspacing=1.2,borderpad=0.35)
    fig.savefig(saida); return tab

if __name__ == "__main__":
    print("Fig7", fig7(FIG/"soc_fuds_bias_ruido_r1.pdf"))
