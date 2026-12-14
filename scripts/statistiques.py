# ============================================================
# CELLULE S1 — Statistiques d'ensemble : Friedman (correction d'Iman-Davenport) + Nemenyi (Demšar 2006)
# ============================================================
import numpy as np, pandas as pd
from scipy.stats import rankdata, f as loi_f, chi2, studentized_range

def friedman_nemenyi(table, plus_petit_meilleur=True, alpha=0.05):
    """table : lignes = blocs (configurations), colonnes = organisations.
    Renvoie rangs moyens, statistiques de Friedman, différence critique de Nemenyi et paires distinctes."""
    T = table.dropna(axis=0)
    N, k = T.shape
    R = np.vstack([rankdata(r if plus_petit_meilleur else -r) for r in T.values])   # rang 1 = meilleur ; égalités : rang moyen
    Rm = R.mean(axis=0)
    chi = 12 * N / (k * (k + 1)) * (np.sum(Rm ** 2) - k * (k + 1) ** 2 / 4)
    FF = (N - 1) * chi / (N * (k - 1) - chi) if N * (k - 1) - chi > 0 else np.inf
    p_F = loi_f.sf(FF, k - 1, (k - 1) * (N - 1)) if np.isfinite(FF) else 0.0
    q = studentized_range.ppf(1 - alpha, k, np.inf) / np.sqrt(2)      # valeur critique de Nemenyi
    CD = q * np.sqrt(k * (k + 1) / (6 * N))
    rangs = pd.Series(Rm, index=T.columns).sort_values()
    paires = [(a, b) for i, a in enumerate(rangs.index) for b in rangs.index[i + 1:] if rangs[b] - rangs[a] > CD]
    return dict(N=N, k=k, rangs=rangs, chi2=chi, p_chi2=chi2.sf(chi, k - 1), FF=FF, p_FF=p_F, q_alpha=q, CD=CD, paires=paires)

def afficher_fn(titre, res, montrer_paires=12):
    print(f"--- {titre} : N = {res['N']} configurations, k = {res['k']} organisations")
    print(f"    Friedman χ² = {res['chi2']:.1f} (p = {res['p_chi2']:.2g}) ; Iman-Davenport F = {res['FF']:.2f} (p = {res['p_FF']:.2g}) ; "
          f"Nemenyi : q = {res['q_alpha']:.3f}, différence critique CD = {res['CD']:.2f}")
    print("    rangs moyens (1 = meilleur) : " + " ; ".join(f"{o} {r:.2f}" for o, r in res["rangs"].items()))
    print(f"    {len(res['paires'])} paires significativement différentes" + (" (extrait) : " if len(res['paires']) > montrer_paires else " : ")
          + " ; ".join(f"{a} < {b}" for a, b in res["paires"][:montrer_paires]))

def tables_cycle(ana, colonnes, orgs):
    """ana : sortie d'analyser_reel (une ligne par bloc × organisation). Renvoie {mesure : table blocs × orgs}."""
    ana = ana[ana.org.isin(orgs)].copy(); ana["bloc"] = ana.jeu + "|" + ana.scenario + "|" + ana.politique
    return {c: ana.pivot_table(index="bloc", columns="org", values=c) for c in colonnes}

# ============================================================
# CELLULE S2 — Exposant de croissance du coût de requête : pente de log(coût) en fonction de log(n)
# ============================================================
def pentes_loglog(df, n_min=None):
    """df : lignes brutes du cycle de vie (points de contrôle). Une pente par (bloc, organisation, graine)."""
    out = []
    cles = [c for c in ["jeu", "D", "scenario", "politique", "graine", "org"] if c in df.columns]
    for cle, g in df.groupby(cles):
        g = g[g.n >= (n_min or 0)].sort_values("n"); g = g[g.requete_ops > 0]
        if g.n.nunique() < 3: continue
        a, b = np.polyfit(np.log(g.n.values), np.log(g.requete_ops.values), 1)
        out.append(dict(zip(cles, cle), pente=a, n_min=int(g.n.min()), n_max=int(g.n.max())))
    return pd.DataFrame(out)
