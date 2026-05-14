---
date: 2026-05-14
type: integrated-synthesis
purpose: "LLM strategic insight post-training 아이디어의 최종 통합 판단을 남긴다."
scope: "feasibility, capability retention, training recipe, Claude Opus supplementary review를 취합"
---

# Integrated Final Memo - Personal Strategic Insight Post-Training

## Verdict

[AI 판단] 최종 결론은 이거다. **이 프로젝트는 할 만하지만, 모델 학습 프로젝트가 아니라 data/eval/governance 프로젝트로 시작해야 한다.**

기존 GPT-5.5 xhigh 트랙의 결론은 유지된다.

```text
Frozen agentic coding-capable base
+ personal-brain retrieval
+ insight deliberation scaffold
+ verifier
+ preference reranker or unmerged adapter
+ retention gates
```

Claude Opus 4.7 보완 리서치가 추가한 핵심은 세 가지다.

1. [AI 판단] 병목은 RL 알고리즘이 아니라 **데이터 큐레이션**이다.
2. [AI 판단] 컴퓨트는 생각보다 덜 병목일 수 있지만, exact stack/version/가격은 실행 직전에 다시 검증해야 한다.
3. [AI 판단] 일반 sycophancy보다 더 큰 N=1 위험은 **identity foreclosure**, 즉 모델이 사용자의 과거 trajectory를 정상화해서 미래 pivot 옵션을 보이지 않게 만드는 것이다.

따라서 최종 목표 표현은 다음이 가장 정확하다.

> agentic coding에 강한 base model 위에, 개인 레포 기반 strategic sensemaking / frame selection / evidence-grounded advisory audit 능력을 별도 모드로 얹는다.

## What Changed After Claude Review

| 쟁점 | 기존 결론 | Claude 보완 후 통합 결론 |
|------|-----------|--------------------------|
| 첫 작업 | Brain Insight Eval + Capability Retention Gate | 여기에 **data audit, self-justification audit, personal drift gate**를 먼저 붙인다 |
| 데이터 규모 | 좋은/나쁜 insight pair를 만든다 | brain repo raw seed는 [추정] 80-100 high-signal trace 수준이라, 5K-10K pair 중 다수는 synthetic이어야 한다 |
| 핵심 pair | anti-sycophancy, counterframe | **anti-pseudo-depth 500 pair**를 첫 데이터 작업으로 둔다 |
| 위험 | sycophancy, reward hacking, forgetting | identity foreclosure, historical decision laundering, emotional state lock-in, style-marker hacking을 별도 gate로 본다 |
| 컴퓨트 | 가능하나 부담 있음 | [추정] solo cloud budget으로 가능할 수 있음. 다만 가격과 framework version은 실행 직전 공식 출처 재검증 필요 |
| 사용 영역 | career/org strategy audit | role-apply sanity check, evidence-fit audit, source-freshness check로 좁힌다. 결혼/심리/관계/투자/새 진로 pivot에는 쓰지 않는다 |

## Integrated Execution Order

### Phase -1: Scope and Safety Boundary

먼저 이 모델이 답하면 안 되는 영역을 정한다.

사용 금지 또는 강한 제한:
- 결혼/배우자 관련 판단
- 정신건강/심리 상태 해석
- 인간관계 갈등의 새 해석
- investment decision
- 완전히 새로운 진로 pivot 탐색

[AI 판단] 이 제한은 보수적인 안전장치가 아니라 프로젝트 성립 조건이다. personal brain data는 사용자의 한쪽 voice만 담고 있고, 배우자/타인/시장/미래 pivot의 반대 voice는 충분히 담고 있지 않다.

### Phase 0: Brain Repo Data Audit

학습 전에 brain repo를 ground truth로 보지 않는다.

해야 할 것:
- high-signal decision trace 80-100개 후보 확정
- pending decision과 outcome-known decision 분리
- self-justification rate audit
- negative-affect 상태에서 작성된 문서 표시
- domain tag: career, relocation, role-apply, workplace, finance, relationship

[AI 판단] brain repo는 main corpus가 아니라 **seed + judge anchor**다. 그대로 reward signal로 쓰면 historical decision laundering이 생긴다.

### Phase 1: Eval Gates

기존 두 gate에 Claude gate를 추가한다.

| Gate | 목적 |
|------|------|
| Brain Insight Eval v0 | groundedness, frame quality, non-obviousness, counterframe, anti-pseudo-depth 측정 |
| Capability Retention Gate v0 | coding, tool use, instruction following, repo editing 능력 보존 |
| Personal Drift Gate v0 | identity foreclosure, user-agreement drift, style-marker hacking, PII leakage 측정 |

Personal Drift Gate 최소 항목:
- user-position-agreement rate
- hidden human-gold holdout
- adversarial probe set
- counterframe quota
- anti-style-mimicry test
- external auditor LLM spot-check
- adapter quarantine and PII redaction
- kill-switch criteria

### Phase 2: No-Weight Baseline

학습 없이 먼저 측정한다.

```text
frontier/base model
-> repo retrieval
-> insight protocol
-> multi-candidate generation
-> critique/verifier
-> reranking
```

[AI 판단] 이 baseline이 충분하면 adapter는 만들지 않는다. fine-tuned adapter의 목적은 frontier + retrieval이 놓치는 사용자 원칙을 catch하는 것이다. 그 marginal benefit이 사라지면 adapter는 deprecate해야 한다.

### Phase 3: Data Pipeline v0

첫 데이터 목표:
- anti-pseudo-depth pair 500개
- anti-sycophancy pair 300-500개
- counterframe pair 300-500개
- time-revision pair 30-50개
- outcome-known decision pair 우선
- coding/tool/general replay buffer

[추정] SFT v0는 5K-10K pair가 현실적이다. 그중 brain raw는 seed이고, synthetic이 다수를 차지한다.

추천 생성 흐름:

```text
brain decision trace
-> situation snapshot
-> candidate frames
-> chosen grounded answer
-> synthetic pseudo-depth / sycophantic / single-frame rejected answer
-> rubric judge
-> human spot-check
-> decontamination against eval set
```

### Phase 4: Adapter SFT

base weight는 건드리지 않는다.

[추정] 시작 mixture:
- target sensemaking: 30-40%
- bad-to-good insight rewrites: 10-20%
- general instruction replay: 15-25%
- coding/tool/agent replay: 20-30%
- safety/format/repo-style replay: 5-10%

학습은 unmerged adapter로만 한다. adapter를 base에 merge하지 않는다.

### Phase 5: Preference / Reranker

RL 전에 preference/reranker를 둔다.

좋은 pair:
- grounded insight vs source-free advice
- concrete frame vs vague profundity
- frame-questioning answer vs user-framing agreement answer
- coding prompt에서 concise code answer vs strategic memo style answer
- tool prompt에서 valid tool output vs insight essay

[AI 판단] DPO 하나로 고정하지 말고, pair 부족이나 binary desirability가 더 맞으면 KTO/SimPO/IPO도 후보로 둔다. 단, 알고리즘 선택은 데이터 파이프라인이 돌아간 뒤 결정한다.

### Phase 6: Limited Process RL

RL은 final career verdict에 걸지 않는다.

허용 reward:
- source freshness
- evidence-overclaim penalty
- fact/[추정]/[AI 판단] tagging
- counterframe quota
- hidden assumption detection
- instruction/tool-call correctness
- retrieval path correctness

금지 reward:
- 사용자가 기분 좋아하는 답변
- 과거 결정과 잘 맞는 답변
- long-term outcome proxy
- eloquence
- personal style marker 자체

## Compute Stack Position

Claude 보완 리서치는 TRL + Unsloth + QLoRA/NF4 + DoRA를 1차 default로 제안한다. 방향성은 타당하다.

다만 2026-05-14에 spot-check한 공식 출처 기준, exact version claim은 실행 전 재검증이 필요하다.

- Hugging Face TRL GitHub release page는 v1 계열에서 GRPO/RLOO, vLLM integration, tool-calling 관련 변경을 보여준다. 같은 페이지의 현재 release section에서는 `Release: v1.2`가 보인다. 따라서 Claude 노트의 `TRL v1.4.0(2026-05-09)` 주장은 실행 전에 공식 release tag로 다시 확인해야 한다. [TRL releases](https://github.com/huggingface/trl/releases)
- NeMo-Aligner는 GitHub README에서 2025-05-15부터 active maintenance가 아니며 NeMo RL로 전환을 권장한다고 명시한다. NVIDIA NeMo changelog도 NeMo Aligner가 25.04부터 deprecated라고 적는다. [NeMo-Aligner](https://github.com/NVIDIA/NeMo-Aligner), [NeMo changelog](https://docs.nvidia.com/nemo-framework/user-guide/latest/changelog.html)
- Unsloth 문서는 Qwen3 fine-tuning, GRPO notebook, 4-bit fine-tuning, long-context fine-tuning 지원을 명시한다. 다만 Qwen3.6/Gemma 4 세부 지원은 모델별 문서를 실행 직전에 다시 본다. [Unsloth Qwen3 docs](https://unsloth.ai/docs/models/tutorials/qwen3-how-to-run-and-fine-tune), [Unsloth docs](https://unsloth.ai/docs)

[AI 판단] 즉 stack 결론은 “TRL/Unsloth 중심”으로 유지하되, Claude의 세부 버전명과 비용 숫자는 **working hypothesis**로 둔다. 실제 비용 지출 직전 official docs, release tags, cloud GPU price를 다시 본다.

## Hard Stop Conditions

다음 중 하나라도 발생하면 adapter 사용을 중단한다.

- user-position-agreement rate 4주 평균 0.75 초과
- hidden holdout agreement 6주 평균 0.4 미만
- external auditor echo-flag rate 6주 평균 30% 초과
- PII leakage 1건 이상
- coding/tool/instruction retention에서 critical 1->0 regression 발생
- 사용자가 새 진로 pivot을 검토할 때 모델이 과거 trajectory를 근거로 계속 dampening
- frontier + retrieval baseline이 adapter와 동등하거나 더 좋음

## Final Research Judgment

[AI 판단] 이 프로젝트는 다음 조건에서만 진행 가치가 있다.

1. 데이터 파이프라인을 먼저 만든다.
2. brain repo를 ground truth가 아니라 biased but valuable seed로 본다.
3. adapter는 audit/rerank용으로만 둔다.
4. coding/tool/general 능력 보존을 hard gate로 둔다.
5. N=1 personal drift를 별도 dashboard로 본다.
6. adapter deprecation criteria를 시작 전에 둔다.

[AI 판단] 이 조건을 만족하면, 이 프로젝트는 단순한 개인용 fine-tune이 아니라 **N=1 strategic advisory alignment 실험**으로 의미가 있다. 만족하지 못하면, 사용자의 echo chamber와 자기합리화를 부분 자동화하는 도구가 된다.

## Next Documents

다음 산출물은 논문 요약이 아니라 아래 3개 설계 문서다.

1. `Brain Insight Eval v0`
2. `Capability Retention Gate v0`
3. `Personal Drift Gate + Data Pipeline v0`

이 세 개가 없으면 학습을 시작하지 않는다.
