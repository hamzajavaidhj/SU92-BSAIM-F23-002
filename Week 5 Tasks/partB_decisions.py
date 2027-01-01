"""Part B: the five decisions, computed."""
from scipy.stats import gaussian_kde, poisson
from sklearn.decomposition import PCA
from common import *
h = read("health_indicators"); p = h.pop_m
hi = 2356.0; lo = hi*p.min()/p.max()
print(f"B1 sizes=({lo:.1f}, {hi:.0f}) pt^2, area = {hi:.0f}*pop/max(pop). Diameter ratio {np.sqrt(hi/lo):.1f}; area ratio {hi/lo:.0f} = population ratio {p.max()/p.min():.0f}")

s = read("scatter_dense"); x, y = s.x.to_numpy(), s.y.to_numpy()
fig, axs = plt.subplots(2, 2, figsize=(10, 9))
axs[0, 0].scatter(x, y, s=12, color=BLUE); axs[0, 0].set_title("Opaque")
axs[0, 1].scatter(x, y, s=12, color=BLUE, alpha=.08, lw=0); axs[0, 1].set_title("alpha = 0.08")
hb = axs[1, 0].hexbin(x, y, gridsize=45, cmap="Blues", mincnt=1); axs[1, 0].set_title("Hexbin, gridsize = 45"); fig.colorbar(hb, ax=axs[1, 0], label="points per cell")
xx, yy = np.meshgrid(np.linspace(x.min(), x.max(), 150), np.linspace(y.min(), y.max(), 150))
z = gaussian_kde([x, y])([xx.ravel(), yy.ravel()]).reshape(xx.shape)
cf = axs[1, 1].contourf(xx, yy, z, levels=12, cmap="Blues"); axs[1, 1].set_title("2-D KDE (Scott bandwidth)"); fig.colorbar(cf, ax=axs[1, 1], label="density")
for ax in axs.flat: ax.plot(3.1, 3.0, "+", color=ORANGE, ms=14, mew=2); ax.set_xlabel("x"); ax.set_ylabel("y")
fig.tight_layout(); save(fig, "partB_overplot.png", SRC + " Orange cross marks (3.1, 3.0).")
for r in (.3, .6):
    print(f"B2 points within {r} of (3.1, 3.0): {int((np.hypot(x-3.1, y-3.0) < r).sum())}")

for how in ("minmax", "zscore", "rank"):
    v = g.scale_frame(h, COLS, how).gdp_pc
    print(f"B3 {how:7s} min {v.min():.3f} median {v.median():.3f} 95th {v.quantile(.95):.3f} max {v.max():.3f} second {v.nlargest(2).iloc[1]:.3f}")
ev = PCA().fit(g.scale_frame(h, COLS, "zscore")).explained_variance_ratio_
print(f"B3 PCA PC1 {ev[0]:.1%} PC2 {ev[1]:.1%} together {ev[:2].sum():.1%} missing {1-ev[:2].sum():.1%}")

F = shapes(); codes = [f["code"] for f in F]
def shoe(R):
    a, b = np.array(R).T; return .5*abs(a @ np.roll(b, -1) - b @ np.roll(a, -1))
sph = np.array([g.polygon_area_km2(f["ring"]) for f in F]); deg = np.array([shoe(f["ring"]) for f in F])
mer = np.array([shoe(np.column_stack(g.mercator_xy(*np.array(f["ring"]).T))) for f in F])
north = np.argsort([g.representative_point(f["ring"])[1] for f in F])[-4:]
a, b = sph/sph.sum(), deg/deg.sum(); j = int(np.argmax(abs(b/a-1)))
print(f"B4 northern four {sorted(codes[i] for i in north)}: spherical {a[north].sum():.2%}, degrees {b[north].sum():.2%}")
print(f"B4 most distorted {codes[j]}: {a[j]:.3%} -> {b[j]:.3%} ({b[j]/a[j]-1:+.1%})")
m = mer/sph
print(f"B4 Mercator area inflation {m.min():.2f}x to {m.max():.2f}x, overall {mer.sum()/sph.sum():.2f}x, north/south {m.max()/m.min():.2f}")

d = read("smallarea_cases"); P = d.cases.sum()/d.population.sum()*1e5; lam = P*d.population/1e5
rate = d.cases/d.population*1e5; half = 1.96*np.sqrt(lam)/d.population*1e5
out = (rate > P+half) | (rate < np.maximum(P-half, 0))
print(f"B5 outside 95% limits: {int(out.sum())} of {len(d)} {d.unit[out].tolist()}")
n50 = 1.96**2/9e-5; n80 = ((1.96*np.sqrt(9e-5)+.8416*np.sqrt(18e-5))/9e-5)**2
print(f"B5 9 vs 18 per 100k: 18 reaches the upper 95% limit at population {n50:,.0f} (about 50% power); 80% power needs {n80:,.0f}")
