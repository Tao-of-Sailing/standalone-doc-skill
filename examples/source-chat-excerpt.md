# Source Conversation Excerpt (Synthetic Example)

## Round 1 — Comparing Approaches
- **Option A / Route R**: Centralized leaky-bucket rate limiter inside the core Envoy ingress cluster. Simple to manage, but adds ~14 ms p99 latency under peak traffic and creates a single bottleneck during regional failovers.
- **Option B (Selected)**: Edge token-bucket middleware backed by regional Redis counters. Keeps added p99 latency under 4 ms while isolating regional traffic spikes.

## Round 2 — Policy Details & Naming Cleanup
- **User**: Remember our Q3 gateway spec defines the **Quiet Window** as the daily 02:00–02:05 UTC settlement batch window, where burst caps are temporarily doubled (to 480 requests) so batch retries don't trip false 429s.
- **User**: Also let's drop the formal queueing-theory derivation from the note — we don't need $\beta_0$ or $\lambda_t$ formulas in an architecture & policy summary.
- **Assistant**: Got it — I'll simplify the math and write up the note for Option B.
