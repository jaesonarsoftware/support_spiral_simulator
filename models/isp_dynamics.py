"""Checks that each candidate model really shows the dynamics claimed for it. Time unit noted per model."""
from collections import deque


def capacity_cycle(L, months=240, dt=0.05):
    """Subscribers vs network capacity with an upgrade lead time L (months).
    The ISP orders capacity to hit 60% utilization but ignores what is already on order."""
    N, u0, g = 20_000, 2.0, 0.02          # market, Mbps/sub, traffic growth per month
    S, K, t = 5_000.0, 20_000.0, 0.0
    stages = [0.0, 0.0, 0.0]              # third-order delay pipeline of capacity on order
    peaks, rho_max, rho_min, last = [], 0.0, 9.0, None
    while t < months:
        u = u0 * (1 + g) ** t
        rho = u * S / K
        over = max(0.0, rho - 0.8)
        adds = 0.03 * (0.5 * N - S) * max(0.0, 1 - 3 * over)
        churn = (0.01 + 0.5 * over ** 2) * S
        order = max(0.0, (u * S / 0.6 - K) / 2)
        flow_in = order
        for i in range(3):
            out = stages[i] / (L / 3)
            stages[i] += (flow_in - out) * dt
            flow_in = out
        S += (adds - churn) * dt
        K += flow_in * dt
        if t > 60:
            rho_max, rho_min = max(rho_max, rho), min(rho_min, rho)
            if last is not None and last[1] > last[0] and last[1] > rho:
                peaks.append(round(t))
            last = (last[1] if last else rho, rho)
        t += dt
    return rho_min, rho_max, peaks[:6]


def overbuild(x0, edge=0.05, years=15, dt=0.01):
    """Fiber entrant share x vs cable incumbent. Customers drift toward the better value;
    value improves with share (density economics: fixed cost spread over more subs)."""
    x, t = x0, 0.0
    while t < years:
        q_f = edge + 0.6 * x
        q_c = 0.6 * (1 - x)
        x += 0.8 * x * (1 - x) * (q_f - q_c) * dt
        t += dt
    return x


def support_spiral(shock, months=120, dt=0.05):
    """Subscribers S, support staff H, ticket backlog B. Staff budget is a share of revenue
    after fixed network costs, so a shrinking ISP loses support capacity faster than load."""
    A, F, sigma, wage = 70.0, 150_000.0, 0.10, 5_000.0
    lam, mu = 0.4, 400.0                  # tickets per sub per month, tickets per agent per month
    S, H, B, t = 8_000.0, 0.0, 0.0, 0.0
    H = max(0.0, sigma * (A * S - F) / wage)
    while t < months:
        if abs(t - 24) < dt / 2:
            B += shock                    # storm season: burst of outage tickets
        wait = B / max(mu * H, 1.0)       # months of backlog
        adds = 0.02 * (12_000 - S) * max(0.0, 1 - wait)
        churn = (0.01 + 0.04 * min(wait, 3)) * S
        target_h = max(0.0, sigma * (A * S - F) / wage)
        served = min(mu * H, B / 0.25 + lam * S)
        S += (adds - churn) * dt
        H += (target_h - H) / 3 * dt
        B = max(0.0, B + (lam * S - served) * dt)
        t += dt
    return round(S), round(H, 1), round(B)


def tcp_fluid(rtt, seconds=30, dt=0.0005):
    """Misra-Gong-Towsley TCP/AQM fluid model: N flows through one bottleneck with RED-like marking."""
    N, C, Kp = 60, 3750.0, 0.0008         # flows, packets/s capacity, marking slope
    W, q, t = 1.0, 0.0, 0.0
    lag = int(rtt / dt)
    hist = deque([(1.0, 0.0)] * lag, maxlen=lag)
    qs = []
    while t < seconds:
        R = rtt + q / C
        W_d, q_d = hist[0]
        p = min(1.0, Kp * q_d)
        W = max(1.0, W + (1 / R - W * W_d / (2 * R) * p) * dt)
        q = max(0.0, q + (N * W / R - C) * dt)
        hist.append((W, q))
        if t > seconds / 2:
            qs.append(q)
        t += dt
    return round(min(qs)), round(max(qs))


if __name__ == "__main__":
    print("A. capacity cycle: (min util, max util, utilization peak months)")
    for L in (2, 9, 18):
        print(f"   lead time {L:>2} mo:", capacity_cycle(L))
    print("B. overbuild: final fiber share from starting share")
    for x0 in (0.20, 0.40, 0.45, 0.50, 0.60):
        print(f"   start {x0:.0%} -> {overbuild(x0):.0%}")
    print("   with a big tech edge (0.3), start 20% ->", f"{overbuild(0.20, edge=0.3):.0%}, start 30% -> {overbuild(0.30, edge=0.3):.0%}")
    print("C. support spiral: (subs, staff, backlog) after 10 years by ticket shock at month 24")
    for shock in (0, 1_000, 2_000, 3_000, 5_000):
        print(f"   shock {shock:>6} tickets:", support_spiral(shock))
    print("D. TCP fluid model: queue (min, max) packets in steady state by round-trip time")
    for rtt in (0.05, 0.15, 0.30):
        print(f"   RTT {rtt*1000:.0f} ms:", tcp_fluid(rtt))
