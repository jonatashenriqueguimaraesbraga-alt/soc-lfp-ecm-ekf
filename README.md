# Estimação do estado de carga (SoC) de uma célula LiFePO4: contagem de Coulomb, EKF, filtro de partículas e LSTM

Códigos dos trabalhos finais de quatro disciplinas do Programa de Pós-Graduação em Engenharia de Sistemas e Automação (PPGESA/UFLA, 2026/2). Todos usam a mesma célula simulada e a mesma cadeia de avaliação.

| Disciplina | Artigo | Pasta |
|---|---|---|
| PESI004 – Sistemas de Controle Automotivo | CC × EKF × LSTM | `matlab_cc_ekf/` e `lstm_colab/` |
| Concepção de Veículos Inteligentes | EKF × filtro de partículas | `filtro_particulas/` (usa os dados gerados em `matlab_cc_ekf/`) |
| PSI525 – Identificação de Sistemas Dinâmicos | LSTM como modelo caixa-preta (sensor virtual do SoC) | `lstm_colab/` e `analises_python/analise_identificacao.py` |
| PSI534 – Introdução às Redes Neurais Artificiais | Projeto da rede LSTM, inicializações e comitê | `lstm_colab/` e `analises_python/analise_redes.py` |

## Célula e modelo

- Célula LiFePO4 18650 de 1400 mAh. Parâmetros de C. A. Villarraga Solís, dissertação de mestrado (2025): Tabela 7 (ECM a 20 °C), Tabela 6 (capacidade de 1,462 Ah) e Tabela 11 (P0, Q e R do EKF).
- A célula simulada usa o ECM de **três** ramos RC da Tabela 7, com passo de 0,02 s. Os estimadores usam **um** ramo RC, com passo de 1 s.
- Os ramos RC são discretizados na forma exata: `V[k+1] = a·V[k] + R·(1−a)·i[k]`, com `a = exp(−T/(R·C))`.
- Sensores simulados a cada 1 s: ruído de base na corrente (14,6 mA) e na tensão (2,83 mV), mais os cenários de *bias* de 0,15 A e de ruído de variância 0,2 A² da referência.
- Perfis de teste: val100 (validação da referência), FUDS e US06. A corrente dos ciclos FUDS, US06 e DST (`matlab_cc_ekf/perfis_padrao/`) vem dos ensaios públicos do CALCE (University of Maryland), escalada para a célula e sem regeneração.

Todos os resultados são de simulação. Os parâmetros da LSTM e as covariâncias dos filtros serão ajustados de novo com dados de ensaio.

## Pastas

### `matlab_cc_ekf/` (MATLAB, testado no R2025b)
| Arquivo | Função |
|---|---|
| `configuracao.m` | Todos os ajustes (modo AF/AP, passos, sensores, P0/Q/R, SoC inicial) |
| `parametros_bat.m`, `coef_rc.m` | Parâmetros da célula (Tabelas 5, 6 e 7) e coeficientes dos ramos RC |
| `perfil_*.m` | Perfis de corrente (HPPC, val100, val60, degraus, aleatórios, ciclos padrão) |
| `simulacao_dados.m`, `ecm3_passo.m`, `sensores_simulados.m` | Célula de três ramos RC e sensores |
| `cc_bat.m`, `cc_passo.m` | Contagem de Coulomb |
| `ekf_bat.m`, `ekf_passo.m`, `ecm_passo.m` | EKF de um ramo RC |
| `metricas_erro.m` | RMSE, erro máximo, convergência e tempo (mesma função usada para a LSTM) |
| `gerar_dados_lstm_v10.m`, `rodar_cenarios.m`, `exportar_csv.m` | Gera os .csv de treino, validação e teste (corrente, tensão e SoC a 1 s) |
| `comparacao_final.m` | Comparação final CC × EKF × LSTM (tabela e figuras do artigo de Controle) |
| `main.m` | Roda um perfil com CC e EKF e mostra os gráficos |
| `carregar_dados_reais.m` | Leitura de dados de ensaio no mesmo formato (etapa futura) |

Arquivos `*_hppc.m`, `simulacao_bat.m`, `figuras_artigo.m` e `figuras_slides.m` são da apresentação parcial (ECM de um ramo, passo de 0,02 s).

### `lstm_colab/` (Python, Google Colab)
`L2_LSTM_SoC.ipynb`: rede com uma camada LSTM e saída linear em PyTorch. Entradas: corrente e tensão medidas; saída: SoC a cada 1 s. Escolha de neurônios e taxa de aprendizado pela validação, treino com 10 sementes e comitê (média das 10 redes). Os .csv gerados no MATLAB são lidos de uma pasta do Google Drive (ajustar o caminho na primeira célula).

### `filtro_particulas/` (MATLAB)
Filtro de partículas com reamostragem de baixa variância e comparação com o EKF e a CC. Ordem de execução e descrição de cada arquivo em `LEIA.md`. Inclui o script das figuras do artigo final (`figuras_cenarios_concepcao.py`) e o vídeo da nuvem de partículas (`video/`). Os dados são lidos de `matlab_cc_ekf/resultados ekf/`, sem caminho para ajustar.

### `analises_python/`
Análises e figuras feitas sobre os resultados já salvos (não treinam a rede nem simulam a célula):
- `analise_identificacao.py`: FIT em simulação livre, erro por faixa de SoC e análise de resíduos (FAC e FCC).
- `analise_redes.py`: busca de hiperparâmetros, efeito das sementes e comitês de 5 e 10 redes.
- `ler_historico_pt.py`: extrai o RMSE por época gravado nos `.pt` do notebook (sem PyTorch). Uso: `python ler_historico_pt.py <pasta dos .pt> resultados/historico_treino_epocas.csv`.
- `figuras_artigo_redes_v2.py` e `figuras_cenarios_redes.py`: figuras do artigo final de Redes Neurais (rodar depois do `analise_redes.py`).
- `figuras_cenarios_controle.py` e `cc_ekf.py`: figuras do artigo final de Controle (CC e EKF refeitos em Python, linha a linha do MATLAB, conferidos pelo RMSE do `comparacao_final`).

Precisam de `numpy`, `pandas` e `matplotlib`. Leem `matlab_cc_ekf/resultados ekf/` (ou a pasta passada como argumento) e gravam em `analises_python/resultados/` e `analises_python/figuras/`.

## Ordem para reproduzir
Nenhum caminho de computador precisa ser ajustado: tudo é relativo à pasta do repositório. Os scripts do MATLAB em `matlab_cc_ekf/` devem rodar com essa pasta como pasta atual; os dados e resultados ficam em `matlab_cc_ekf/resultados ekf/`.
1. MATLAB (`matlab_cc_ekf/`): `gerar_dados_lstm` (val100), `gerar_dados_lstm_extra` e `gerar_dados_lstm_v10` (FUDS, US06, DST e perfis aleatórios). Geram os .csv de treino, validação e teste em `resultados ekf/dados_lstm*`.
2. MATLAB: `rodar_cenarios` (CC e EKF nos mesmos sorteios de teste; grava `metricas_MC_todos.csv`).
3. Colab: enviar as pastas `dados_lstm*` para o Drive (`pasta_base` na primeira célula), rodar `L2_LSTM_SoC.ipynb` e baixar a pasta de resultados da rodada para `matlab_cc_ekf/resultados ekf/resultados_lstm_v10_10s`.
4. MATLAB: `comparacao_final` (CC × EKF × LSTM).
5. MATLAB: pasta `filtro_particulas/`, na ordem do `LEIA.md` (inclui figuras e vídeo).
6. Python (`analises_python/`): `analise_identificacao.py`, `analise_redes.py` e, para as figuras dos artigos finais, `figuras_artigo_redes_v2.py`, `figuras_cenarios_redes.py` e `figuras_cenarios_controle.py`.

## Autor
Jônatas H. G. Braga – PPGESA/UFLA. Orientador: Prof. André Murilo de Almeida Pinto.
