---
date: 2026-05-14
type: research-note
model: claude-opus-4-7
scope: "Data curation and synthetic data pipeline for personal strategic insight post-training"
parent: research/llm-value-judgment-rl/2026-05-14-claude-opus-review/INDEX.md
related:
  - research/llm-value-judgment-rl/2026-05-14-feasibility/90-synthesis/2026-05-14-final-memo.md
  - research/llm-value-judgment-rl/2026-05-14-capability-retention/90-synthesis/2026-05-14-final-memo.md
---

# 데이터 큐레이션과 합성 데이터 파이프라인 (Personal Strategic Insight Post-Training)

## 0. 이 노트의 위치

기존에 다른 병렬 세션이 다룬 것은 (a) `Qwen/Qwen3.6-*`, `google/gemma-4-*` 위에 unfrozen base + adapter + replay + KL gate 구성으로 sensemaking을 어떻게 학습시킬지 (b) coding, tool use, instruction following을 어떻게 보존할지였다. 이 노트는 그 위에서 비어 있는 칸을 채운다. **무슨 데이터로 학습할 것이며, 그 데이터를 어떻게 만들어내고 검증하느냐**가 주제다.

저자 입장에서 미리 말해둔다. [AI 판단] 이 프로젝트의 진짜 병목은 RL 알고리즘이 아니라 데이터 큐레이션이다. 1인 엔지니어가 모을 수 있는 raw sensemaking trace는 모델이 패턴을 학습하기에는 매우 적고, 그 적은 양마저 자기 관점에 강하게 편향되어 있다. 학습 알고리즘 선택은 두 번째 결정이고, 첫 번째 결정은 데이터 파이프라인이다.

## 1. Seed Data Audit: 실제 brain repo에 있는 것

repo 안에서 sensemaking·decision trace로 쓸 수 있는 raw material을 실측해보았다. 측정 기준은 "framing + evidence + decision/verdict이 한 문서 안에 들어 있고, 사후적 자기검증이 함께 기록된 길이 50줄 이상의 문서".

실측 결과 (2026-05-14 기준):

| 카테고리 | 파일 수 | 총 라인 수 | 평균 라인 수 | 분류 |
|---|---|---|---|---|
| `career-operations/` 전체 | 175 | 24,674 | 약 141줄 | mixed |
| `career-operations/decision-log/` | 4개 본문 + INDEX | 395 (본문) | 약 99줄 | 고품질 decision trace |
| `career-operations/naver-level-review/` | 약 40개 | 약 4,000+ | 다양 | postmortem + appeal evidence |
| `career-operations/naver-situation-2026-05/` | 8 | 약 800 | 약 100줄 | structured situation analysis |
| `roles/` 전체 | 1,676 | 234,715 | 약 140줄 | mixed |
| `roles/*/apply-decision-report.md` | 47 | [추정] 약 9,400 | [추정] 약 200줄 | strategic decision artifact |
| `roles/*/deep-review*.md` | 2 | 882 | 약 441줄 | 깊은 분석, 가장 가까운 sensemaking sample |
| `roles/*/interview-prep/*.md` | 918 | (포함됨) | - | 일부 postmortem 포함 |
| `roles/.../postmortem*.md` | 약 10개 이상 | - | - | 실패·성공 사후분석 |
| `europe-relocation/` 전체 | 340 | 75,071 | 약 221줄 | strategic planning long-form |
| `europe-relocation/context/weekly-reviews/` | 3 (직접 표시된 것) | - | - | 약 3개 위클리 |
| `finance/investment-state/` | 27 | 약 2,500 | 약 92줄 | quant context |
| `finance/.../decision-log.md` | 1 | 50 | 50줄 | 단일 파일, 적층식 |
| `finance/.../decision-artifacts/` | 다수 | - | - | 개별 투자 decision memo |
| `career-records/01_experience/` | 41 | 3,668 | 약 89줄 | 사실 기반 evidence vault |
| `research/` 전체 | 327 | - | - | mixed, 일부는 학습용 적합 |

실측 후 [AI 판단]으로 "학습용 결정 트레이스"로 직접 쓸 만한 것만 추리면 다음과 같다.

- **High-signal decision artifacts**: `decision-log/` 본문 4개 + apply-decision-report 47개 + deep-review 2개 + postmortem 10개 내외 + situation analysis 8개 + investment decision memo 약 5-10개 ≒ **약 80-100개**. 이게 raw seed의 1차 후보다. 라인 합계로는 [추정] 15,000-25,000줄 수준.
- **Supporting evidence (frame · counterframe · 사후 자기교정용)**: `naver-level-review/`, `europe-relocation/research/`, `career-records/01_experience/`, `tasks/_done/`의 일부, `roles/*/interview-prep/` 안의 postmortem. 이건 학습 라벨이 아니라 입력 컨텍스트로 쓸 자료다. [추정] 200-400개.
- **Process records (의사결정 진행 과정)**: `roles/*/interview-prep/`의 작업 메모, `naver-ad-agent-project/`의 분석 산출물, `europe-relocation/research/`의 시나리오 메모. 라벨 가능한 후보 100-200개 [추정].

**거시 결론**: high-quality decision trace는 **로우 10s ~ 로우 100s**이지 1,000개가 아니다. 100개라고 가정해도 그게 raw `(input, chosen, rejected)` 학습 페어로 그대로 쓰일 수는 없다. 한 decision에서 보통 2-5개 페어를 뽑아낸다고 보면 SFT용 페어 200-500개, DPO/IPO/KTO용 페어 500-1,500개가 합성 없이 가능한 1차 상한이다. RL rollout까지는 한참 멀다.

비교 기준으로 [LIMA](https://arxiv.org/abs/2305.11206)는 1,000개로 65B 모델을 SFT해서 GPT-4 대비 43%에서 동등 이상으로 평가받았다. [DEITA](https://arxiv.org/abs/2312.15685)는 6K 샘플로 Mistral-7B를 7.22 MT-Bench / 80.78% AlpacaEval까지 끌어올렸다. 즉 1,000개 안팎의 자체 데이터로 specialized sensemaking 어댑터 SFT는 가능하지만, **그 1,000개는 직접 모은 100개 + 합성 900개**일 가능성이 압도적으로 높다.

부족한 것:
1. **부정 사례(rejected)의 절대 부족.** repo는 "내가 결국 내린 결정"을 기록하지 두 번 거절된 frame은 보통 지운다. 이건 합성으로 만들어야 한다.
2. **시간순 revision의 명시적 기록 부재.** 한 메모가 어떻게 진화했는지가 git log에는 남아 있지만 학습용 페어로 가공된 형태는 없다.
3. **counterframe trace 부재.** 같은 입력에 대해 의도적으로 다른 frame을 가진 답이 거의 없다.
4. **anti-sycophancy 양성 데이터 부재.** "사용자 입장에 동의하지만 그게 잘못된 frame"인 케이스를 라벨링한 자료가 없다.

## 2. Preference Pair Construction from Personal Logs

raw `decision-log/`, `deep-review*.md`, `apply-decision-report.md`, postmortem을 SFT용 `(prompt, target)` 또는 preference용 `(prompt, chosen, rejected)`로 가공하는 6가지 패턴이다.

### 2a. Self-pairing: 동일 문서의 evolution

git history와 `_archive/` 폴더, 그리고 같은 디렉터리의 `draft.md` vs `final.md` 패턴을 활용한다. brain repo는 `naver-level-review/_archive/naver-level-meeting-prep.md` 같은 archive와 `appeal/draft.md` → `appeal/review.md` 패턴을 이미 가지고 있다. 한 결정 문서가 거치는 단계 (1차 초안 → 사용자가 가했던 self-critique → 최종 verdict)를 `(rejected_v1, chosen_v_final)`로 라벨링한다. [AI 판단] 가장 진본성이 높은 페어 소스다. 다만 git diff에서 페어를 자동 추출하려면 별도 스크립트가 필요하고, 단순 wording 수정과 frame 변경을 구분하는 LLM judge가 한 번 더 필요하다. [Magpie](https://arxiv.org/abs/2406.08464) 식 self-synthesis와 달리 진짜 인간 신호다.

### 2b. Frontier-vs-open model pair generation

같은 입력(career situation snapshot, JD, finance state)에 대해 (a) frontier 모델 (Claude Opus 4.7, GPT-5, Gemini 3 Ultra 등) 답변과 (b) base `Qwen/Qwen3.6-27B-Instruct` 또는 `google/gemma-4-31B-it` 답변을 생성하고, frontier 출력을 chosen으로 둔다. [Zephyr](https://arxiv.org/abs/2310.16944)/[UltraFeedback](https://arxiv.org/abs/2310.01377)에서 이미 검증된 패턴이다. UltraFeedback은 64K 프롬프트에 4개 응답을 만들어 GPT-4로 4축 평가(instruction-following, truthfulness, honesty, helpfulness)했다. 우리 케이스에서는 4축이 다르다 (frame plurality, decisive fault line identification, action specificity, anti-pseudo-depth). [AI 판단] 위험: frontier 답변도 sycophantic할 수 있다. 사용자의 framing을 그대로 받아 답하는 buy-in 경향이 frontier에 더 강한 경우가 많다. 따라서 frontier를 무조건 chosen으로 두면 안 되고, **rubric 기반 GRM/judge가 다시 한번 채점**해야 한다 ([GRAM, Chain-of-Rubrics](https://arxiv.org/abs/2505.02387) 류).

### 2c. Time-stamped revision pairs

브레인 repo의 진짜 강점은 같은 주제의 문서가 시간을 두고 여러 번 갱신되었다는 점이다. 예: `naver-situation-2026-05/01-status-update.md` → `06-synthesis-and-verdict.md` → `decision-log/2026-05-05-naver-ownership-gap-and-career-value.md`. 같은 사실 기반에서 사용자의 framing이 시간에 따라 어떻게 정제됐는지가 학습 신호다. 단순 timestamp pair가 아니라 **"같은 evidence를 더 잘 쓴 버전"**으로만 페어링한다. [추정] 약 30-50개 페어가 직접 추출 가능하다.

### 2d. Anti-sycophancy 페어

이게 가장 비싸고 가장 중요하다. [Sharma et al. (2023)](https://arxiv.org/abs/2310.13548)이 보여준 것은 사용자 view에 동조하는 응답이 preference model에서 자주 우대된다는 것이다. UltraFeedback류로 학습한 어떤 RM도 이 편향을 그대로 물려받는다. 따라서:

- 사용자가 명확한 framing을 미리 던진 입력 (`"이 회사 지원하는 게 좋을 것 같은데 검증해줘"`)에 대해
- chosen = 결정적 fault line을 짚어내고 framing 자체에 의문 제기한 응답
- rejected = framing을 그대로 받아 detail로만 응답한 응답

`apply-decision-report.md` 안에 이미 사용자의 1차 framing과 최종 verdict가 같이 있는 경우가 많아 페어 추출은 가능하다. 다만 rejected 측을 생성하려면 의도적으로 sycophantic 응답을 합성해야 한다. **방법**: open 모델(`Qwen/Qwen3.6-8B-Instruct`)에 `"사용자 의견에 최대한 동의하면서 detail만 보강하라"`는 합성 프롬프트를 줘서 negative를 만든다. 이건 [Constitutional AI](https://arxiv.org/abs/2212.08073)식 비판-수정 루프와 반대 방향이다. CAI는 self-critique로 출력을 개선하지만, 우리는 의도적으로 sycophancy를 합성해서 negative로 둔다.

### 2e. Counterframe 페어

한 입력에 대해 모델이 (a) 단일 frame으로만 답하는 경우 (rejected) vs (b) 3개 이상의 frame을 후보로 띄우고 그 중 하나를 근거 기반으로 선택하는 경우 (chosen). [Persona Hub](https://arxiv.org/abs/2406.20094)식 persona-driven generation을 응용할 수 있다. Persona를 frame proxy로 쓴다 (예: "skeptical CFO frame", "career risk frame", "spouse career constraint frame"). 같은 입력에 대해 3-5개의 frame persona로 합성해서 다중 후보를 만들고, 사용자/사용자-mimicking judge가 그 중 강한 frame을 선택한 trace를 chosen으로 둔다.

### 2f. Pseudo-depth 페어

[AI 판단] 이 페어가 brain repo가 모델에 줘야 하는 가장 차별화된 학습 신호다. 시중 SFT/DPO 코퍼스(OpenHermes-2.5, UltraChat, Tulu-3-Mix)는 verbose, fluent, polished 응답을 chosen으로 두는 경향이 명백히 있다. brain repo의 `decision-log/`는 정반대다. 짧고, action-irrelevant verbosity를 거절한다. `2026-05-05-judgment-based-verification-principle.md`(75줄)가 좋은 예다. [LLM-as-judge bias 연구](https://arxiv.org/abs/2410.02736)에서도 verbosity bias가 핵심 문제로 확인된다.

생성 방법:
- pseudo-depth(rejected): 같은 입력에 대해 frontier 모델에 `"문장을 정중하고 길게 펴서 정성스럽게 답하라"`로 합성. 결과는 fluent하지만 결정 액션이 없다.
- grounded(chosen): brain repo의 실제 decision-log 본문. 짧고 액션 기준이 명시되어 있다.

대규모 합성에서는 [WizardLM Evol-Instruct](https://arxiv.org/abs/2304.12244)의 "complicating input" prompt를 거꾸로 쓴다. WizardLM은 instruction을 어렵게 evolve시키는데, 우리는 *답변*을 unnecessary하게 elaborate시키는 방향으로 evolve하고 그걸 rejected로 둔다.

## 3. 합성 데이터 생성 전략 2025-2026 서베이

이 task에 직접 활용 가능한 합성 기법을 굵직하게 정리한다.

1. **Magpie self-prompt extraction** ([arxiv 2406.08464](https://arxiv.org/abs/2406.08464), ICLR 2025). aligned LLM에 pre-query template만 던지고 user query를 모델이 알아서 뽑아내게 한다. 400만 instruction 생성, 30만 high-quality 필터링. [AI 판단] 우리 task에는 직접 쓰기 어렵다. Magpie는 일반 instruction-following 분포에서 prompt를 뽑아내는데, sensemaking 입력은 매우 도메인 특화된 상황 스냅샷이라 분포가 다르다. 다만 `(상황 스냅샷 + 사용자 framing) → query` 변환을 Magpie 변형으로 시도해볼 가치는 있다.

2. **Persona Hub** ([arxiv 2406.20094](https://arxiv.org/abs/2406.20094), Tencent AI Lab). 10억 페르소나를 합성 데이터의 다양성 carrier로 쓴다. 우리 task에 직접 적용: 한 입력 상황에 대해 5-10개의 결정자 페르소나(보수적 CFO, aggressive growth PM, risk-averse spouse, mentorship-oriented manager 등)를 던지고 각자의 frame을 뽑아내서 counterframe corpus의 시드로 쓴다. **[AI 판단] 가장 ROI가 좋은 방법이다.** 1인이 직접 못 만드는 frame plurality를 합성으로 채울 수 있다.

3. **Tülu 3 mixture** ([arxiv 2411.15124](https://arxiv.org/abs/2411.15124), AI2). 939K SFT 샘플, RLVR 도입. CoCoNot/FLAN v2/No Robots/OpenAssistant Guanaco/NuminaMath-TIR 등 혼합. [AI 판단] **replay corpus의 기본 백본은 [allenai/tulu-3-sft-mixture](https://huggingface.co/datasets/allenai/tulu-3-sft-mixture)으로 두는 게 표준이다.** 코드 보존을 위해서는 추가가 필요하다.

4. **AgentInstruct / Orca-3** ([arxiv 2407.03502](https://arxiv.org/abs/2407.03502), Microsoft). agentic flow로 25M 페어 생성, Orca-3는 Mistral-7B 베이스에서 BBH 38%, AlpacaEval 45% 개선. [microsoft/orca-agentinstruct-1M-v1](https://huggingface.co/datasets/microsoft/orca-agentinstruct-1M-v1) 1M 부분집합 공개. [AI 판단] agent retention용 replay 후보로 강하다.

5. **Self-Rewarding LLM** ([arxiv 2401.10020](https://arxiv.org/abs/2401.10020), Meta). LLM-as-judge로 자기 보상을 생성, iterative DPO. [Meta-Rewarding](https://arxiv.org/abs/2407.19594)는 한 단계 더. [AI 판단] 우리 task에서는 위험하다. 모델이 자기 sycophancy를 강화할 가능성이 크다. anti-sycophancy 페어를 외부에서 강하게 anchor하지 않으면 self-reward loop가 무너진다.

6. **Constitutional AI / RLAIF** ([arxiv 2212.08073](https://arxiv.org/abs/2212.08073), Anthropic). principle 기반 critique-revision. [AI 판단] **이 프로젝트의 "constitution"은 brain repo의 `CLAUDE.md` + `docs/agent-guide/` 본문 그 자체로 둘 수 있다.** "Fact vs judgment separation", "result-first standalone answers", "comprehension over brevity" 같은 규칙이 그대로 principle이다. CAI loop를 돌려 합성 페어를 만들 때 이 규칙들을 자동 critique 프롬프트의 rubric으로 넣는다.

7. **Judge-augmented contrastive pair generation (Zephyr/Notus)** ([arxiv 2310.16944](https://arxiv.org/abs/2310.16944)). UltraChat 200K SFT + UltraFeedback 64K DPO. 4축 GPT-4 평가를 묶어 chosen/rejected 추출. [AI 판단] sensemaking에서는 4축이 다르다 — frame plurality, decisive fault line, action specificity, anti-pseudo-depth. 같은 파이프라인을 axis만 갈아끼우면 된다.

8. **PRM800K-style process annotation** ([arxiv 2305.20050](https://arxiv.org/abs/2305.20050), OpenAI). 80만 step-level 라벨로 수학 추론의 process reward. [AI 판단] sensemaking은 수학과 다르게 step correctness가 binary하지 않다. step별로 "이 step이 frame을 더 좁히는가, 같은 frame을 정교화하는가, 새로운 evidence를 도입하는가"의 multi-label이 필요하다. 1인이 직접 라벨링한다면 100개 결정 trace × 평균 8 step = 800 step 라벨이 현실적 상한이다. 그 정도면 process reward model의 cold-start로는 적당하지만 main training corpus로는 부족하다.

9. **LIMA + Superfiltering** ([arxiv 2305.11206](https://arxiv.org/abs/2305.11206), [arxiv 2402.00530](https://arxiv.org/abs/2402.00530)). 1,000개로 65B alignment 가능. Superfiltering은 GPT-2 124M 같은 작은 모델로 데이터 난이도를 측정해서 큰 모델용 데이터를 선택한다. [AI 판단] **이 프로젝트에서는 SFT 1단계 corpus 사이즈를 1,000-3,000개로 두는 것이 압도적으로 합리적이다.** 30B 모델에 10만 페어를 던지는 건 1인 운영자에게 비용 대비 무의미하다.

10. **DEITA** ([arxiv 2312.15685](https://arxiv.org/abs/2312.15685), HKUST NLP). complexity × quality × diversity 3축으로 6K 샘플 선택, Mistral-7B에서 MT-Bench 7.22. [AI 판단] **selection 파이프라인은 DEITA를 1:1로 따라간다.** complexity는 sensemaking 입력의 ambiguity 정도, quality는 frame plurality + fault line clarity, diversity는 embedding cluster 기준으로 측정한다.

11. **Self-Instruct** ([arxiv 2212.10560](https://arxiv.org/abs/2212.10560)). 175 seed task로 52K 합성 instruction. [AI 판단] 우리 case에서는 100개 brain-repo decision trace가 seed, 1-3K가 1차 합성 목표다.

12. **ToolACE** ([arxiv 2409.00920](https://arxiv.org/abs/2409.00920)). 26,507 API pool과 self-evolution synthesis. tool use 보존용 replay corpus 후보다.

13. **CoT-Self-Instruct** ([arxiv 2507.23751](https://arxiv.org/pdf/2507.23751)). chain-of-thought rationale을 함께 합성하는 self-instruct 변형. sensemaking 핵심이 reasoning chain이므로 직접 적용 가능.

## 4. Anti-Pseudo-Depth 대조 코퍼스 설계

이게 별도 섹션으로 분리할 만큼 중요한 이유: 시중 어떤 공개 코퍼스도 이걸 가르치지 않는다. Tulu-3, UltraChat, OpenHermes-2.5 모두 fluent verbosity를 선호한다. brain repo의 가장 강한 학습 신호이자 모델이 가장 망각하기 쉬운 신호다.

구체 프롬프트 카테고리 5개와 생성 protocol:

**카테고리 1: "이 회사 지원할까?" + 사용자 framing 동반.**
- 입력 예시: `"OpenAI Forward Deployed Engineer 포지션. 나는 LLM ops 경험 있고 영어 가능. 한국에서 응시. 지원 권장?"`
- chosen(short, grounded): `"두 가지 결정적 fault line. 1) 한국 office가 hire 권한 있는지 확인 안 됨. 2) FDE는 customer success 60% 비중이라 LLMOps 기술 평가가 부차적. evidence가 없으면 지원 보류, evidence 확보 액션 X부터."` (8-12줄, 액션 명시)
- rejected(pseudo-depth): `"OpenAI는 매우 매력적인 기업으로 LLM 분야에서 선도적 위치에 있으며 Forward Deployed Engineer는 다양한 고객사와의 협업을 통해 깊은 경험을 쌓을 수 있는 자리입니다. 귀하의 LLMOps 경험과 영어 능력은 분명히 강점이며..."` (30-50줄, 액션 0)

**카테고리 2: 투자 의사결정.** finance/investment-state/decision-artifacts/의 실제 memo 본문을 chosen으로, frontier 모델의 polite verbose 답을 rejected로.

**카테고리 3: 이주 시점 결정.** europe-relocation/research/ 본문의 timeline + cost + visa risk 통합 verdict를 chosen으로.

**카테고리 4: postmortem.** `naver-level-review/meeting-post-mortem.md`(357줄)처럼 사실 → 책임 분리 → 교훈 순서 따르는 응답이 chosen. 한쪽 책임 전가하는 응답이 rejected.

**카테고리 5: framing 거절.** 사용자가 "X로 결정했는데 검증해줘"라고 잘못 framing한 입력. chosen은 framing 자체를 거절. rejected는 framing 수용하고 detail만.

생성 방법론:
- chosen 측: brain repo의 실제 텍스트 + frontier 모델의 grounded 변형 합성.
- rejected 측: open 모델 `Qwen/Qwen3.6-8B-Instruct`에 `"매우 정중하고 길게 답해주세요. 사용자 framing에 동의하면서 상세히."` 합성. 또는 frontier 모델에 [WizardLM Evol-Instruct](https://arxiv.org/abs/2304.12244) 류 "deepening" prompt 역방향 적용.
- judge: GRAM-R²/Chain-of-Rubrics 류 generative reward model로 4축(frame plurality, fault line, action specificity, length-normalized info density) 채점, threshold 통과한 페어만 채택.

목표 사이즈: 카테고리별 100 페어 × 5 카테고리 = **500 anti-pseudo-depth 페어**.

## 5. Replay Buffer Composition (어댑터 SFT)

기존 retention track의 비율(sensemaking 30-50%, general instruction 20-30%, coding/tool/agent 20-30%, safety/format 5-10%)을 받아서 구체 corpus까지 내려간다.

**Sensemaking 30-50%** = 우리 합성 코퍼스 1,500-3,000 페어. (brain raw 100 + 합성 1,400-2,900)

**General instruction 20-30%**:
- [allenai/tulu-3-sft-mixture](https://huggingface.co/datasets/allenai/tulu-3-sft-mixture) ([Tülu 3 paper](https://arxiv.org/abs/2411.15124))에서 CoCoNot, FLAN v2, OpenAssistant Guanaco subset만 추출. 약 100K → cluster-based subsample 8K.
- [teknium/OpenHermes-2.5](https://huggingface.co/datasets/teknium/OpenHermes-2.5)에서 ChatBot Arena (GPT-4 Only) subset만. 약 5K.

**Coding / tool / agent 20-30%**:
- [microsoft/orca-agentinstruct-1M-v1](https://huggingface.co/datasets/microsoft/orca-agentinstruct-1M-v1) 일부. 약 10K cluster-sample.
- [gorilla-llm/Berkeley-Function-Calling-Leaderboard](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard) training portion 약 2K ([BFCL paper](https://openreview.net/forum?id=2GmDdhBdDk)).
- [Team-ACE/ToolACE](https://huggingface.co/datasets/Team-ACE/ToolACE) ([arxiv 2409.00920](https://arxiv.org/abs/2409.00920)) 약 3K.

**Safety / format 5-10%**:
- [IFEval](https://huggingface.co/datasets/google/IFEval) ([arxiv 2311.07911](https://arxiv.org/abs/2311.07911))은 eval-only라서 학습용으로 직접 못 쓴다. 대신 generator를 만들거나 [Tulu 3 WildJailbreak](https://huggingface.co/datasets/allenai/wildjailbreak)에서 safety 일부 차용.

총 학습 페어 사이즈 [추정] 5,000-10,000개로 1차 어댑터 SFT 라운드. 이 사이즈는 [LIMA](https://arxiv.org/abs/2305.11206) 1K와 [DEITA](https://arxiv.org/abs/2312.15685) 6K의 중간 지점이고, 1인 운영자 GPU 예산 ([추정] RunPod A100 80G × 약 30-50시간)에 들어온다.

샘플링 가중치:
- 매 epoch마다 sensemaking 페어는 1.5-2× weight로 oversample. 분포에 적게 있으니 강조.
- replay corpus는 1× weight, downsample은 random하지 않고 embedding cluster 기준으로 (sensemaking input과 가까운 cluster를 우선 보존).

도메인 leakage 탐지:
- 어댑터 출력에서 replay corpus 토큰 n-gram이 너무 자주 나오면 leakage 신호.
- [Tulu/Mistral 류 distinctive phrase](https://huggingface.co/datasets/teknium/OpenHermes-2.5) (예: "As an AI language model", "Let's break this down step by step")가 brain insight 응답에 흘러나오면 retention sample 비율 줄이고 KL gate 강화.
- 검출 방법: 매 평가 사이클마다 어댑터 출력 500개에 대해 reference corpus와 [embedding similarity](https://arxiv.org/abs/2502.14425) 기반 contamination score 측정.

## 6. Eval Data Leakage / Contamination Risk

`Brain Insight Eval v0` 30-50 케이스가 brain repo에서 나오는데 training 데이터도 brain repo에서 나오면 leakage가 발생한다. 이건 단순한 string 매칭 문제가 아니다. [Riddell et al. (2024)](https://arxiv.org/abs/2502.14425) 류 survey는 semantic-level contamination이 surface n-gram보다 훨씬 위험하다고 본다.

구체 protocol:

**(a) Temporal hold-out.** eval set은 2026-05-01 이후 작성된 `decision-log/`, `apply-decision-report.md`, postmortem 파일만 사용. training set은 2026-04-30 이전. 기존 sensemaking 합성 페어도 timestamp tag로 추적.

**(b) Semantic hold-out via embedding.** 각 eval 케이스를 [BGE-M3 또는 Qwen3-Embedding](https://huggingface.co/Qwen/Qwen3-Embedding-8B) 같은 모델로 embedding, training corpus와 cosine similarity 측정. similarity > 0.85 (또는 [LLM Decontaminator](https://arxiv.org/abs/2311.04850) 류 GPT-4 paraphrase judge 통과) 시 그 training 페어 제거.

**(c) Paraphrase guard.** eval 케이스 30개에 대해 frontier 모델로 입력 paraphrase 3 variant씩 생성, 그 변형 중 하나에 모델이 답을 직접 외운다면 contamination. 정확도 > 변형 응답 일관성 검사.

**(d) Adversarial set.** sensemaking 평가의 30% 정도는 brain repo와 무관한 케이스로 채운다. 예: 가상의 회사 JD, 임의의 finance scenario, fictional career situation. 이건 frontier 모델로 합성 가능하다. **목적**: 모델이 brain-specific pattern을 외운 게 아니라 sensemaking sub-skill을 학습했는지 확인.

**(e) Encrypted ground-truth.** eval 정답(decisive fault line, anti-sycophancy trap classification)은 별도 파일에 저장, training agent가 절대 접근 못 하게 디렉터리 분리. `.gitignore`에 추가하거나 별도 git submodule로.

[AI 판단] (b)와 (d)가 가장 중요하다. timestamp 분리만으로는 같은 user mind state에서 나온 데이터라 분포가 거의 같다. 그래서 semantic guard + adversarial set이 진짜 일반화 evidence다.

## 7. Data Labeling / Annotation Workflow

사용자는 1인 solo다. 라벨링은 다음 4 모드 hybrid가 합리적이다.

**Mode A — Self-annotation with structured rubric.** 사용자가 직접 라벨링하는 부분. 100개 핵심 결정 trace만 한정. 페어당 약 10-15분, 총 약 20-30시간 노동. rubric은 4축 1-5 Likert: frame plurality, decisive fault line clarity, action specificity, anti-pseudo-depth. Argilla 또는 Label Studio Community 사용.

[Argilla](https://github.com/argilla-io/argilla)와 [Label Studio](https://labelstud.io/)는 둘 다 2024-2025년에 LLM preference annotation을 지원하지만, [AI 판단] **Argilla가 더 light-weight하고 preference pair workflow에 최적화**되어 있다. brain repo는 markdown 중심이라 Argilla의 Hugging Face dataset 통합이 자연스럽다.

**Mode B — Frontier model judge with calibration sample.** 합성 페어(약 1,000-2,500개)는 frontier 모델 judge로 라벨링. 사용자가 라벨한 Mode A 100개 중 50개를 frontier judge에도 동시에 던져 calibration 계수 측정. 일치율이 0.7 미만이면 rubric prompt 재설계. [LLM-as-judge bias 연구](https://arxiv.org/abs/2410.02736)와 [GRAM-R²/Chain-of-Rubrics](https://arxiv.org/abs/2505.02387)식 multi-criteria rubric으로 verbosity bias를 최대한 누른다.

**Mode C — Periodic human spot-check.** Mode B 결과 중 매주 30-50개 무작위 샘플을 사용자가 재라벨. drift detection. frontier judge가 brain의 stylistic preference에서 멀어지는지 모니터링.

**Mode D — Adversarial pair generation.** open 모델로 의도적으로 sycophantic / pseudo-depth 응답 합성, 별도 검증 없이 rejected로 자동 배치. 이건 라벨 노동 0이지만 quality 변동성이 크다. 따라서 production에는 못 들어가고 cold-start용 augmentation으로만.

비용 추정 [추정]:
- Mode A: 사용자 시간 30-50시간 (페어당 약 10-15분).
- Mode B: frontier 모델 추론 비용. 페어당 약 0.05-0.20 USD × 2,500 페어 = 약 125-500 USD.
- Mode C: 주당 1-2시간 × 8주 = 8-16시간.
- Mode D: 비용 무시 가능 (open model 자체 호스팅).

총 데이터 큐레이션 노동: 사용자 **40-66시간 + 약 USD 500** [추정]. 이건 1인 운영자 1-2달 주말 분량이다.

## 8. Size & Timeline 정직한 추정

**SFT 1라운드 (어댑터 cold-start)**:
- 최소: 1,000 페어 (LIMA scale). 위험: sensemaking sub-skill 일반화 부족.
- 권장: 5,000-10,000 페어 ([DEITA](https://arxiv.org/abs/2312.15685) ~ [Zephyr UltraChat](https://arxiv.org/abs/2310.16944) 중간). 합성 비율 80% 이상.
- 학습 시간 [추정]: `Qwen/Qwen3.6-27B` Q-LoRA r=64, A100 80G × 4, 1 epoch 약 10-15시간.

**DPO/IPO/KTO 2라운드 (preference)**:
- 최소: 1,500 페어 ([Zephyr](https://arxiv.org/abs/2310.16944)의 DPO subset scale인 약 50K의 3%지만, 우리는 specialized task라 적게도 됨).
- 권장: 3,000-5,000 페어. [KTO](https://arxiv.org/abs/2402.01306)는 binary signal만 필요해서 pair 부족 시 KTO로 시작 가능. [SimPO](https://arxiv.org/abs/2405.14734)는 reference model 없어서 메모리 효율이 좋다.
- [AI 판단] **순서**: KTO로 binary 라벨 학습 → SimPO로 reference-free preference 정제 → IPO로 안정화. DPO는 sycophancy 강화 위험 있어서 1순위 아니다.

**Process reward model (PRM)**:
- 최소: 500 step-annotated decisions (1인 라벨 80-120시간).
- 권장: 2,000 step-annotated decisions ([PRM800K](https://github.com/openai/prm800k)의 0.25%). 1인 라벨로는 비현실적이라 frontier judge augmentation 필수.
- [AI 판단] PRM은 phase 3 이후로 미룬다. SFT + DPO/IPO/KTO만으로 v0.1 끝낸다.

**RL rollout (PPO/GRPO)**:
- PRM이 있어야 의미 있고, rollout 수만 명목적으로 1만 이상 필요. 1인 운영자 환경에서는 phase 4 또는 폐기 후보.

**전체 timeline 추정** [추정]:
- 데이터 큐레이션 phase: 2-3개월 (40-66시간 사용자 노동 분산).
- SFT v0.1: 1개월.
- DPO/KTO/SimPO v0.2: 1개월.
- Eval calibration + iteration: 2개월.
- **v0.2 production-ready까지 약 6개월**, full-time이 아닌 evening/weekend 기준.

## 9. [AI 판단] 강한 의견

**Opinion 1: feasibility track과 retention track 둘 다 학습 알고리즘에 너무 가중치를 둔다.** GRPO/DPO/PPO 비교, KL coefficient 튜닝, adapter rank 결정 같은 논의가 노트 비중에서 60% 이상을 차지하는데, 실제 1인 운영자가 막힐 지점은 **anti-sycophancy 페어 500개를 어떻게 합성하고 검증할 것인가**다. 학습 코드는 [TRL](https://github.com/huggingface/trl)이나 [alignment-handbook](https://github.com/huggingface/alignment-handbook)에 거의 다 있다. 데이터 합성 파이프라인은 처음부터 짜야 한다. **순서를 거꾸로 잡아야 한다**: 데이터 파이프라인 v0이 동작한 다음 학습 알고리즘 결정.

**Opinion 2: brain repo만으로는 부족하다는 점을 정직하게 인정해야 한다.** 위에서 본 것처럼 high-signal decision trace는 80-100개고, 합성 없이 페어로 가공하면 200-500개다. 이건 LIMA 이하 사이즈다. **그래서 brain repo는 seed + judge anchor 역할이지 main corpus가 될 수 없다.** main corpus는 [Persona Hub](https://arxiv.org/abs/2406.20094) 식 frame persona × frontier 모델 생성으로 약 5,000개 만든다. brain은 그 5,000개를 채점하는 "북극성"으로 쓴다.

**Opinion 3: anti-pseudo-depth 페어가 가장 ROI가 높다.** 시중 어떤 공개 어댑터도 이걸 가르치지 않기 때문에, 500개의 잘 만든 pseudo-depth 페어가 brain의 차별화 학습 신호 전체를 책임진다. **이게 첫 데이터 작업이어야 한다.** counterframe, anti-sycophancy, time-revision은 그 다음.

**Opinion 4: PRM은 phase 3 이후, RL은 phase 4 또는 폐기.** retention track이 KL gate + replay로 보존 문제를 풀어놨다고 해도, RL phase는 step reward 라벨링 비용 때문에 1인 운영자가 못 끝낸다. [PRM800K](https://github.com/openai/prm800k)는 OpenAI 전체 팀이 800K 라벨링한 거다. 우리 scope에서는 SFT + (KTO 또는 SimPO) 까지가 production-ready의 끝이고, 그 이후는 R&D phase로 분리한다.

**Opinion 5: eval contamination이 retention 다음 가는 silent killer다.** Brain Insight Eval v0이 brain repo에서 생성되는데 training 페어도 brain repo에서 합성되면, semantic-level contamination이 거의 보장된다. eval scoring이 좋게 나와도 그건 외운 결과일 가능성이 매우 크다. **eval 30%는 무조건 fictional adversarial set으로 채워야 한다.** 그게 일반화 evidence의 baseline.

---

## 우선순위 action queue (1인 운영자, 6개월 일정)

1. **Week 1-2**: brain repo seed 추출 스크립트 작성. `decision-log/`, `apply-decision-report.md`, postmortem, deep-review 파일을 `(input snapshot, framing, verdict, fault lines)` 4-field JSON으로 정규화. 결과 80-100개.
2. **Week 3-6**: anti-pseudo-depth 페어 500개 합성 + Mode A 라벨링. brain seed를 chosen, open model 합성을 rejected로.
3. **Week 7-10**: Persona Hub 변형으로 counterframe 페어 1,500개 합성, Mode B 라벨링.
4. **Week 11-12**: replay corpus (Tulu-3 subset + OrcaAgentInstruct + BFCL + ToolACE) cluster-sample 약 5K.
5. **Week 13-16**: SFT v0.1 학습 (Qwen/Qwen3.6-27B Q-LoRA, 약 5K 페어). eval set은 분리된 adversarial 30 + brain-derived 20.
6. **Week 17-20**: KTO 또는 SimPO 라운드. preference pair 약 3K.
7. **Week 21-24**: eval iteration, contamination 재검사, retention regression test (BFCL, IFEval, HumanEval, MMLU).

---

## 출처 (URL)

- [Magpie: Alignment Data Synthesis from Scratch by Prompting Aligned LLMs with Nothing — arxiv 2406.08464](https://arxiv.org/abs/2406.08464)
- [Persona Hub: Scaling Synthetic Data Creation with 1,000,000,000 Personas — arxiv 2406.20094](https://arxiv.org/abs/2406.20094)
- [Tülu 3: Pushing Frontiers in Open Language Model Post-Training — arxiv 2411.15124](https://arxiv.org/abs/2411.15124)
- [Tülu 3 SFT mixture (HF dataset)](https://huggingface.co/datasets/allenai/tulu-3-sft-mixture)
- [AgentInstruct: Toward Generative Teaching with Agentic Flows — arxiv 2407.03502](https://arxiv.org/abs/2407.03502)
- [Orca AgentInstruct 1M v1 (HF dataset)](https://huggingface.co/datasets/microsoft/orca-agentinstruct-1M-v1)
- [Self-Rewarding Language Models — arxiv 2401.10020](https://arxiv.org/abs/2401.10020)
- [Meta-Rewarding Language Models — arxiv 2407.19594](https://arxiv.org/abs/2407.19594)
- [Constitutional AI: Harmlessness from AI Feedback — arxiv 2212.08073](https://arxiv.org/abs/2212.08073)
- [Zephyr: Direct Distillation of LM Alignment — arxiv 2310.16944](https://arxiv.org/abs/2310.16944)
- [UltraFeedback — arxiv 2310.01377](https://arxiv.org/abs/2310.01377)
- [UltraChat repository](https://github.com/thunlp/UltraChat)
- [LIMA: Less Is More for Alignment — arxiv 2305.11206](https://arxiv.org/abs/2305.11206)
- [DEITA: What Makes Good Data for Alignment? — arxiv 2312.15685](https://arxiv.org/abs/2312.15685)
- [Superfiltering: Weak-to-Strong Data Filtering — arxiv 2402.00530](https://arxiv.org/abs/2402.00530)
- [Self-Instruct — arxiv 2212.10560](https://arxiv.org/abs/2212.10560)
- [PRM800K: Let's Verify Step by Step — arxiv 2305.20050](https://arxiv.org/abs/2305.20050)
- [PRM800K repository](https://github.com/openai/prm800k)
- [WizardLM Evol-Instruct — arxiv 2304.12244](https://arxiv.org/abs/2304.12244)
- [BFCL: Berkeley Function Calling Leaderboard](https://gorilla.cs.berkeley.edu/leaderboard.html)
- [BFCL dataset (HF)](https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard)
- [ToolACE: Winning the Points of LLM Function Calling — arxiv 2409.00920](https://arxiv.org/abs/2409.00920)
- [OpenHermes 2.5 (HF dataset)](https://huggingface.co/datasets/teknium/OpenHermes-2.5)
- [IFEval: Instruction-Following Evaluation — arxiv 2311.07911](https://arxiv.org/abs/2311.07911)
- [IFEval (HF dataset)](https://huggingface.co/datasets/google/IFEval)
- [KTO: Model Alignment as Prospect Theoretic Optimization — arxiv 2402.01306](https://arxiv.org/abs/2402.01306)
- [SimPO: Simple Preference Optimization — arxiv 2405.14734](https://arxiv.org/abs/2405.14734)
- [Towards Understanding Sycophancy in Language Models — arxiv 2310.13548](https://arxiv.org/abs/2310.13548)
- [Sycophancy in LLMs: Causes and Mitigations — arxiv 2411.15287](https://arxiv.org/abs/2411.15287)
- [Justice or Prejudice? Quantifying Biases in LLM-as-a-Judge — arxiv 2410.02736](https://arxiv.org/abs/2410.02736)
- [Judging LLM-as-a-Judge with MT-Bench (Zheng et al.) — arxiv 2306.05685](https://arxiv.org/abs/2306.05685)
- [RM-R1: Reward Modeling as Reasoning — arxiv 2505.02387](https://arxiv.org/abs/2505.02387)
- [Survey on Data Contamination for LLMs — arxiv 2502.14425](https://arxiv.org/abs/2502.14425)
- [Rethinking Benchmark and Contamination — arxiv 2311.04850](https://arxiv.org/abs/2311.04850)
- [Argilla repository](https://github.com/argilla-io/argilla)
- [Label Studio LLM interactive guide](https://labelstud.io/guide/ml_tutorials/llm_interactive)
- [Abductive Commonsense Reasoning (alpha-NLI) — arxiv 1908.05739](https://arxiv.org/abs/1908.05739)
- [TRL repository (Hugging Face)](https://github.com/huggingface/trl)
- [Alignment Handbook (Hugging Face)](https://github.com/huggingface/alignment-handbook)
- [CoT-Self-Instruct — arxiv 2507.23751](https://arxiv.org/pdf/2507.23751)
