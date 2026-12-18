"""Toy ISP economics model: a system of ODEs, time in months, money in dollars."""
import sys

BASE = dict(
    M=20_000,      # homes in the market
    b_max=400,     # passings the construction crews can build per month
    c_p=1_000,     # capex per home passed
    c_i=700,       # install/drop cost per new subscriber
    c_e=300,       # customer electronics refreshed every 84 months
    A=70,          # ARPU, $/sub/month
    o_s=20,        # opex per subscriber (support, billing, CPE, etc.)
    o_p=2,         # opex per passing (pole rent, maintenance, locates)
    tau=0.45,      # max achievable take rate against competitors
    p=0.03,        # adoption from marketing (door-to-door, launch promos), per month
    q=0.08,        # adoption from word of mouth, per month
    chi=0.01,      # churn per month
    phi=0.7,       # share of build capex funded by debt
    r=0.08 / 12,   # interest rate per month
    T=180,         # debt amortization period, months
    u0=3.0,        # busy-hour Mbps per subscriber
    g_u=0.25 / 12, # traffic growth per month
    pi0=0.30,      # transit $ per Mbps per month
    d_pi=0.20 / 12,  # transit price decline per month
)


def run(months=240, dt=0.05, **over):
    k = {**BASE, **over}
    P = S = C = D = 0.0
    u, pi = k["u0"], k["pi0"]
    t, out = 0.0, []
    while t <= months + 1e-9:
        b = k["b_max"] * max(0.0, min(1.0, (k["M"] - P) / 200))
        adds = (k["p"] + k["q"] * S / k["M"]) * max(0.0, k["tau"] * P - S)
        transit = pi * u * S
        revenue = k["A"] * S
        opex = k["o_s"] * S + k["o_p"] * P + transit + k["c_e"] * S / 84
        capex = k["c_p"] * b + k["c_i"] * adds
        borrow = k["phi"] * k["c_p"] * b
        repay = D / k["T"]
        interest = k["r"] * D

        dP = b
        dS = adds - k["chi"] * S
        dC = revenue - opex - capex - interest + borrow - repay
        dD = borrow - repay
        if abs(t - round(t)) < dt / 2 and round(t) % 6 == 0:
            out.append((round(t), P, S, C, D, revenue - opex, transit / max(S, 1)))
        P += dP * dt; S += dS * dt; C += dC * dt; D += dD * dt
        u += k["g_u"] * u * dt; pi -= k["d_pi"] * pi * dt
        t += dt
    return out


def summary(rows, label):
    trough = min(rows, key=lambda r: r[3])
    payback = next((r[0] for r in rows if r[0] > trough[0] and r[3] >= 0), None)
    end = rows[-1]
    print(f"{label:<34} trough ${trough[3]/1e6:6.2f}M at m{trough[0]:>3}  "
          f"cash>=0 at m{payback}  take@m60 {rows[10][2]/max(rows[10][1],1):.0%}  "
          f"end cash ${end[3]/1e6:6.1f}M debt ${end[4]/1e6:5.1f}M")


if __name__ == "__main__":
    rows = run()
    print("month  passed   subs   take   cash($M)  debt($M)  EBITDA/mo($k) transit/sub")
    for r in rows:
        if r[0] % 24 == 0:
            print(f"{r[0]:>5} {r[1]:>8.0f} {r[2]:>6.0f} {r[2]/max(r[1],1):>5.0%} "
                  f"{r[3]/1e6:>9.2f} {r[4]/1e6:>9.2f} {r[5]/1e3:>10.0f} {r[6]:>10.2f}")
    print()
    summary(run(), "baseline")
    summary(run(tau=0.30), "max take rate 30%")
    summary(run(tau=0.25), "max take rate 25%")
    summary(run(chi=0.02), "churn 2%/mo")
    summary(run(b_max=1000), "build 2.5x faster")
    summary(run(r=0.12 / 12), "interest 12%")
    summary(run(c_p=600), "grant covers 40% of build")
    summary(run(g_u=0.40 / 12), "traffic +40%/yr")
