# Training configuration checks

Use the [TRL documentation](https://huggingface.co/docs/trl/en/index) and [trl-training](https://github.com/huggingface/skills/blob/main/skills/trl-training/SKILL.md) for the chosen method. Check the installed versions before adopting an example. For a remote job, verify the current [HF Jobs](https://huggingface.co/docs/hub/jobs-overview) runtime and pricing before estimating costs.

- Pin the model, tokenizer, dataset revisions and library versions. Check license, access, chat template, context length, quantization and hardware support.
- Inspect the rows after formatting. For SFT check which tokens receive loss. For preference pairs compare the prompts and check the chosen and rejected responses. For reward-based training inspect the reward inputs and a counterexample. Keep related examples on the same side of the train and evaluation split.
- Estimate steps and total time from a bounded smoke run when available. Label estimates and include the hardware rate, timeout, spending cap and stop conditions. Avoid silent changes to effective batch size, sample length or backend.
- Choose durable, authorized storage outside the checkout. Set checkpoint frequency and verify recovery of the intended step, optimizer and scheduler state before scaling. If only ephemeral storage exists, flag the risk before launch.
- Treat GGUF conversion as a separate deployment task only when requested. Keep the training checkpoint and its evaluation intact.
