# -*- coding: utf-8 -*-
# ler_historico_pt.py - le o historico de treino (RMSE por epoca) gravado dentro dos .pt do notebook,
# SEM precisar do PyTorch e SEM executar codigo do arquivo (unpickler restrito: so tipos basicos;
# os tensores dos pesos viram None, porque aqui so interessa o historico).
# Uso: python ler_historico_pt.py <pasta com os .pt> <arquivo .csv de saida>
import sys, zipfile, pickle, collections, csv, math
from pathlib import Path


class SemTensor:                              # substitui qualquer tensor/armazenamento por um objeto vazio
    def __init__(self, *a, **k): pass
    def __call__(self, *a, **k): return None
    def __setstate__(self, s): pass


class LeitorRestrito(pickle.Unpickler):      # so deixa reconstruir tipos basicos; o resto vira SemTensor
    PERMITIDOS = {("collections", "OrderedDict"): collections.OrderedDict,
                  ("builtins", "set"): set, ("builtins", "frozenset"): frozenset}
    def find_class(self, modulo, nome):
        if (modulo, nome) in self.PERMITIDOS:
            return self.PERMITIDOS[(modulo, nome)]
        if modulo.startswith("torch") or modulo.startswith("numpy"):
            return SemTensor()                # tensores, dtypes e arrays: ignorados
        raise pickle.UnpicklingError(f"tipo nao permitido: {modulo}.{nome}")
    def persistent_load(self, pid):          # dados dos tensores (pesos): nao sao lidos
        return None


def ler(arq):
    z = zipfile.ZipFile(arq)
    nome_pkl = [n for n in z.namelist() if n.endswith("data.pkl")][0]
    return LeitorRestrito(z.open(nome_pkl)).load()


pasta, saida = Path(sys.argv[1]), Path(sys.argv[2])
linhas = []
for arq in sorted(pasta.glob("lstmseq_*.pt")):
    d = ler(arq)
    for h in d["historico"]:
        linhas.append({"arquivo": arq.stem, "n_ocultos": d["n_ocultos"], "taxa_aprendizado": d["taxa_aprendizado"],
                       "semente": d["semente"], "melhor_epoca": d["melhor_epoca"], "rmse_val_melhor": d["rmse_val"],
                       "epoca": h["epoca"], "rmse_treino_pct": h["rmse_treino_pct"], "rmse_val_pct": h["rmse_val_pct"],
                       "taxa_atual": h["taxa"]})
    print(f"{arq.stem}: {len(d['historico'])} epocas, melhor {d['melhor_epoca']} (val {d['rmse_val']:.3f}%)")
with open(saida, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(linhas[0].keys())); w.writeheader(); w.writerows(linhas)
print("salvo:", saida, len(linhas), "linhas")
