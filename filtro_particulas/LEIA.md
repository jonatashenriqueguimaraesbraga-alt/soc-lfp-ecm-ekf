# filtro_particulas — Filtro de partículas × EKF (trabalho final de Concepção de Veículos Inteligentes)

Os dados (.csv a 1 s) são gerados pelo `matlab_cc_ekf/` e ficam em `matlab_cc_ekf/resultados ekf/`
(`dados_lstm` para o val100 e `dados_lstm_v10` para FUDS, US06 e validação). Os scripts acham essa pasta
sozinhos a partir da própria localização; não há caminho de computador para ajustar.
Rodar no MATLAB com esta pasta (`filtro_particulas`) como pasta atual; os resultados vão para `filtro_particulas/resultados/`.

## Arquivos
Cópias sem mudança do `matlab_cc_ekf` (o EKF é o mesmo):
`parametros_bat.m`, `coef_rc.m`, `ekf_passo.m`, `cc_passo.m`, `metricas_erro.m`, `aplicar_estilo_artigo.m`.

Do filtro de partículas:
- `fp_passo.m` — um passo do FP (predição, peso pela tensão, Neff, média ponderada, low variance).
- `low_variance.m` — reamostragem low variance (devolve índices).
- `fp_bat.m` — FP num perfil inteiro (inicialização da nuvem e laço).
- `ekf_perfil.m`, `cc_perfil.m` — EKF e CC num perfil inteiro.
- `carregar_validacao.m` — lê um perfil de validação e soma bias ou ruído na corrente.
- `teste_rapido_fp.m` — um perfil, um sorteio, figuras e tempo por amostra.
- `validacao_fp.m` — escolhas do FP só na validação, em 3 etapas: `sigma0` → `diversidade` → `N`.
- `carregar_teste.m` — lê um perfil de teste (val100, FUDS, US06) já com o cenário aplicado.
- `teste_final_fp.m` — CC, EKF, FP (σ0 = 5, N = 100) e FP com R = (30 mV)² nos perfis de teste, 20 sorteios.
- `figuras_artigo_fp.m` — Fig. C do artigo (RMSE e tempo × N, validação). Com `refazer_AB = true`, também as versões antigas das Figs. A e B.
- `figuras_cenarios_concepcao.py` — Figs. A, B, E e F do artigo final (Python, lê `resultados/fp_teste.mat` e `resultados/fp_teste_todos.csv`; não simula nada). Precisa de numpy, scipy, pandas e matplotlib.
- `video_nuvem_fp.m` — vídeo MP4 (16:9) da nuvem de partículas no FUDS nominal, SoC0 90%, sorteio 1, e Fig. D (nuvem em t = 0 s, 1 s e 10 min). Confere que o FP é idêntico ao do teste final.
- `video/video_nuvem_fuds_nominal_SoC0_90.mp4` — o vídeo apresentado (23,7 s).

## Ordem
0. Gerar os dados no `matlab_cc_ekf/` (ver o README da raiz).
1. `teste_rapido_fp` (s207, nominal, SoC0 90%, N = 500, σ0 = 5 p.p.).
2. `validacao_fp` com `etapa = 'sigma0'`.
3. Preencher `sigma0_escolhido_pp`, rodar `etapa = 'diversidade'`.
4. Preencher `diversidade_escolhida`, rodar `etapa = 'N'`.
5. `teste_final_fp` (escolhas congeladas: σ0 = 5 p.p., sem diversidade, N = 100).
6. Figuras e vídeo: `figuras_artigo_fp` (Fig. C), `python figuras_cenarios_concepcao.py` (Figs. A, B, E e F) e `video_nuvem_fp` (vídeo e Fig. D).

Resultados em `filtro_particulas/resultados/` (.csv, .mat e .png com o nome da etapa/configuração); figuras em `resultados/figuras_artigo/`.
