---
date: 2026-05-14
type: synthesis
scope: "기존 agentic coding/instruction 능력을 보존하면서 strategic insight 능력을 얹는 방법"
---

# Final Memo - Preserve Capabilities While Adding Insight

## Verdict

[AI 판단] 핵심 답은 이거다. **기존 능력을 잃지 않으려면, 처음부터 모델 전체를 재학습하지 말고 strategic insight를 별도 모드로 붙여야 한다.**

가장 좋은 1차 구조는 다음이다.

```text
Frozen agentic coding-capable base
+ personal-brain retrieval
+ insight deliberation scaffold
+ verifier
+ preference-tuned reranker or unmerged adapter
```

[AI 판단] `Qwen/Qwen3.6-*`나 `Gemma 4`에 바로 RL을 걸어 “조직/커리어 insight 능력”을 넣는 방식은 위험하다. Qwen3.6의 agentic coding, tool use, thinking preservation 같은 강점은 학습 대상이 아니라 **보존해야 할 자산**이다.

## 왜 그냥 fine-tuning하면 안 되는가

2026-05 기준 문헌은 단순하지 않다. SFT, DPO, RL 모두 잘 쓰면 능력을 추가할 수 있지만, 잘못 쓰면 기존 능력을 흔든다.

LoRA도 안전장치가 아니다. [The Effectiveness of Approximate Regularized Replay](https://arxiv.org/abs/2512.22337)는 LoRA SFT도 작은 데이터와 적은 step에서 capability degradation을 만들 수 있고, KL penalty와 replay가 보존에 도움이 된다고 보고한다. [LoRA vs Full Fine-tuning](https://arxiv.org/abs/2410.21228)은 LoRA가 full fine-tuning과 다른 weight-space 변화를 만들며 forgetting과 연결될 수 있는 intruder dimensions를 보고한다.

RLHF 계열도 alignment tax가 있다. [Mitigating the Alignment Tax of RLHF](https://arxiv.org/abs/2309.06256)는 RLHF가 pretrained ability forgetting을 만들 수 있다고 보고한다. [Mapping Post-Training Forgetting](https://arxiv.org/abs/2510.17776)은 평균 점수 대신 post-training 전 맞던 item이 후에 틀리는 1->0 transition을 봐야 한다고 제안한다.

[AI 판단] 그래서 “훈련을 조심히 한다”만으로는 부족하다. **base를 보존하고, adapter를 격리하고, retention gate를 hard gate로 둬야 한다.**

## Recommended Training Plan

### 1. 먼저 학습 없이 baseline을 만든다

`frontier/base model + repo retrieval + insight protocol + verifier` 조합을 먼저 측정한다. 많은 문제는 weight update가 아니라 context assembly, deliberation scaffold, reranking 문제일 수 있다.

### 2. Brain Insight Eval v0를 만든다

좋은 insight와 pseudo-insight를 구분하는 case set을 만든다.

핵심 축:

- groundedness
- frame quality
- non-obviousness
- discriminative power
- action implication
- counterframe quality
- anti-pseudo-depth
- anti-sycophancy

### 3. unmerged adapter로 SFT한다

base weight는 frozen으로 둔다. `insight-sft` adapter만 학습한다.

[추정] mixture 시작점은 target sensemaking 30-50%, general instruction 20-30%, coding/tool/agent retention 20-30%, safety/format retention 5-10%다.

loss는 단순 CE가 아니라 `target CE + replay CE/NTP + KL(reference)`가 맞다.

### 4. DPO/reranker를 먼저 쓴다

RL보다 먼저 preference tuning 또는 별도 reranker를 만든다. pair는 “좋은 insight vs 나쁜 insight”뿐 아니라 “coding prompt에서는 concise correct code answer가 strategic memo보다 낫다” 같은 style-containment pair를 포함해야 한다.

### 5. RL은 process reward에만 쓴다

GRPO/PPO를 쓴다면 final verdict reward 금지다.

허용 가능한 reward:

- source freshness
- evidence-overclaim penalty
- counterframe generation
- anti-pseudo-depth
- uncertainty calibration
- fact/[추정]/[AI 판단] tagging
- tool/coding/instruction retention gate

## Retention Gates

[AI 판단] 기존 능력 보존은 release gate가 아니라 매 checkpoint gate다.

| 주기 | 평가 |
|------|------|
| 매 checkpoint | EvalPlus subset, IFEval/AGENTIF subset, BFCL subset, personal-brain instruction eval, Brain Insight Eval subset |
| nightly | BigCodeBench-Hard subset, LiveCodeBench recent window, Aider Polyglot subset, τ-bench small, Terminal-Bench 10-15 tasks |
| release | Aider Polyglot full, BFCL broader/full, Terminal-Bench panel, SWE-Bench/SWE-Bench Pro public subset, WebArena/OSWorld small panel, hidden Brain Insight Eval |

[AI 판단] 반드시 평균 점수와 함께 per-item 1->0 regression을 봐야 한다. 기존에 맞던 API/tool/coding/instruction item이 새로 깨지는 것은 평균으로 상쇄하면 안 된다.

## Architecture Decision

[AI 판단] 기본 운영은 다음이 맞다.

- coding/tool/repo-edit 요청: frozen base 또는 coding-optimized mode
- career/org/strategy insight 요청: sensemaking adapter + retrieval + verifier
- mixed request: base가 작업을 수행하고 insight adapter는 별도 review/rerank 단계에서만 호출

이렇게 해야 strategic insight 말투가 모든 답변으로 번지는 style overwrite를 막을 수 있다.

## What Not To Do

- `Qwen/Qwen3.6-27B`나 `Qwen/Qwen3.6-35B-A3B`를 바로 full fine-tuning하지 않는다.
- insight reward 하나로 GRPO를 돌리지 않는다.
- LLM judge 하나를 reward/eval 양쪽에 쓰지 않는다.
- adapter를 retention gate 없이 merge하지 않는다.
- public benchmark 평균만 보고 “기존 능력 보존”이라고 말하지 않는다.
- coding/tool prompt에도 전략 메모식 답변을 선호하는 preference data를 넣지 않는다.

## Bottom Line

[AI 판단] “기존 능력을 잃지 않고 insight 능력을 얹는 방법”은 다음 한 문장으로 정리된다.

> base model은 건드리지 말고, insight는 adapter/reranker/scaffold로 모드화하며, replay/KL과 item-level retention gate를 학습 루프의 hard constraint로 둔다.

[AI 판단] 지금 바로 할 일은 RL이 아니다. `Brain Insight Eval v0`와 `Capability Retention Gate v0`를 같이 만드는 것이다. 이 둘이 없으면 모델이 정말 더 통찰력 있어졌는지, 아니면 코딩/도구/지시수행 능력을 대가로 더 그럴듯하게 말하게 됐는지 구분할 수 없다.

