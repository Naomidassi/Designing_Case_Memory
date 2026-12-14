# Figures du papier KBS — version française de travail (LANG = "fr") ; passer LANG = "en" pour la version anglaise.
import sys, os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.dirname(ICI)
exec(open(os.path.join(RACINE, "scripts", "statistiques.py")).read())

LANG = sys.argv[1] if len(sys.argv) > 1 else "en"
R = os.path.join(RACINE, "results", "real"); OUT = os.path.join(ICI, LANG); os.makedirs(OUT, exist_ok=True)
T = lambda fr, en: fr if LANG == "fr" else en
dec = (lambda x, n=2: f"{x:.{n}f}".replace(".", ",")) if LANG == "fr" else (lambda x, n=2: f"{x:.{n}f}")

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8,
                     "axes.edgecolor": "#666666", "axes.linewidth": 0.6, "xtick.color": "#444444", "ytick.color": "#444444",
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.5, "legend.frameon": False,
                     "pdf.fonttype": 42, "savefig.dpi": 300})
INK, MUTED = "#222222", "#666666"
# Couleur = famille d'organisation (même couleur dans toutes les figures) ; ordre fixe de la palette validée
COL = {"kd": "#2a78d6", "boule": "#eb6834", "clusters": "#1baf7a", "crn": "#eda100", "va": "#e87ba4",
       "inverse": "#008300", "gen": "#6250d6", "plate": "#555555"}
MRK = {"kd": "o", "boule": "s", "clusters": "^", "crn": "D", "va": "v", "inverse": "P", "gen": "X", "plate": "*"}
NOM = {"kd": T("Arbre k-d", "k-d tree"), "boule": "Ball-tree", "clusters": "Clusters", "crn": "CRN", "va": "VA-file",
       "inverse": T("Fichier inversé", "Inverted file"), "gen": T("Cas généralisés", "Generalized cases"),
       "plate": T("Mémoire plate", "Flat memory")}
JEU = {"wisconsin": "Wisconsin", "gisette": "GISETTE", "lfw": "LFW", "20news": "20 Newsgroups"}
MJEU = {"wisconsin": "o", "gisette": "s", "lfw": "^", "20news": "D"}
def famille(org): return org.split("_")[0].replace("inverse", "inverse")
def ecarter(ys, gap):
    o = np.argsort(ys); y = np.array(ys, float)[o]
    for _ in range(200):
        moved = False
        for i in range(1, len(y)):
            if y[i] - y[i - 1] < gap:
                m = (y[i] + y[i - 1]) / 2; y[i - 1] = m - gap / 2; y[i] = m + gap / 2; moved = True
        if not moved: break
    r = np.empty_like(y); r[o] = y; return r
def sauver(fig, nom):
    ex = list(fig.axes) + list(fig.legends) + [a for ax in fig.axes for a in list(ax.artists) + list(ax.texts)] + [l for ax in fig.axes for l in ([ax.get_legend()] if ax.get_legend() else [])]
    fig.savefig(f"{OUT}/{nom}.pdf", bbox_inches="tight", bbox_extra_artists=ex); fig.savefig(f"{OUT}/{nom}.png", bbox_inches="tight", bbox_extra_artists=ex, dpi=200); plt.close(fig)

# ---------------------------------------------------------------- données
stat = pd.read_csv(f"{R}/statique.csv"); v2 = pd.read_csv(f"{R}/statique_arbres_v2.csv")
stat = pd.concat([stat[~stat.org.isin(["kd", "boule"])], v2[v2.org.isin(["kd", "boule"])]])
s20 = pd.read_csv(f"{R}/statique_20news.csv"); dim = pd.read_csv(f"{R}/dimension_intrinseque.csv")
MLE = dict(zip(dim.jeu, dim.dim_mle)); MLE["20news"] = float(pd.read_csv(f"{R}/dimension_20news.csv").dim_mle[0])
pred = pd.read_csv(f"{R}/test_prediction_rho.csv"); a20 = pd.read_csv(f"{R}/analyse_20news.csv")

# ---------------------------------------------------------------- Figure 2 : φ selon la dimension intrinsèque
fig, ax = plt.subplots(figsize=(3.54, 2.9))
orgs2 = [("kd", "kd"), ("boule", "boule"), ("va", "va"), ("crn", "crn"), ("clusters", "clusters")]
dx = {"kd": 0.90, "boule": 0.95, "va": 1.0, "crn": 1.05, "clusters": 1.10, "inverse": 1.0}
for jeu in ["wisconsin", "lfw", "gisette"]:
    s = stat[stat.jeu == jeu].set_index("org")
    for org, f in orgs2:
        ax.scatter(MLE[jeu] * dx[f], s.loc[org, "phi"], marker=MRK[f], s=26, color=COL[f], edgecolor="white", linewidth=0.6, zorder=3)
s = s20.set_index("org")
ax.scatter(MLE["20news"] * dx["inverse"], s.loc["inverse_exact", "phi"], marker=MRK["inverse"], s=34, color=COL["inverse"], edgecolor="white", linewidth=0.6, zorder=3)
ax.scatter(MLE["20news"] * dx["clusters"], s.loc["clusters", "phi"], marker=MRK["clusters"], s=26, color=COL["clusters"], edgecolor="white", linewidth=0.6, zorder=3)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(4.5, 95); ax.set_ylim(0.009, 3)
ax.axhline(1, color=MUTED, lw=0.8, ls="--", zorder=1)
ax.text(4.7, 1.08, T("parcours complet (φ = 1)", "full scan (φ = 1)"), color=MUTED, fontsize=7, va="bottom")
for jeu in ["wisconsin", "lfw", "20news", "gisette"]:
    ax.axvline(MLE[jeu], color="#d0d0d0", lw=0.6, zorder=0)
    yl = {"wisconsin": 2.75, "lfw": 2.75, "20news": 0.012, "gisette": 2.75}[jeu]; va = "bottom" if jeu == "20news" else "top"
    ax.text(MLE[jeu], yl, f"{JEU[jeu]}\nMLE = {dec(MLE[jeu], 1)}", ha="center", va=va, fontsize=6.3, color=INK)
ax.annotate(T("données creuses", "sparse data"), xy=(MLE["20news"], 0.025), xytext=(MLE["20news"] * 0.42, 0.05), fontsize=6.5, color=MUTED,
            arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
ax.set_xlabel(T("Dimension intrinsèque (MLE de Levina–Bickel, échelle log)", "Intrinsic dimension (Levina–Bickel MLE, log scale)"))
ax.set_ylabel(T("φ : part de la base comparée (log)", "φ: fraction of the base compared (log)"))
ax.set_xticks([6, 10, 20, 40, 60]); ax.set_xticklabels(["6", "10", "20", "40", "60"])
ax.set_yticks([0.02, 0.05, 0.1, 0.2, 0.5, 1, 2]); ax.set_yticklabels([dec(v, 2) if v < 0.1 else (dec(v, 1) if v < 1 else str(int(v))) for v in [0.02, 0.05, 0.1, 0.2, 0.5, 1, 2]])
ax.minorticks_off()
h = [Line2D([], [], marker=MRK[f], color=COL[f], ls="", ms=5, label=NOM[f]) for f in ["kd", "boule", "va", "crn", "clusters", "inverse"]]
ax.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, fontsize=6.8, handletextpad=0.3, columnspacing=0.9)
sauver(fig, "Figure_2")

# ---------------------------------------------------------------- Figure 3 : C(ρ)/C_plate selon ρ
rho = np.logspace(-3, 3, 200)
def courbe(row):
    A = row.phi_cycle * row.A_plate; M = row.entretien
    return (M + rho * A) / (row.M_plate + rho * row.A_plate)
panneaux = [("wisconsin", T("(a) Wisconsin — D = 9", "(a) Wisconsin — D = 9"), pred[(pred.jeu == "wisconsin") & (pred.scenario == "aleatoire")]),
            ("gisette", T("(b) GISETTE — D = 5 000", "(b) GISETTE — D = 5,000"), pred[(pred.jeu == "gisette") & (pred.scenario == "aleatoire")]),
            ("20news", T("(c) 20 Newsgroups — texte creux", "(c) 20 Newsgroups — sparse text"), a20)]
orgs3 = ["kd_fixe", "boule_fixe", "va_fixe", "crn", "clusters_fixe", "clusters_reconstruit", "inverse_exact", "inverse_80"]
fig, axs = plt.subplots(1, 3, figsize=(7.48, 2.6), sharey=True)
for ax, (jeu, titre, d) in zip(axs, panneaux):
    for org in orgs3:
        r = d[d.org == org]
        if r.empty: continue
        f = famille(org); ls = "--" if ("reconstruit" in org or org == "inverse_80") else "-"
        ax.plot(rho, courbe(r.iloc[0]), color=COL[f], ls=ls, lw=1.6)
    ax.axhline(1, color=COL["plate"], lw=0.9, ls=":")
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_title(titre, loc="left", fontsize=8.5)
    ax.set_xlabel(T("ρ : requêtes par cas mémorisé (log)", "ρ: queries per retained case (log)"))
    ax.set_ylim(0.004, 120); ax.set_xticks([1e-3, 1e-2, 1e-1, 1, 10, 100, 1000])
    ax.set_xticklabels(["0,001" if LANG == "fr" else "0.001", "0,01" if LANG == "fr" else "0.01", "0,1" if LANG == "fr" else "0.1", "1", "10", "100", "1000"], fontsize=6.5)
    ax.minorticks_off()
axs[0].set_ylabel(T("Coût total / mémoire plate (log)", "Total cost / flat memory (log)"))
axs[0].set_yticks([0.01, 0.1, 1, 10, 100]); axs[0].set_yticklabels([dec(0.01), dec(0.1, 1), "1", "10", "100"])
h = [Line2D([], [], color=COL[f], lw=1.6, label=NOM[f]) for f in ["kd", "boule", "va", "crn", "clusters", "inverse"]]
h += [Line2D([], [], color=MUTED, lw=1.6, ls="--", label=T("reconstruit / approché (80 %)", "rebuilt / approximate (80%)")),
      Line2D([], [], color=COL["plate"], lw=0.9, ls=":", label=NOM["plate"])]
fig.legend(handles=h, loc="lower center", bbox_to_anchor=(0.5, -0.12), ncol=8, fontsize=6.6, handlelength=1.8, columnspacing=1.0)
sauver(fig, "Figure_3")

# ---------------------------------------------------------------- Figure 4 : rangs moyens selon ρ (Friedman / Nemenyi)
cols = ["C(rho=0.01)/C_plate", "C(rho=1)/C_plate", "C(rho=1000)/C_plate"]
SYNTH = os.path.join(RACINE, "results", "synthetic", "ana_synth.csv")
ana_s = pd.read_csv(SYNTH) if os.path.exists(SYNTH) else None
moy_s = None if ana_s is None else ana_s.groupby(["jeu", "scenario", "politique", "org"], as_index=False)[cols].mean()
# Panneau (a) : si le fichier des résultats synthétiques manque, rangs moyens publiés (12 blocs, 5 graines ; CD = 3,91),
# relevés dans le PDF vectoriel de la Figure 4 du 13 nov. 2026 et arrondis au 1/12 (journal : R60).
R12 = lambda v: round(v * 12) / 12
RANGS_SYNTH = {"crn": [1.0, 2.333, 3.0], "kd_fixe": [2.667, 6.083, 6.5], "plate": [3.333, 7.0, 7.0], "kd_reconstruit": [3.583, 6.083, 6.5],
               "va_fixe": [5.583, 9.167, 9.667], "boule_fixe": [5.667, 5.0, 5.5], "va_reconstruit": [6.75, 9.833, 9.333],
               "boule_reconstruit": [7.417, 4.833, 4.5], "clusters_fixe": [9.167, 1.167, 1.333], "clusters_reconstruit": [9.833, 3.5, 1.667]}
RES_SYNTH = [{"rangs": pd.Series({o: R12(v[i]) for o, v in RANGS_SYNTH.items()}), "k": 10, "CD": 3.91} for i in range(3)]
Ts = RES_SYNTH if moy_s is None else tables_cycle(moy_s, cols, sorted(moy_s.org.unique())); Tr = tables_cycle(pred, cols, sorted(pred.org.unique()))
def nomlong(org):
    f = famille(org); n = NOM[f]
    if org.startswith("gen_"): n += {"gen_seuil": T(" (seuil 1)", " (threshold 1)"), "gen_reconstruit": T(" (reconstr.)", " (rebuilt)"), "gen_sans": T(" (sans chev.)", " (no overlap)")}["_".join(org.split("_")[:2])]
    elif "reconstruit" in org: n += T(" (reconstr.)", " (rebuilt)")
    return n
PAN = [(T("(a) Synthétiques : 12 configurations, 5 graines", "(a) Synthetic: 12 configurations, 5 seeds"), Ts),
                                  (T("(b) Jeux réels : 9 configurations", "(b) Real datasets: 9 configurations"), Tr)]
PAN = [p for p in PAN if p[1] is not None]
fig, axs = plt.subplots(1, len(PAN), figsize=(3.74 * len(PAN), 3.3), squeeze=False); axs = axs[0]
for ax, (titre, Tab) in zip(axs, PAN):
    res = Tab if isinstance(Tab, list) else [friedman_nemenyi(Tab[c], True) for c in cols]; k = res[0]["k"]
    for org in res[0]["rangs"].index:
        y = [r["rangs"][org] for r in res]; f = famille(org); ls = "--" if ("reconstruit" in org) else "-"
        ax.plot([0, 1, 2], y, color=COL[f], ls=ls, lw=1.4, marker=MRK[f], ms=4.5, mec="white", mew=0.5)
    orgs = list(res[0]["rangs"].index); yf = [res[2]["rangs"][o] for o in orgs]; ye = ecarter(yf, 0.42)
    for o, a, b in zip(orgs, yf, ye):
        ax.plot([2.03, 2.1], [a, b], color="#bbbbbb", lw=0.5); ax.text(2.12, b, nomlong(o), va="center", fontsize=6.3, color=INK)
    ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["ρ = 0,01" if LANG == "fr" else "ρ = 0.01", "ρ = 1", "ρ = 1000"])
    ax.set_xlim(-0.42, 3.05); ax.set_ylim(k + 0.6, 0.4); ax.set_yticks(range(1, k + 1)); ax.grid(axis="x", visible=False)
    ax.set_title(titre, loc="left", fontsize=8.5)
    CD = res[0]["CD"]; ax.plot([-0.3, -0.3], [k + 0.3 - CD, k + 0.3], color=INK, lw=1.2, clip_on=False)
    for yy in (k + 0.3 - CD, k + 0.3): ax.plot([-0.33, -0.27], [yy, yy], color=INK, lw=1.2, clip_on=False)
    ax.text(-0.24, k + 0.3 - CD / 2, f"CD = {dec(CD)}", rotation=90, va="center", ha="left", fontsize=6.3)
axs[0].set_ylabel(T("Rang moyen du coût total (1 = le moins coûteux)", "Mean rank of total cost (1 = cheapest)"))
fig.tight_layout(w_pad=3)
sauver(fig, "Figure_4")

# ---------------------------------------------------------------- Figure 5 : ρ* prédit contre ρ* mesuré
d5 = pd.concat([pred[["jeu", "org", "rho_etoile", "rho_predit"]], a20[["jeu", "org", "rho_etoile", "rho_predit"]]])
d5 = d5[(d5.org != "plate") & d5.rho_predit.notna()]
fin = d5[np.isfinite(d5.rho_etoile) & np.isfinite(d5.rho_predit) & (d5.rho_etoile > 0) & (d5.rho_predit > 0)]
ok = (np.isfinite(d5.rho_etoile) == np.isfinite(d5.rho_predit)).sum()
print(f"Figure 5 : verdict « rentable / jamais » correct dans {ok} cas sur {len(d5)} ; {len(fin)} paires finies ; "
      f"rapport médian {np.median(fin.rho_predit / fin.rho_etoile):.2f} ; dans ±20 % : {(np.abs(fin.rho_predit / fin.rho_etoile - 1) <= 0.2).sum()}")
fig, ax = plt.subplots(figsize=(3.54, 3.2))
lim = (1e-4, 3)
x = np.logspace(-4.5, 1, 10)
ax.fill_between(x, x * 0.8, x * 1.2, color="#ececec", lw=0, zorder=0)
ax.plot(x, x, color=MUTED, lw=0.8, zorder=1)
for jeu in ["wisconsin", "gisette", "lfw", "20news"]:
    for _, r in fin[fin.jeu == jeu].iterrows():
        f = famille(r.org)
        ax.scatter(r.rho_etoile, r.rho_predit, marker=MJEU[jeu], s=24, color=COL[f], edgecolor="white", linewidth=0.5, zorder=3)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(*lim); ax.set_ylim(*lim); ax.minorticks_off()
ax.set_xlabel(T("ρ∗ mesuré sur le cycle de vie (log)", "ρ∗ measured over the lifecycle (log)"))
ax.set_ylabel(T("ρ∗ prédit par l'étude statique (log)", "ρ∗ predicted from the static study (log)"))
ax.text(1.5e-4, 1.2, T(f"Verdict « rentable / jamais rentable »\ncorrect dans {ok} cas sur {len(d5)}", f"“Profitable / never profitable” verdict\ncorrect in {ok} of {len(d5)} cases"), fontsize=6.5, va="top", color=INK)
ax.text(2e-4, 3.2e-4, T("bande ±20 %", "±20% band"), fontsize=6.3, color=MUTED, rotation=45)
pres = set(famille(o) for o in fin.org)
hf = [Line2D([], [], marker="o", color=COL[f], ls="", ms=5, label=NOM[f]) for f in ["kd", "boule", "va", "crn", "clusters", "gen", "inverse"] if f in pres]
hj = [Line2D([], [], marker=MJEU[j], color=MUTED, ls="", ms=5, label=JEU[j]) for j in ["wisconsin", "gisette", "lfw", "20news"]]
l1 = ax.legend(handles=hf, loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=6.5, title=T("Organisation", "Organization"), title_fontsize=6.8, alignment="left")
ax.add_artist(l1); ax.legend(handles=hj, loc="upper left", bbox_to_anchor=(1.01, 0.38), fontsize=6.5, title=T("Jeu", "Dataset"), title_fontsize=6.8, alignment="left")
sauver(fig, "Figure_5")

# ---------------------------------------------------------------- Figure 6 : rappel contre écart d'exactitude
fq = pd.read_csv(f"{R}/formalismes_qualite.csv"); hq = pd.read_csv(f"{R}/hierarchique_reel.csv")
ref = stat[stat.org == "plate"].set_index("jeu").exactitude.to_dict(); ref["20news"] = 0.695
pts = []  # (catégorie, jeu, rappel, delta)
for _, r in stat[stat.org.isin(["clusters", "crn", "crn_seul"])].iterrows():
    pts.append(({"clusters": "clusters", "crn": "crn", "crn_seul": "crn"}[r.org], r.jeu, r.rappel, r.exactitude - ref[r.jeu]))
for _, r in s20[s20.org.isin(["inverse_80", "clusters"])].iterrows():
    pts.append(("inverse" if r.org == "inverse_80" else "clusters", "20news", r.rappel, r.exactitude - ref["20news"]))
for _, r in fq[fq.formalisme == "Predicate"].iterrows(): pts.append(("predicat", r.jeu, r["rappel@10"], r["exactitude@10"] - ref[r.jeu]))
for _, r in fq[(fq.formalisme == "Objet") & (fq.groupes == "domaine")].iterrows(): pts.append(("objet", r.jeu, r["rappel@10"], r["exactitude@10"] - ref[r.jeu]))
al = fq[(fq.formalisme == "Objet") & (fq.groupes.str.startswith("aleatoire"))].groupby("jeu")[["rappel@10", "exactitude@10"]].mean()
for jeu, r in al.iterrows(): pts.append(("objet_al", jeu, r["rappel@10"], r["exactitude@10"] - ref[jeu]))
hd = hq[(hq.groupes == "domaine") | (hq.jeu == "gisette")]
for _, r in hd.iterrows(): pts.append(("hier", r.jeu, r.rappel, r.exactitude - ref[r.jeu]))
P = pd.DataFrame(pts, columns=["cat", "jeu", "rappel", "delta"]); P["delta"] *= 100
CAT = {"clusters": (COL["clusters"], NOM["clusters"], True), "crn": (COL["crn"], T("CRN (filtre ou seul)", "CRN (filter or alone)"), True),
       "inverse": (COL["inverse"], T("Fichier inversé approché", "Approximate inverted file"), True),
       "predicat": ("#6250d6", "Predicate", True), "objet": ("#e34948", T("Objet, groupes du domaine", "Object, domain groups"), True),
       "objet_al": ("#e34948", T("Objet, groupes aléatoires (moyenne)", "Object, random groups (mean)"), False),
       "hier": ("#555555", T("Hiérarchique (m = 20 à 500)", "Hierarchical (m = 20 to 500)"), True)}
fig, ax = plt.subplots(figsize=(3.54, 3.0))
ax.axhline(0, color=MUTED, lw=0.8); ax.axhspan(-3, 3, color="#f1f1f1", lw=0, zorder=0)
for cat, (c, lab, plein) in CAT.items():
    for _, r in P[P.cat == cat].iterrows():
        ax.scatter(r.rappel, r.delta, marker=MJEU[r.jeu], s=24, color=c if plein else "white", edgecolor=c if not plein else "white", linewidth=0.8 if not plein else 0.5, zorder=3)
ax.set_xlim(0.08, 1.03); ax.set_ylim(-10.5, 6.5)
ax.set_xticks([0.2, 0.4, 0.6, 0.8, 1.0]); ax.set_xticklabels([dec(v, 1) for v in [0.2, 0.4, 0.6, 0.8, 1.0]])
ax.set_xlabel(T("Rappel@10 (qualité de la recherche)", "Recall@10 (retrieval quality)"))
ax.set_ylabel(T("Écart d'exactitude avec la mémoire plate (points)", "Accuracy gap vs flat memory (points)"))
ax.text(0.1, 3.3, T("bande ±3 points", "±3-point band"), fontsize=6.3, color=MUTED)
hc = [Line2D([], [], marker="o", color=c if p else "white", mec=c, ls="", ms=5, label=l) for c, l, p in CAT.values()]
hj = [Line2D([], [], marker=MJEU[j], color=MUTED, ls="", ms=5, label=JEU[j]) for j in ["wisconsin", "gisette", "lfw", "20news"]]
l1 = ax.legend(handles=hc, loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=6.3, title=T("Méthode", "Method"), title_fontsize=6.8, alignment="left")
ax.add_artist(l1); ax.legend(handles=hj, loc="upper left", bbox_to_anchor=(1.01, 0.38), fontsize=6.3, title=T("Jeu", "Dataset"), title_fontsize=6.8, alignment="left")
print("Figure 6 :", len(P), "points ; écarts en points : min", round(P.delta.min(), 1), "max", round(P.delta.max(), 1),
      "; part dans ±3 points :", round((P.delta.abs() <= 3).mean(), 2), "; rappel min", round(P.rappel.min(), 2))
sauver(fig, "Figure_6")

# ---------------------------------------------------------------- Figure 1 : schéma du cycle et du modèle de coût
fig, ax = plt.subplots(figsize=(7.48, 3.0)); ax.set_xlim(0, 100); ax.set_ylim(0, 40); ax.axis("off")
def boite(x, y, w, h, titre, sous, fc="#ffffff", ec="#555555", lw=0.9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=fc, ec=ec, lw=lw))
    ax.text(x + w / 2, y + h - 2.2, titre, ha="center", va="top", fontsize=8, weight="bold", color=INK)
    ax.text(x + w / 2, y + h - 6.2, sous, ha="center", va="top", fontsize=6.6, color=INK, linespacing=1.35)
def fleche(a, b, txt=None, dy=1.2, c="#555555"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=9, color=c, lw=0.9))
    if txt: ax.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + dy, txt, ha="center", fontsize=6.4, color=MUTED)
boite(2, 22, 16, 13, T("Requête", "Query"), T("ρ requêtes\npar cas mémorisé", "ρ queries\nper retained case"))
boite(24, 22, 18, 13, T("1. Recherche", "1. Retrieve"), T("coût a(n) par requête\n→ A = Σ a(nₜ)", "cost a(n) per query\n→ A = Σ a(nₜ)"), fc="#eaf2fc", ec=COL["kd"])
boite(48, 22, 18, 13, T("2. Réutilisation", "2. Reuse"), T("accès aux attributs\ndes k voisins", "access to the attributes\nof the k neighbours"))
boite(72, 22, 18, 13, T("3. Révision", "3. Revise"), T("décision\n(exactitude)", "decision\n(accuracy)"))
boite(40, 2, 27, 13, T("4. Mémorisation", "4. Retain"), T("insertion + reconstruction\n(au doublement de la base) → M", "insertion + rebuild\n(when the base doubles) → M"), fc="#fdeee7", ec=COL["boule"])
ax.add_patch(FancyBboxPatch((4, 2.6), 32, 12, boxstyle="round,pad=0.4,rounding_size=1.2", fc="#f4f4f4", ec="#999999", lw=0.8, ls="--"))
ax.text(20, 12.6, T("Mémoire de cas", "Case memory"), ha="center", va="top", fontsize=8, weight="bold", color=INK)
ax.text(20, 8.6, T("formalisme (écriture des cas)\n+ organisation (rangement)", "formalism (how cases are written)\n+ organization (how they are stored)"), ha="center", va="top", fontsize=6.6, color=INK, linespacing=1.35)
fleche((18.8, 28.5), (23.2, 28.5)); fleche((42.8, 28.5), (47.2, 28.5)); fleche((66.8, 28.5), (71.2, 28.5))
fleche((78, 21.2), (62, 15.8), T("nouveau cas", "new case"), dy=1.4)
fleche((39.2, 8.5), (36.6, 8.5)); fleche((26, 15.2), (31, 21.2), T("lecture", "read"), dy=0.4)
ax.text(98, 8.5, T("C(ρ) = M + ρ·A\n\nρ∗ : seuil au-delà duquel\nl'organisation coûte moins\nque la mémoire plate",
                   "C(ρ) = M + ρ·A\n\nρ∗: threshold beyond which\nthe organization costs less\nthan the flat memory"),
        ha="right", va="center", fontsize=7, color=INK, linespacing=1.3,
        bbox=dict(boxstyle="round,pad=0.5", fc="#ffffff", ec="#999999", lw=0.7))
sauver(fig, "Figure_1")
print("figures écrites dans", OUT)
