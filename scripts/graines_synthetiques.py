"""Seeds 1-4 of the synthetic lifecycle study (notebook 03), run outside Colab.

Usage: python scripts/graines_synthetiques.py 1,2,3,4
The simulation code is read directly from notebooks/03_lifecycle_synthetic.ipynb, so the
results are produced by exactly the code of the notebook. Output:
results/synthetic/resultats_rq3_graines_1_4.csv (organizations only; generalized
cases are studied separately in notebook 03, study 2)."""
import json, os, sys
import numpy as np, pandas as pd
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
nb = json.load(open(os.path.join(RACINE, "notebooks", "03_lifecycle_synthetic.ipynb")))
code = "\n\n".join("".join(nb["cells"][i]["source"]) for i in (3, 5, 7, 9, 11))   # data, organizations, simulation
exec(code)
graines = [int(x) for x in (sys.argv[1] if len(sys.argv) > 1 else "1,2,3,4").split(",")]
sortie = os.path.join(RACINE, "results", "synthetic", "resultats_rq3_graines_1_4.csv")
lignes = []
for g in graines:
    for D in (10, 100):
        for sc in ("stationnaire", "derive", "chevauchement"):
            for po in ("tout", "erreurs"):
                for l in simuler(D, sc, po, n_arrivees=8000, graine=g, verbeux=False):
                    l["graine"] = g; lignes.append(l)
                print("seed", g, "D", D, sc, po, flush=True)
d = pd.DataFrame(lignes)
d[~d.org.str.startswith("generalises")].to_csv(sortie, index=False)
print("written:", sortie)
