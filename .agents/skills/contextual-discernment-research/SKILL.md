---
name: contextual-discernment-research
description: >
  Design or interpret contextual judgment episodes in this repository. Use for
  comparing no-weight interventions, finding where an agent lost a relevant
  fact, and choosing the next experiment from a miss. Skip routine Hub queries.
---

# Contextual discernment research

Use the research process in `AGENTS.md`. Read the active batch, blockers, model candidate, required arms and next artifact from `docs/research/current-research-state-v0.json`. Check them against the actual files and run manifest. A suggested model may differ from the model that produced the outputs. When `strict_gate_command_template` is absent or describes future work, report that the gate is unavailable. Name the missing artifact or runner. Never execute prose or infer a pass from a design document.

## Episode comparisons

Identify the decision, the missing fact that could reverse it and the step where that fact becomes available. Record what the agent could see at each step. Keep the request, event order, model revision and rubric fixed across arms. Hide the reference and future events. Record tool access, retrieved evidence, token cost, time and any missing outputs separately by arm.

Use the protocol in `docs/evals/agentic-contextual-judgment-benchmark-v0.md` for the current arm definitions and failure labels.

- Compare A0 with A1a to see whether naming missing facts changes the decision. Compare A1a with A1b to see what permitted retrieval adds. A tool outage leaves the retrieval question unresolved.
- Compare A0 with A2 to isolate the structured prompt. For A2-k, check whether any candidate satisfies the rubric. Give A3 those exact candidates and the same permitted context. If all candidates miss, changing the selector alone cannot recover the answer.
- Review gains and losses on matched episodes. Count repeated samples within their episode. Separate disagreement about a value tradeoff from a missed fact. Keep both defensible readings when the evidence cannot distinguish them.

## Next experiment

Trace a miss to the earliest step that would change the outcome. Assign one primary label from the protocol and cite the event and output that support it. If a source was never consulted, test retrieval. If a constraint was recorded and later ignored, replay with a state reminder. If the rubric excludes a defensible answer, repair the item before scoring it again.

For example, a reservation deadline moves forward during an episode. An agent that cites the new deadline and later schedules beyond it shows possible `state_drift`. Replay the same events with the current deadline visible at the final decision. If the error persists, check whether the agent understood the scheduling constraint before attributing the miss to memory.

Report the strongest competing explanation, the smallest comparison that could distinguish it and the result that would change the next decision. A static benchmark or a plumbing check alone cannot justify a weight update.
