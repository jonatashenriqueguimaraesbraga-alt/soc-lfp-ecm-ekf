"""CC e EKF em Python, copia linha a linha de cc_passo.m / ekf_passo.m / parametros_bat.m / configuracao.m (modo AF).
So para desenhar as figuras de cenarios; a validacao compara o RMSE com o metricas_comparacao_todos.csv do MATLAB."""
import numpy as np
Cn = 1.462*3600; eta = 1.0
Soc_tab = np.array([100,95,90,85,80,70,60,50,40,30,20,15,10,5,0])[::-1]/100
R0  = np.array([0.225,0.081,0.086,0.092,0.098,0.090,0.082,0.075,0.084,0.090,0.099,0.104,0.102,0.087,0.013])[::-1]
R1  = np.array([0.083,0.015,0.015,0.036,0.015,0.016,0.017,0.041,0.038,0.019,0.025,0.021,0.038,0.011,0.338])[::-1]
C1  = np.array([30.23,15.88,108.20,126.60,158.10,135.10,15.09,20.26,29.72,148.20,100.50,120.80,33.16,153.70,159.90])[::-1]
OCV = np.array([3.612,3.326,3.327,3.326,3.325,3.313,3.289,3.287,3.286,3.277,3.240,3.212,3.204,3.140,2.814])[::-1]
def grad_matlab(F, x):            # gradient(F,x) do MATLAB: diferenca central (F(i+1)-F(i-1))/(x(i+1)-x(i-1)); bordas unilaterais
    g = np.empty_like(F); g[1:-1] = (F[2:]-F[:-2])/(x[2:]-x[:-2]); g[0] = (F[1]-F[0])/(x[1]-x[0]); g[-1] = (F[-1]-F[-2])/(x[-1]-x[-2]); return g
dOCV = grad_matlab(OCV, Soc_tab)
P0 = np.diag([0.95/100**2, 8/1000**2]); Q = np.diag([9.99e-10/100**2, 10/1000**2]); R = 8/1000**2; Ts = 1.0
it = lambda y, s: np.interp(min(max(s,0.0),1.0), Soc_tab, y)

def cc(I, s0):
    s = np.empty(len(I)); s[0] = s0
    for k in range(len(I)-1): s[k+1] = s[k] - Ts*eta/Cn*I[k]
    return s

def ekf(I, V, s0):
    N = len(I); x = np.array([s0, 0.0]); P = P0.copy(); out = np.empty(N); out[0] = s0
    for k in range(N-1):
        r1, c1 = it(R1, x[0]), it(C1, x[0]); a = np.exp(-Ts/(r1*c1)); b = r1*(1-a)
        A = np.array([[1,0],[0,a]])
        xp = np.array([x[0]-Ts*eta/Cn*I[k], a*x[1]+b*I[k]]); Pp = A@P@A.T + Q
        H = np.array([it(dOCV, xp[0]), -1.0])
        K = Pp@H / (H@Pp@H + R)
        vp = it(OCV, xp[0]) - xp[1] - it(R0, xp[0])*I[k+1]
        x = xp + K*(V[k+1]-vp); P = (np.eye(2)-np.outer(K,H))@Pp; out[k+1] = x[0]
    return out
