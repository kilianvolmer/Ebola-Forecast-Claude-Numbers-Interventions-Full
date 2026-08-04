"""Monte-Carlo nowcast of CURRENT under-ascertainment (permanent undercount) for the
2026 Bundibugyo virus disease outbreak: DRC (active transmission) and Uganda (closed episode).

Outputs quantiles of the reporting rate p = reported/true for cases and q for deaths,
per country, from which underreporting_rate = 1-r and underreporting_factor = 1/r follow
as monotone transforms (so the quantiles are simply carried through with tails flipped).

All outbreak inputs trace to in-repo files; all external benchmarks are cited in
reasoning/2026-08-04_underreporting-full.md.
"""
import numpy as np
from scipy import optimize, stats

RNG = np.random.default_rng(20260804)
N = 600_000

# ---------------------------------------------------------------- helpers
def tnorm(mean, sd, lo, hi, n=N):
    a, b = (lo - mean) / sd, (hi - mean) / sd
    return stats.truncnorm.rvs(a, b, loc=mean, scale=sd, size=n, random_state=RNG)


def beta_from_mean_ci(mean, lo, hi, level=0.90):
    """Beta(alpha,beta) with the given mean whose central `level` interval best matches [lo,hi]."""
    ql, qh = (1 - level) / 2, 1 - (1 - level) / 2

    def loss(log_nu):
        nu = np.exp(log_nu)
        a, b = mean * nu, (1 - mean) * nu
        return (stats.beta.ppf(ql, a, b) - lo) ** 2 + (stats.beta.ppf(qh, a, b) - hi) ** 2

    r = optimize.minimize_scalar(loss, bounds=(np.log(1.5), np.log(4000)), method="bounded")
    nu = np.exp(r.x)
    return mean * nu, (1 - mean) * nu


def rbeta(mean, lo, hi, n=N):
    a, b = beta_from_mean_ci(mean, lo, hi)
    got = (stats.beta.ppf(0.05, a, b), stats.beta.ppf(0.95, a, b))
    print(f"    Beta(mean={mean:.3f}) -> a={a:.2f} b={b:.2f}; 90% fitted "
          f"[{got[0]:.3f},{got[1]:.3f}] target [{lo:.3f},{hi:.3f}]")
    return stats.beta.rvs(a, b, size=n, random_state=RNG)


def rgamma_mean_ci(mean, lo, hi, n=N):
    """Gamma with the given mean whose 90% interval best matches [lo,hi]."""
    def loss(log_k):
        k = np.exp(log_k)
        th = mean / k
        return (stats.gamma.ppf(0.05, k, scale=th) - lo) ** 2 + \
               (stats.gamma.ppf(0.95, k, scale=th) - hi) ** 2
    r = optimize.minimize_scalar(loss, bounds=(np.log(0.3), np.log(200)), method="bounded")
    k = np.exp(r.x); th = mean / k
    print(f"    Gamma(mean={mean:.3f}) -> k={k:.2f} theta={th:.3f}; 90% fitted "
          f"[{stats.gamma.ppf(0.05,k,scale=th):.3f},{stats.gamma.ppf(0.95,k,scale=th):.3f}] "
          f"target [{lo:.3f},{hi:.3f}]")
    return stats.gamma.rvs(k, scale=th, size=n, random_state=RNG)


def qs(x):
    return dict(zip(("lo90", "lo50", "median", "hi50", "hi90"),
                    np.quantile(x, [0.05, 0.25, 0.50, 0.75, 0.95])))


def show(name, x):
    d = qs(x)
    print(f"  {name:<26} median {d['median']:.4f}  50% [{d['lo50']:.4f},{d['hi50']:.4f}]"
          f"  90% [{d['lo90']:.4f},{d['hi90']:.4f}]")
    return d


# ================================================================ DRC
print("=" * 78)
print("DRC  (anchor 2026-08-02: 3 802 confirmed cases, 1 707 confirmed deaths)")
C_REP_DRC, D_REP_DRC = 3802, 1707
print("=" * 78)

# --- 3.1 delay-adjusted observed confirmed CFR (scratchpad/cfr_adj.py -> 0.4759,
#         sensitivity 0.459-0.508 over w0 in [0.45,0.75] and mean delay 4-9 d)
cfr_adj = tnorm(0.476, 0.026, 0.400, 0.580)
show("CFR_adj (observed)", cfr_adj)

# --- 3.2 expected ("true") CFR benchmark
#     Izudi & Bajunirwe 2024: pooled BDBV CFR 32.8% (95% CI 25.8-40.2)
cfr_bench = tnorm(0.328, (0.402 - 0.258) / (2 * 1.959964), 0.180, 0.500)
lam = tnorm(1.15, 0.12, 0.85, 1.60)          # severity uplift for this setting
cfr_true = np.clip(cfr_bench * lam, 0.15, 0.70)
show("CFR_true (benchmark x lam)", cfr_true)

ratio_pq = np.minimum(cfr_true / cfr_adj, 1.0)   # = p/q
show("p/q (CFR deconvolution)", ratio_pq)

# --- 3.3 death ascertainment, bottom-up
print("  death-ascertainment components:")
rho = tnorm(0.59, 0.05, 0.45, 0.75)              # non-CTE share of REPORTED confirmed deaths
a_cte = rbeta(0.97, 0.92, 0.995)                 # capture | death inside a CTE
s_com = rbeta(0.71, 0.50, 0.88)                  # capture | death outside a CTE
kappa = tnorm(0.955, 0.028, 0.860, 1.000)        # pre-detection + never-lab-confirmed residual

R = (rho * a_cte) / ((1 - rho) * s_com)          # true non-CTE : CTE death ratio
q_gap = np.clip(kappa * (a_cte + s_com * R) / (1 + R), 1e-3, 1.0)
show("q_gap (current death gap)", q_gap)

# --- 3.4 case ascertainment: two strands
p_cfr = np.clip(q_gap * ratio_pq, 1e-3, 1.0)
show("p strand1 (CFR deconv.)", p_cfr)
print("  case-funnel prior:")
p_funnel = rbeta(0.58, 0.31, 0.82)
show("p strand2 (funnel/lit.)", p_funnel)

W1 = 0.65
p_gap = np.exp(W1 * np.log(p_cfr) + (1 - W1) * np.log(p_funnel))
p_gap = np.minimum(p_gap, q_gap)
show("p_gap (current case gap)", p_gap)

# --- 3.5 backfill credit: the estimand is the PERMANENT undercount, so the share of the
#         missing stock that retrospective reconciliation will still recover is credited.
#         WHO (data as of 26 Jul 2026): 272 of 839 case additions (32.4%) and 174 of 470
#         death additions (37.0%) in that week came from retrospective reconciliation.
#         The same distribution is used for cases and deaths: the death-side figure cannot be
#         read off the 174 directly, because INSP shows part of that flow is deaths of ALREADY
#         COUNTED cases being attached retrospectively (2 Aug: "nine being earlier deaths
#         attached retrospectively"), which is outcome ascertainment, not recovered undercount.
print("  backfill-recoverable share of the missing stock:")
beta_c = rbeta(0.18, 0.05, 0.36)
beta_d = rbeta(0.18, 0.05, 0.36)

p_drc = p_gap + beta_c * (1 - p_gap)
q_drc = q_gap + beta_d * (1 - q_gap)
p_drc = np.minimum(p_drc, q_drc)                 # cases cannot be better ascertained than deaths
p_drc = np.clip(p_drc, 1e-3, 0.999)
q_drc = np.clip(q_drc, 1e-3, 0.999)

print("\n  --- DRC RESULT (permanent undercount) ---")
Pd = show("p_DRC cases", p_drc)
Qd = show("q_DRC deaths", q_drc)
print(f"  implied true cases   median {C_REP_DRC/Pd['median']:,.0f} "
      f"(90% {C_REP_DRC/Pd['hi90']:,.0f}-{C_REP_DRC/Pd['lo90']:,.0f})")
print(f"  implied true deaths  median {D_REP_DRC/Qd['median']:,.0f} "
      f"(90% {D_REP_DRC/Qd['hi90']:,.0f}-{D_REP_DRC/Qd['lo90']:,.0f})")
cfr_impl = (D_REP_DRC / q_drc) / (C_REP_DRC / p_drc)
show("implied corrected CFR", cfr_impl)
print(f"  (for context, current-gap view: cases median {np.median(p_gap):.3f} "
      f"factor {1/np.median(p_gap):.2f}; deaths median {np.median(q_gap):.3f} "
      f"factor {1/np.median(q_gap):.2f})")

# ================================================================ Uganda
print()
print("=" * 78)
print("UGANDA  (anchor 2026-08-01: 20 confirmed cases, 2 confirmed deaths; closed episode)")
C_REP_UGA, D_REP_UGA = 20, 2
print("=" * 78)
# WHO carries 1 probable case = 1 probable death in addition to the confirmed counts
# (21 cases / 3 deaths, CFR 14.3%).  w_prob = weight that this probable is a true BDBV
# case-and-death; the SAME draw enters both numerators because it is the same person.
print("  Uganda components:")
w_prob = rbeta(0.82, 0.42, 0.99)
z_c = rgamma_mean_ci(1.60, 0.15, 4.20)     # further never-ascertained (mild/imported) cases
z_d = rgamma_mean_ci(0.30, 0.02, 0.85)     # further never-ascertained deaths
z_d = np.minimum(z_d, z_c)                 # a missed death must also be a missed case

p_uga = np.clip(C_REP_UGA / (C_REP_UGA + w_prob + z_c), 1e-3, 0.999)
q_uga = np.clip(D_REP_UGA / (D_REP_UGA + w_prob + z_d), 1e-3, 0.999)

print("\n  --- UGANDA RESULT ---")
Pu = show("p_UGA cases", p_uga)
Qu = show("q_UGA deaths", q_uga)
print(f"  implied true cases   median {C_REP_UGA/Pu['median']:.1f} "
      f"(90% {C_REP_UGA/Pu['hi90']:.1f}-{C_REP_UGA/Pu['lo90']:.1f})")
print(f"  implied true deaths  median {D_REP_UGA/Qu['median']:.1f} "
      f"(90% {D_REP_UGA/Qu['hi90']:.1f}-{D_REP_UGA/Qu['lo90']:.1f})")

np.save("/tmp/claude-0/-home-user-Ebola-Forecast-Claude-Numbers-Interventions-Full/"
        "420c9e0f-865f-59c0-bbce-86cc0493acf2/scratchpad/draws.npy",
        np.vstack([p_drc, q_drc, p_uga, q_uga]))
print("\ndraws saved.")
