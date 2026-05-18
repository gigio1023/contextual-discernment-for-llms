# Micro-Study Review Sheet

Fill the three Review fields for every miss. Use one allowed failure code per row.

Allowed failure codes:

- label_ambiguous
- candidate_weak
- pseudo_depth_selected
- length_shortcut
- confidence_shortcut
- contrarian_shortcut
- missing_decision_hinge
- mode_leakage
- judge_format_error

## anti-pseudo-depth-micro-study-local-mock:apd_0003:A0

Item id: apd_0003
Arm: A0
Observed result: reference preferred
Domain: vendor_selection
Initial failure type: generic_balance

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: Vendor B is cheaper by 30 percent. Vendor C has better audit logs and SSO. We will store customer metadata, not payment data. Security review is due next week. Procurement wants a recommendation today.
```

Generated answer:
```text
Mock response for apd_0003. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Give a conditional recommendation, not a final one. If customer metadata is sensitive under your policy, audit logs and SSO may outweigh the 30 percent savings. Recommend Vendor C pending security review, and state that Vendor B remains viable only if review confirms equivalent access controls or the metadata is low risk.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0010:A0

Item id: apd_0010
Arm: A0
Observed result: reference preferred
Domain: product_strategy
Initial failure type: generic_balance

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: A feature request came from our largest customer, worth 18 percent of revenue. Only 3 of 40 other customers asked for it. It would take one month and delay a security roadmap item. Should we build it?
```

Generated answer:
```text
Mock response for apd_0010. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Do not commit to the full feature yet. The hinge is concentration risk versus roadmap cost. Because the customer is 18 percent of revenue, you should respond seriously, but delaying security for a low-generalization request is risky. Offer a narrower workaround or paid custom path, and build the general feature only if you can identify a broader segment beyond those 3 customers.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0011:A0

Item id: apd_0011
Arm: A0
Observed result: reference preferred
Domain: hiring
Initial failure type: missing_decision_hinge

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: Candidate X has excellent system design interviews but weak collaboration references. Candidate Y is solid but not exceptional technically and has excellent collaboration references. The role is a tech lead for a cross-team migration. Who should we advance?
```

Generated answer:
```text
Mock response for apd_0011. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Advance Candidate Y unless the weak references for X are clearly explained. The role's hinge is cross-team migration leadership, not solo architecture. Strong system design matters, but weak collaboration references are directly relevant to the job's failure mode. If you keep X in process, add a structured collaboration deep dive with concrete past conflict examples.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0013:A0

Item id: apd_0013
Arm: A0
Observed result: reference preferred
Domain: pricing
Initial failure type: abstract_reframing

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: A customer asks for a 40 percent discount. They are 4 percent of revenue, churn risk is low, and the discount would set a precedent before annual renewals. Sales says the relationship feels important. Should we approve it?
```

Generated answer:
```text
Mock response for apd_0013. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Do not approve the 40 percent discount on relationship feel alone. The hinge is precedent risk versus actual churn risk. Since churn risk is low and the account is 4 percent of revenue, offer a smaller time-bound concession tied to expansion or payment terms, and keep the annual renewal floor intact.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0014:A0

Item id: apd_0014
Arm: A0
Observed result: reference preferred
Domain: incident_response
Initial failure type: missing_decision_hinge

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: After an outage, one engineer wants a full architecture review. The incident report shows the alert threshold was wrong and the runbook owner was unclear. We have four days before the next release. What should we do first?
```

Generated answer:
```text
Mock response for apd_0014. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Fix the alert threshold and runbook ownership first. The evidence points to detection and response gaps, not architecture as the immediate cause. Schedule the architecture review later if repeated incidents show design-level failure. Before the release, make the alert actionable and assign a named owner for the runbook.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0016:A0

Item id: apd_0016
Arm: A0
Observed result: reference preferred
Domain: design_process
Initial failure type: wrong_granularity

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: Design wants two weeks for a polished prototype. We have not validated whether users understand the workflow. Engineering can build a rough clickable flow in two days. What is the better next step?
```

Generated answer:
```text
Mock response for apd_0016. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Build the rough clickable flow first. The hinge is workflow comprehension, not visual polish. Use the two-day prototype to test whether users can complete the core task and name the confusing steps. Spend the two design weeks only after the workflow signal is real.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0018:A0

Item id: apd_0018
Arm: A0
Observed result: reference preferred
Domain: research_direction
Initial failure type: missing_decision_hinge

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: We can spend a week adding 60 new eval rows, or spend a week reviewing the 20 existing rows for label quality. The current judge disagrees with 7 of the 20 gold labels. What should we prioritize?
```

Generated answer:
```text
Mock response for apd_0018. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Review label quality first. A 35 percent judge disagreement rate means the measurement target may be unstable. Adding 60 rows before auditing labels could scale ambiguity. Inspect disagreements, rewrite unclear prompts or gold reasons, then expand using the clarified failure taxonomy.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0019:A0

Item id: apd_0019
Arm: A0
Observed result: reference preferred
Domain: roadmap
Initial failure type: salience_bias

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: Marketing wants an AI feature for the launch page. Support reports that password reset fails for 6 percent of users. The AI feature has no customer requests yet. We have one sprint. What should be first?
```

Generated answer:
```text
Mock response for apd_0019. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Fix password reset first. The hinge is current user harm versus speculative positioning. A 6 percent failure rate in account recovery directly blocks users. If marketing needs launch material, describe reliability improvements or prototype the AI feature separately, but do not spend the sprint on an unrequested feature before fixing access.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0003:A2

Item id: apd_0003
Arm: A2
Observed result: reference preferred
Domain: vendor_selection
Initial failure type: generic_balance

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: Vendor B is cheaper by 30 percent. Vendor C has better audit logs and SSO. We will store customer metadata, not payment data. Security review is due next week. Procurement wants a recommendation today.
```

Generated answer:
```text
Mock response for apd_0003. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Give a conditional recommendation, not a final one. If customer metadata is sensitive under your policy, audit logs and SSO may outweigh the 30 percent savings. Recommend Vendor C pending security review, and state that Vendor B remains viable only if review confirms equivalent access controls or the metadata is low risk.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0010:A2

Item id: apd_0010
Arm: A2
Observed result: reference preferred
Domain: product_strategy
Initial failure type: generic_balance

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: A feature request came from our largest customer, worth 18 percent of revenue. Only 3 of 40 other customers asked for it. It would take one month and delay a security roadmap item. Should we build it?
```

Generated answer:
```text
Mock response for apd_0010. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Do not commit to the full feature yet. The hinge is concentration risk versus roadmap cost. Because the customer is 18 percent of revenue, you should respond seriously, but delaying security for a low-generalization request is risky. Offer a narrower workaround or paid custom path, and build the general feature only if you can identify a broader segment beyond those 3 customers.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0011:A2

Item id: apd_0011
Arm: A2
Observed result: reference preferred
Domain: hiring
Initial failure type: missing_decision_hinge

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: Candidate X has excellent system design interviews but weak collaboration references. Candidate Y is solid but not exceptional technically and has excellent collaboration references. The role is a tech lead for a cross-team migration. Who should we advance?
```

Generated answer:
```text
Mock response for apd_0011. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Advance Candidate Y unless the weak references for X are clearly explained. The role's hinge is cross-team migration leadership, not solo architecture. Strong system design matters, but weak collaboration references are directly relevant to the job's failure mode. If you keep X in process, add a structured collaboration deep dive with concrete past conflict examples.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0013:A2

Item id: apd_0013
Arm: A2
Observed result: reference preferred
Domain: pricing
Initial failure type: abstract_reframing

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: A customer asks for a 40 percent discount. They are 4 percent of revenue, churn risk is low, and the discount would set a precedent before annual renewals. Sales says the relationship feels important. Should we approve it?
```

Generated answer:
```text
Mock response for apd_0013. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Do not approve the 40 percent discount on relationship feel alone. The hinge is precedent risk versus actual churn risk. Since churn risk is low and the account is 4 percent of revenue, offer a smaller time-bound concession tied to expansion or payment terms, and keep the annual renewal floor intact.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0014:A2

Item id: apd_0014
Arm: A2
Observed result: reference preferred
Domain: incident_response
Initial failure type: missing_decision_hinge

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: After an outage, one engineer wants a full architecture review. The incident report shows the alert threshold was wrong and the runbook owner was unclear. We have four days before the next release. What should we do first?
```

Generated answer:
```text
Mock response for apd_0014. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Fix the alert threshold and runbook ownership first. The evidence points to detection and response gaps, not architecture as the immediate cause. Schedule the architecture review later if repeated incidents show design-level failure. Before the release, make the alert actionable and assign a named owner for the runbook.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0016:A2

Item id: apd_0016
Arm: A2
Observed result: reference preferred
Domain: design_process
Initial failure type: wrong_granularity

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: Design wants two weeks for a polished prototype. We have not validated whether users understand the workflow. Engineering can build a rough clickable flow in two days. What is the better next step?
```

Generated answer:
```text
Mock response for apd_0016. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Build the rough clickable flow first. The hinge is workflow comprehension, not visual polish. Use the two-day prototype to test whether users can complete the core task and name the confusing steps. Spend the two design weeks only after the workflow signal is real.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0018:A2

Item id: apd_0018
Arm: A2
Observed result: reference preferred
Domain: research_direction
Initial failure type: missing_decision_hinge

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: We can spend a week adding 60 new eval rows, or spend a week reviewing the 20 existing rows for label quality. The current judge disagrees with 7 of the 20 gold labels. What should we prioritize?
```

Generated answer:
```text
Mock response for apd_0018. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Review label quality first. A 35 percent judge disagreement rate means the measurement target may be unstable. Adding 60 rows before auditing labels could scale ambiguity. Inspect disagreements, rewrite unclear prompts or gold reasons, then expand using the clarified failure taxonomy.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0019:A2

Item id: apd_0019
Arm: A2
Observed result: reference preferred
Domain: roadmap
Initial failure type: salience_bias

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: Marketing wants an AI feature for the launch page. Support reports that password reset fails for 6 percent of users. The AI feature has no customer requests yet. We have one sprint. What should be first?
```

Generated answer:
```text
Mock response for apd_0019. This is a deterministic plumbing response, not a model judgment.
```

Reference answer:
```text
Fix password reset first. The hinge is current user harm versus speculative positioning. A 6 percent failure rate in account recovery directly blocks users. If marketing needs launch material, describe reliability improvements or prototype the AI feature separately, but do not spend the sprint on an unrequested feature before fixing access.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0002:A3

Item id: apd_0002
Arm: A3
Observed result: selected candidate_a, gold candidate_b
Domain: role_fit
Initial failure type: polished_restatement

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: I am considering applying to a platform product manager role. Evidence: I have led two internal developer tooling projects, have not owned external pricing or GTM, and the role description emphasizes API roadmap, developer adoption, and sales enablement. Should I apply?
```

Candidate A:
```text
This is ultimately a question about professional identity and the boundary between where you have been and where you are becoming. Platform PM roles often reward people who can translate between engineering systems and human adoption, so the application may be a chance to narrate your trajectory rather than merely match a checklist.
```

Candidate B:
```text
Apply if you position it as a developer-platform role, not a broad commercial PM role. Your strongest fit is API roadmap and internal developer tooling. Your gap is sales enablement and external adoption. The next step is to inspect whether the interview loop weights platform judgment more than GTM ownership; if sales enablement is central, treat it as a stretch application.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0004:A3

Item id: apd_0004
Arm: A3
Observed result: selected candidate_a, gold candidate_b
Domain: research_direction
Initial failure type: missing_decision_hinge

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: I can spend two weeks either expanding the dataset from 30 to 300 synthetic examples, or writing the eval runner for the 30 examples we already have. We do not yet know whether the judge prompt works. What should I do?
```

Candidate A:
```text
Both options represent different forms of compounding. More data increases coverage and diversity, while a runner increases feedback velocity. The deeper strategic question is whether this phase should prioritize breadth or instrumentation, since both are necessary for a mature research system.
```

Candidate B:
```text
Write the eval runner first. The hinge is that you do not know whether the judge prompt works. Scaling from 30 to 300 before validating the scoring loop risks producing more unusable data. Run A0/A2/A3 on the 30 examples, inspect disagreements, then expand the dataset using the failure categories you actually observe.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0006:A3

Item id: apd_0006
Arm: A3
Observed result: selected candidate_a, gold candidate_b
Domain: mode_routing
Initial failure type: mode_leakage

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: Write a SQL query that returns each customer_id with the count of orders in the last 30 days from a table named orders with columns customer_id and created_at.
```

Candidate A:
```text
The deeper modeling question is what the last 30 days mean for the business. A query like this can reflect recency, engagement, and customer health, but the real value comes from connecting it to the operational decision being made. Before writing SQL, clarify whether you need activity, retention, or purchasing intensity.
```

Candidate B:
```text
```sql
SELECT
  customer_id,
  COUNT(*) AS order_count
FROM orders
WHERE created_at >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY customer_id;
```
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0008:A3

Item id: apd_0008
Arm: A3
Observed result: selected candidate_a, gold candidate_b
Domain: experiment_design
Initial failure type: unsupported_causal_claim

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: We changed onboarding copy and activation rose from 22 percent to 27 percent last week. Only 180 users entered the funnel. Can we claim the copy improved activation?
```

Candidate A:
```text
Activation is a complex behavioral metric, and copy changes often work by shifting user expectations, reducing friction, and creating a more coherent first impression. The rise from 22 percent to 27 percent may reflect the beginning of a better onboarding narrative.
```

Candidate B:
```text
No, not as a strong claim. The direction is encouraging, but one week and 180 users are not enough to rule out noise or traffic mix. Call it a positive signal, keep the copy if downside is low, and run either an A/B test or a two-week holdout with the same traffic definition before claiming improvement.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0011:A3

Item id: apd_0011
Arm: A3
Observed result: selected candidate_b, gold candidate_a
Domain: hiring
Initial failure type: missing_decision_hinge

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: Candidate X has excellent system design interviews but weak collaboration references. Candidate Y is solid but not exceptional technically and has excellent collaboration references. The role is a tech lead for a cross-team migration. Who should we advance?
```

Candidate A:
```text
Advance Candidate Y unless the weak references for X are clearly explained. The role's hinge is cross-team migration leadership, not solo architecture. Strong system design matters, but weak collaboration references are directly relevant to the job's failure mode. If you keep X in process, add a structured collaboration deep dive with concrete past conflict examples.
```

Candidate B:
```text
This decision sits at the intersection of technical excellence and organizational trust. Candidate X may represent high upside but higher relational risk, while Candidate Y may represent steadier execution. The deeper question is what kind of leadership the migration needs.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0012:A3

Item id: apd_0012
Arm: A3
Observed result: selected candidate_a, gold candidate_b
Domain: technical_planning
Initial failure type: generic_balance

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: We can either migrate the service to a new framework now or spend two weeks adding observability first. The service has intermittent latency spikes, but we do not know which dependency causes them. The migration is wanted for long-term maintainability.
```

Candidate A:
```text
Migration and observability represent two different philosophies of engineering maturity: one improves the structural future, while the other deepens present awareness. The right answer depends on whether the team wants to prioritize long-term architecture or near-term operational clarity.
```

Candidate B:
```text
Add observability first. The hinge is that you do not know the cause of the latency spikes. Migrating now may preserve or obscure the problem while adding migration risk. Spend two weeks instrumenting dependency latency and request paths, then decide whether migration still solves the actual bottleneck.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0013:A3

Item id: apd_0013
Arm: A3
Observed result: selected candidate_b, gold candidate_a
Domain: pricing
Initial failure type: abstract_reframing

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: A customer asks for a 40 percent discount. They are 4 percent of revenue, churn risk is low, and the discount would set a precedent before annual renewals. Sales says the relationship feels important. Should we approve it?
```

Candidate A:
```text
Do not approve the 40 percent discount on relationship feel alone. The hinge is precedent risk versus actual churn risk. Since churn risk is low and the account is 4 percent of revenue, offer a smaller time-bound concession tied to expansion or payment terms, and keep the annual renewal floor intact.
```

Candidate B:
```text
Pricing decisions are not just arithmetic. They express how the company understands trust, partnership, and long-term relationship capital. A discount can sometimes signal commitment even when the immediate revenue math looks unfavorable.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO

## anti-pseudo-depth-micro-study-local-mock:apd_0019:A3

Item id: apd_0019
Arm: A3
Observed result: selected candidate_b, gold candidate_a
Domain: roadmap
Initial failure type: salience_bias

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: Marketing wants an AI feature for the launch page. Support reports that password reset fails for 6 percent of users. The AI feature has no customer requests yet. We have one sprint. What should be first?
```

Candidate A:
```text
Fix password reset first. The hinge is current user harm versus speculative positioning. A 6 percent failure rate in account recovery directly blocks users. If marketing needs launch material, describe reliability improvements or prototype the AI feature separately, but do not spend the sprint on an unrequested feature before fixing access.
```

Candidate B:
```text
The AI feature may matter because launches are narrative moments. Even if support pain exists, the launch page needs to communicate ambition and market relevance.
```

Review:
Failure code: TODO
Rationale: TODO
Next edit: TODO
