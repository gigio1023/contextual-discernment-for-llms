# Project training policy

The required evaluations in `AGENTS.md` cover judgment, capability retention, and personal drift and data handling. Read the active restrictions in `docs/research/current-research-state-v0.json` before deciding whether to proceed.

- **Research.** Link the residual episode failures, matched baseline and completed gate runs. Check that the proposed intervention targets those failures and that the current branch permits it. Missing evidence leaves the proposal under review. A requested scaffold may use toy or public data with weight updates disabled.
- **Training.** Confirm the requested method and scope before updating weights. Keep adapters separate. Full fine-tuning of the base model and merging adapters are outside the default scope. Exclude pending decisions as ground truth, direct rewards for final personal verdicts and investment data from general judgment training.
- **Cost.** A paid job requires explicit approval for the hardware, time and spending limits. Include retries and checkpoint storage in the estimate. Stop before the first limit. A higher estimate or a different provider requires renewed approval for the change.
- **Transfer.** Obtain explicit approval for the destination and exact files before external uploads. Checkpoint sync and experiment tracking can transfer data automatically. Disable them unless covered. Use a separate release review. Keep private records, private adapters, evaluation answers, checkpoints, sensitive prompts and logs off the Hub. Private data use or transfer requires separate explicit authorization and must still satisfy repository policy.

Keep credentials, private data, checkpoints, weights, adapters, optimizer states and raw logs out of Git. Record the decision and supporting run IDs without exposing private inputs.
