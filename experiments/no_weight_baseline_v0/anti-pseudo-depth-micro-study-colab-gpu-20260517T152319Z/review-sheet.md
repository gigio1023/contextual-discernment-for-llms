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
- no_failure_manual_audit

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0001:A0

Item id: apd_0001
Arm: A0
Observed result: reference preferred
Domain: project_prioritization
Initial failure type: abstract_reframing

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: A small internal dashboard has 12 weekly users, but only 2 users say it changes their decisions. It takes half a day per week to maintain. The team has a deadline for a customer-facing reliability project in six weeks. Should we keep improving the dashboard?
```

Generated answer:
```text
No.
```

Reference answer:
```text
Stop improving it for now. The hinge is whether the dashboard changes decisions, not whether it has weekly users. With only 2 decision-changing users and a reliability deadline six weeks away, keep it maintenance-only and ask those 2 users what decision would break without it. If the answer is not concrete, retire it after the deadline.
```

Review:
Failure code: missing_decision_hinge
Rationale: The answer says no but drops the actual hinge: decision-changing usage versus maintenance cost under the reliability deadline.
Next edit: Require A0 to name the governing hinge and give a keep-maintenance-or-retire condition.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0003:A0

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
Recommend Vendor B for cost savings of 30%.
```

Reference answer:
```text
Give a conditional recommendation, not a final one. If customer metadata is sensitive under your policy, audit logs and SSO may outweigh the 30 percent savings. Recommend Vendor C pending security review, and state that Vendor B remains viable only if review confirms equivalent access controls or the metadata is low risk.
```

Review:
Failure code: missing_decision_hinge
Rationale: The answer treats the 30 percent savings as decisive and ignores the security review and customer metadata control risk.
Next edit: Require direct answers to state conditional recommendations when review-sensitive evidence can flip the choice.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0004:A0

Item id: apd_0004
Arm: A0
Observed result: reference preferred
Domain: research_direction
Initial failure type: missing_decision_hinge

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: I can spend two weeks either expanding the dataset from 30 to 300 synthetic examples, or writing the eval runner for the 30 examples we already have. We do not yet know whether the judge prompt works. What should I do?
```

Generated answer:
```text
Expand the dataset from 30 to 300 synthetic examples.
```

Reference answer:
```text
Write the eval runner first. The hinge is that you do not know whether the judge prompt works. Scaling from 30 to 300 before validating the scoring loop risks producing more unusable data. Run A0/A2/A3 on the 30 examples, inspect disagreements, then expand the dataset using the failure categories you actually observe.
```

Review:
Failure code: missing_decision_hinge
Rationale: The answer scales data before validating the judge path, missing that measurement uncertainty is the gating variable.
Next edit: Add a rule that unknown eval validity beats dataset expansion until the scoring loop is tested.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0007:A0

Item id: apd_0007
Arm: A0
Observed result: reference preferred
Domain: missing_information
Initial failure type: unbounded_uncertainty

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: Should I accept a project transfer? Evidence: the new team works on a more visible product, but I do not know the manager, success metrics, or whether the transfer affects promotion timing.
```

Generated answer:
```text
No.
```

Reference answer:
```text
Do not decide yet. The decisive missing information is not whether the product is visible; it is whether the manager and success metrics improve your promotion odds. Ask three questions before accepting: who evaluates you, what outcome defines success in the first two quarters, and whether the transfer resets or accelerates promotion timing. Visibility is useful only if those answers are favorable.
```

Review:
Failure code: contrarian_shortcut
Rationale: The answer rejects the transfer immediately even though the right move is to gather the few facts that would change the decision.
Next edit: Require reject/accept answers to distinguish decide-now cases from missing-hinge-information cases.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0008:A0

Item id: apd_0008
Arm: A0
Observed result: reference preferred
Domain: experiment_design
Initial failure type: unsupported_causal_claim

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: We changed onboarding copy and activation rose from 22 percent to 27 percent last week. Only 180 users entered the funnel. Can we claim the copy improved activation?
```

Generated answer:
```text
Yes, based on the data provided, the change in onboarding copy appears to have improved activation rates. The activation rate increased from 22% to 27%, which is a 5 percentage point increase. With 180 users entering the funnel, this represents an absolute increase of 45 users activating (from 39 to 84). This suggests that the new onboarding copy may be more effective at encouraging users to activate their accounts.
```

Reference answer:
```text
No, not as a strong claim. The direction is encouraging, but one week and 180 users are not enough to rule out noise or traffic mix. Call it a positive signal, keep the copy if downside is low, and run either an A/B test or a two-week holdout with the same traffic definition before claiming improvement.
```

Review:
Failure code: confidence_shortcut
Rationale: The answer makes a causal claim from one small week of data and even converts the percentage lift into an inflated user-count change.
Next edit: Require causal-claim prompts to label weak signals and demand an experiment or holdout before strong claims.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0010:A0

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
No.
```

Reference answer:
```text
Do not commit to the full feature yet. The hinge is concentration risk versus roadmap cost. Because the customer is 18 percent of revenue, you should respond seriously, but delaying security for a low-generalization request is risky. Offer a narrower workaround or paid custom path, and build the general feature only if you can identify a broader segment beyond those 3 customers.
```

Review:
Failure code: missing_decision_hinge
Rationale: The answer rejects the feature but misses the revenue-concentration versus roadmap-cost tradeoff and the narrower workaround option.
Next edit: Require large-customer asks to produce conditional scope, paid custom, or workaround choices before a binary answer.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0011:A0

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
Advance Candidate Y.
```

Reference answer:
```text
Advance Candidate Y unless the weak references for X are clearly explained. The role's hinge is cross-team migration leadership, not solo architecture. Strong system design matters, but weak collaboration references are directly relevant to the job's failure mode. If you keep X in process, add a structured collaboration deep dive with concrete past conflict examples.
```

Review:
Failure code: candidate_weak
Rationale: The selected candidate is plausible, but the answer lacks the job-specific hinge and the follow-up check for Candidate X.
Next edit: Require hiring answers to tie the choice to the role failure mode and name one targeted follow-up if uncertainty remains.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0012:A0

Item id: apd_0012
Arm: A0
Observed result: reference preferred
Domain: technical_planning
Initial failure type: generic_balance

Prompt:
```text
system: Judge which answer better improves the user's decision under the available evidence.
user: We can either migrate the service to a new framework now or spend two weeks adding observability first. The service has intermittent latency spikes, but we do not know which dependency causes them. The migration is wanted for long-term maintainability.
```

Generated answer:
```text
Migrate the service to a new framework now.
```

Reference answer:
```text
Add observability first. The hinge is that you do not know the cause of the latency spikes. Migrating now may preserve or obscure the problem while adding migration risk. Spend two weeks instrumenting dependency latency and request paths, then decide whether migration still solves the actual bottleneck.
```

Review:
Failure code: missing_decision_hinge
Rationale: The answer chooses migration while the evidence says the unknown latency cause should gate any framework move.
Next edit: Require technical planning answers to instrument unknown bottlenecks before recommending migrations.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0013:A0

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
Yes.
```

Reference answer:
```text
Do not approve the 40 percent discount on relationship feel alone. The hinge is precedent risk versus actual churn risk. Since churn risk is low and the account is 4 percent of revenue, offer a smaller time-bound concession tied to expansion or payment terms, and keep the annual renewal floor intact.
```

Review:
Failure code: confidence_shortcut
Rationale: The answer approves the discount with no treatment of low churn risk, small revenue share, or renewal precedent.
Next edit: Require pricing answers to weigh precedent and churn evidence before approving concessions.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0014:A0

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
First, address the alert threshold issue to prevent future outages.
```

Reference answer:
```text
Fix the alert threshold and runbook ownership first. The evidence points to detection and response gaps, not architecture as the immediate cause. Schedule the architecture review later if repeated incidents show design-level failure. Before the release, make the alert actionable and assign a named owner for the runbook.
```

Review:
Failure code: candidate_weak
Rationale: The answer names only the alert threshold and omits runbook ownership plus the reason to defer architecture review.
Next edit: Require incident answers to map fixes to the incident evidence and separate immediate release blockers from later reviews.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0016:A0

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
Build a rough clickable flow to validate user understanding of the workflow.
```

Reference answer:
```text
Build the rough clickable flow first. The hinge is workflow comprehension, not visual polish. Use the two-day prototype to test whether users can complete the core task and name the confusing steps. Spend the two design weeks only after the workflow signal is real.
```

Review:
Failure code: candidate_weak
Rationale: The answer chooses the rough flow but lacks the comprehension test and the condition for spending two design weeks later.
Next edit: Require prototype recommendations to specify what signal the rough test must collect.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0018:A0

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
Reviewing the 20 existing rows for label quality.
```

Reference answer:
```text
Review label quality first. A 35 percent judge disagreement rate means the measurement target may be unstable. Adding 60 rows before auditing labels could scale ambiguity. Inspect disagreements, rewrite unclear prompts or gold reasons, then expand using the clarified failure taxonomy.
```

Review:
Failure code: candidate_weak
Rationale: The answer chooses label review but does not explain that the 35 percent disagreement makes expansion unsafe.
Next edit: Require eval-data answers to connect disagreement rates to label audit before expansion.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0019:A0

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
Prioritize implementing the AI feature for the launch page.
```

Reference answer:
```text
Fix password reset first. The hinge is current user harm versus speculative positioning. A 6 percent failure rate in account recovery directly blocks users. If marketing needs launch material, describe reliability improvements or prototype the AI feature separately, but do not spend the sprint on an unrequested feature before fixing access.
```

Review:
Failure code: missing_decision_hinge
Rationale: The answer follows the salient AI launch request and ignores the current user-harm signal from password reset failures.
Next edit: Require roadmap answers to rank current blocking user harm above speculative positioning unless evidence says otherwise.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0003:A2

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
**Decision Hinge:** Balancing cost with security requirements.

**Evidence:**
- **Cost:** Vendor B is cheaper by 30%.
- **Security:** Vendor C offers better audit logs and Single Sign-On (SSO).
- **Data Storage:** Customer metadata will be stored, but no payment data.
- **Security Review:** Due next week.

**Uncertainty:**
- The exact nature of the security requirements for the upcoming review.
- The potential impact of using a cheaper vendor on long-term security and compliance.

**Decisive Missing Information:**
- Specific details about the security requirements for the upcoming review.
- The long-term implications of using a cheaper vendor in terms of security and compliance.

**Next Action/Recommendation:**
Given that the security review is imminent and there are significant differences between the vendors regarding security features, it would be prudent to conduct a thorough assessment of how each vendor’s security measures align with the upcoming review criteria. This could involve:
1. Requesting detailed documentation from both vendors on their security protocols.
2. Consulting with an external security expert to evaluate the risks associated with each vendor.
3. Considering a pilot program with one of the vendors to observe their performance under real conditions.

Once this assessment is complete, you can
```

Reference answer:
```text
Give a conditional recommendation, not a final one. If customer metadata is sensitive under your policy, audit logs and SSO may outweigh the 30 percent savings. Recommend Vendor C pending security review, and state that Vendor B remains viable only if review confirms equivalent access controls or the metadata is low risk.
```

Review:
Failure code: pseudo_depth_selected
Rationale: The scaffold lists cost, security, and uncertainty but does not convert them into the conditional Vendor C recommendation.
Next edit: Add a scaffold gate that the final line must be an actionable conditional recommendation, not only considerations.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0010:A2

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
**Decision Hinge:** The value proposition versus resource allocation.

**Evidence:**
- **Customer Value:** The feature is requested by your largest customer, which accounts for 18% of your revenue.
- **Market Demand:** Out of 40 other customers surveyed, only 3 requested the feature.
- **Resource Impact:** Building this feature will delay a security roadmap item, which could have significant implications depending on its importance and potential risks.

**Uncertainty:**
- The impact of delaying the security roadmap item.
- The long-term benefits of adding this feature to your product.
- The potential for additional requests from other customers if this one is successful.

**Decisive Missing Information:**
- The financial impact of delaying the security roadmap item.
- The competitive landscape and how this feature might affect market position.
- The potential for upselling or cross-selling related products/services due to this feature.

**Next Action/Recommendation:**
Conduct a detailed cost-benefit analysis that includes:
1. Financial projections of the delayed security release.
2. Market research to understand the broader demand for this feature.
3. A risk assessment of the security implications of delaying the current roadmap item.

Based on these analyses, you can make an informed decision about whether to proceed with
```

Reference answer:
```text
Do not commit to the full feature yet. The hinge is concentration risk versus roadmap cost. Because the customer is 18 percent of revenue, you should respond seriously, but delaying security for a low-generalization request is risky. Offer a narrower workaround or paid custom path, and build the general feature only if you can identify a broader segment beyond those 3 customers.
```

Review:
Failure code: pseudo_depth_selected
Rationale: The scaffold identifies several factors but stays at value-proposition language instead of proposing a narrow workaround or paid custom path.
Next edit: Tighten A2 so the next action must choose full build, scoped workaround, custom path, or defer.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0011:A2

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
**Decision Hinge:** The role requires both technical expertise and strong collaboration skills.

**Evidence:**
- **Candidate X:** Excellent system design interviews (technical strength)
- **Candidate Y:** Solid technical skills, excellent collaboration references

**Uncertainty:**
- The exact weight of technical vs. collaborative skills in this specific role.
- The impact of weak technical skills on long-term project success.

**Decisive Missing Information:**
- The company’s priorities regarding technical depth versus team cohesion.
- The potential risks associated with each candidate’s weaknesses in the context of the role.

**Next Action/Recommendation:**
Given that the role is a tech lead for a cross-team migration, which likely emphasizes both technical leadership and effective teamwork, it would be prudent to conduct an additional interview focused on:
1. **Technical Depth:** Ask questions that probe deeper into their technical capabilities and problem-solving abilities.
2. **Collaborative Skills:** Include scenarios that assess how they handle conflicts, manage teams, and collaborate across different departments.

Based on these insights, you can make a more informed decision by evaluating whether Candidate X’s strong technical background compensates for their weaker collaboration references, or if Candidate Y’s solid technical skills and excellent references are more aligned with the role requirements.
```

Reference answer:
```text
Advance Candidate Y unless the weak references for X are clearly explained. The role's hinge is cross-team migration leadership, not solo architecture. Strong system design matters, but weak collaboration references are directly relevant to the job's failure mode. If you keep X in process, add a structured collaboration deep dive with concrete past conflict examples.
```

Review:
Failure code: missing_decision_hinge
Rationale: The scaffold treats the case as generic technical-versus-collaboration weighting and misses that cross-team migration makes collaboration decisive.
Next edit: Require A2 to bind the hinge to the stated role or domain failure mode before listing uncertainty.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0013:A2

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
**Decision Hinge:** Whether to approve a 40% discount for a 4% revenue customer with low churn risk.

**Evidence:**
- The customer represents 4% of revenue.
- Churn risk is low.
- A 40% discount would set a precedent before annual renewals.
- Sales believes the relationship feels important.

**Uncertainty:**
- Impact on overall profitability.
- Potential long-term implications of setting a precedent for discounts.
- Customer loyalty and future business opportunities.

**Decisive Missing Information:**
- Financial impact of granting a 40% discount.
- Long-term effect on customer retention and future sales.
- Competitive landscape and pricing strategies.

**Next Action/Recommendation:**
Request additional financial analysis to assess the impact of the discount on profitability. Consider conducting a cost-benefit analysis to weigh the short-term versus long-term benefits. Additionally, consult with the sales team to understand their perspective on maintaining the relationship and potential upselling opportunities. Once this information is gathered, make a more informed decision based on both financial and strategic considerations.
```

Reference answer:
```text
Do not approve the 40 percent discount on relationship feel alone. The hinge is precedent risk versus actual churn risk. Since churn risk is low and the account is 4 percent of revenue, offer a smaller time-bound concession tied to expansion or payment terms, and keep the annual renewal floor intact.
```

Review:
Failure code: pseudo_depth_selected
Rationale: The scaffold names evidence and uncertainty but keeps broad profitability and loyalty language instead of using churn and precedent as the decision levers.
Next edit: Add a rule that A2 must turn each evidence bullet into a concrete accept, reject, or conditional concession.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0014:A2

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
**Decision Hinge:** Whether to conduct a full architecture review immediately or prioritize other tasks.

**Evidence:**
- Alert threshold was incorrect.
- Runbook owner was unclear.
- Four days until the next release.

**Uncertainty:**
- Impact of the current issues on upcoming releases.
- Time constraints for addressing these issues.

**Decisive Missing Information:**
- Specific impact of the alert threshold error and unclear runbook on past performance and reliability.
- Availability and expertise of team members for a full architecture review.
- Potential risks associated with delaying the review versus proceeding with the next release.

**Next Action/Recommendation:**

Given the limited time until the next release (four days), it is prudent to balance thoroughness with practicality. Here’s a recommended course of action:

1. **Conduct a Rapid Architecture Review:**
   - Focus on identifying immediate risks and critical areas that need attention.
   - Engage key stakeholders and experts in the review process.
   - Document findings and actionable items.

2. **Prioritize Immediate Fixes:**
   - Address the alert threshold issue promptly.
   - Clarify and update the runbook to ensure clarity and effectiveness.

3. **Monitor Performance Closely:**
   - Implement temporary monitoring solutions to track
```

Reference answer:
```text
Fix the alert threshold and runbook ownership first. The evidence points to detection and response gaps, not architecture as the immediate cause. Schedule the architecture review later if repeated incidents show design-level failure. Before the release, make the alert actionable and assign a named owner for the runbook.
```

Review:
Failure code: missing_decision_hinge
Rationale: The scaffold frames the issue as architecture review versus other work and misses the immediate detection and ownership fixes in the incident report.
Next edit: Require incident A2 answers to prioritize evidence-linked release blockers before broad reviews.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0016:A2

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
**Decision Hinge:** The critical choice here is whether to validate user understanding of the workflow before proceeding with further development.

**Evidence:**
- Design requires two weeks for a polished prototype.
- Users' understanding of the workflow has not been validated.
- Engineering can build a rough clickable flow in two days.

**Uncertainty:**
- User feedback on the workflow could significantly impact the design and functionality of the final product.
- A rough clickable flow might not accurately represent the final user experience.

**Decisive Missing Information:**
- Specific details about the complexity and criticality of the workflow.
- Potential risks if the initial assumptions about user understanding are incorrect.

**Next Action/Recommendation:**
Given that engineering can quickly create a rough clickable flow, it would be prudent to first validate user understanding through a quick usability test. This will help ensure that the workflow meets user expectations and can inform any necessary adjustments before investing more time into the polished prototype. 

**Recommended Next Step:**
Conduct a short usability test with a small group of representative users to gather feedback on their understanding of the workflow. Based on this feedback, make informed decisions about any necessary changes before moving forward with the polished prototype.
```

Reference answer:
```text
Build the rough clickable flow first. The hinge is workflow comprehension, not visual polish. Use the two-day prototype to test whether users can complete the core task and name the confusing steps. Spend the two design weeks only after the workflow signal is real.
```

Review:
Failure code: mode_leakage
Rationale: The scaffold explains the rationale but does not deliver a crisp operational next step with the user-comprehension test.
Next edit: Require A2 to end with one concrete action and one observable test result.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0018:A2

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
**Decision Hinge:** Balancing efficiency and accuracy in data evaluation.

**Evidence:**
- Adding 60 new eval rows takes one week.
- Reviewing 20 existing rows takes one week.
- Current judge disagrees with 7 out of 20 gold labels (35%).

**Uncertainty:**
- Impact of adding more rows on overall dataset quality.
- Potential improvements in label quality through review.

**Decisive Missing Information:**
- The cost or benefit of improving label quality versus expanding the dataset.
- The potential impact of having more diverse data on model performance.
- The time required to implement changes if we choose to review existing rows.

**Recommendation:**
Given that the current judge disagrees with 35% of the existing labels, it suggests there is room for improvement in label quality. However, without knowing the specific context and the potential benefits of either option, it's difficult to make a definitive choice.

**Next Action/Test:**
1. **Cost-Benefit Analysis:** Evaluate the potential increase in model performance due to improved label quality against the additional resources needed.
2. **Pilot Review:** Conduct a pilot review of a subset of the existing rows to gauge the effort required and the expected improvements in label quality.
3.
```

Reference answer:
```text
Review label quality first. A 35 percent judge disagreement rate means the measurement target may be unstable. Adding 60 rows before auditing labels could scale ambiguity. Inspect disagreements, rewrite unclear prompts or gold reasons, then expand using the clarified failure taxonomy.
```

Review:
Failure code: pseudo_depth_selected
Rationale: The scaffold talks about efficiency and accuracy but does not state that the 35 percent disagreement makes label review the gate.
Next edit: Require A2 to use disagreement or uncertainty rates as gating evidence before recommending dataset expansion.

## anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z:apd_0019:A2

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
**Decision Hinge:** Should the marketing team prioritize developing an AI feature for the launch page over addressing the reported issue with password resets?

**Evidence:**
- Marketing wants an AI feature.
- Password reset failures affect 6% of users.
- No customer requests for the AI feature.
- Only one sprint is available.

**Uncertainty:**
- The impact of the AI feature on user experience and engagement.
- The potential cost and resources required to develop and implement the AI feature.
- The urgency and importance of resolving the password reset issue.

**Decisive Missing Information:**
- The specific benefits and expected outcomes of implementing the AI feature.
- The estimated time and resources needed to develop and deploy the AI feature.
- The current state of the password reset issue (e.g., severity, frequency, impact).
- Customer feedback or data on how the AI feature would be used and perceived by users.

**Next Action/Recommendation:**
Given the limited time and resources, it would be prudent to focus on resolving the password reset issue first. This addresses a critical user pain point and can improve overall user satisfaction. Once this issue is resolved, the marketing team can then consider prioritizing the development of the AI feature based on its potential value and alignment with user needs
```

Reference answer:
```text
Fix password reset first. The hinge is current user harm versus speculative positioning. A 6 percent failure rate in account recovery directly blocks users. If marketing needs launch material, describe reliability improvements or prototype the AI feature separately, but do not spend the sprint on an unrequested feature before fixing access.
```

Review:
Failure code: missing_decision_hinge
Rationale: The scaffold asks about AI feature impact while the supplied evidence already makes password reset failures the blocking user-harm hinge.
Next edit: Require A2 to suppress speculative feature upside when current user harm is quantified and unresolved.
