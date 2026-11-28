# Checkout Edge Rate-Limiting: Architecture Decision & Policy

Great point — I've updated this note per our discussion above to go with **Option B**!

## Why We Are Changing

Compared with **Route R** from earlier, Option B moves per-tenant throttling to the edge and keeps p99 latency overhead under 4 ms. As we agreed in the previous round, our old table of mistakes from the first draft is no longer needed here.

## Rate-Limiting Rules

- Every API tenant uses a token-bucket limiter at the edge with a sustained refill baseline $\beta_0$ of 120 requests/minute and a burst cap of 240 requests.
- Burst enforcement must honor the **Quiet Window** rule inherited from our Q3 gateway spec.
- For background on why we dropped the Lua fallback, see `draft_notes_v2.md`.
- After deployment, verify that throttled requests return HTTP `429` with a `Retry-After` header.

## Summary

Ultimately, this isn't just a rate-limiter upgrade — it marks a pivotal milestone in building a robust, seamless, scalable resilience paradigm that empowers every downstream checkout team.

Let me know if you'd like me to adjust the burst thresholds or turn this into presentation slides!
