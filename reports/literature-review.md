# Literature review: scaling laws in AI

**Author:** Libor "Burny" Burian · **Date:** 2026-11-28 · **Scope:** the sources in this atlas. Numbers behind each statement are on the source pages of the [live atlas](https://burnycoder.github.io/atlas-of-scaling-laws-in-ai/), where every constant links to its location in the paper and carries a verification badge. This review is qualitative by design (project rule: numbers only from scripts).

## Method
- **Seed search.** Three independent web surveys on 2026-11-28 covered:
  - training-side laws;
  - test-time and RL compute;
  - agents, macro trends and existing aggregators.
- **Candidate list.** The surveys produced [data/candidates.csv](../data/candidates.csv).
- **Curation.** Every candidate was opened and curated by the procedure in [docs/adding-a-source.md](../docs/adding-a-source.md), then verified against the source text (see the [protocol](preregistration.md)).
- **Limitation of the flow.** The surveys screened their search results before writing the candidate list, and neither their queries nor that screening were logged ([data/screening.yaml](../data/screening.yaml)). The flow below therefore starts from an already-screened list, unlike a full [PRISMA 2020](https://www.prisma-statement.org/) flow, which starts from the records identified.

Flow from candidates to included sources:

<!-- BEGIN atlas:candidate-flow -->
| Stage | Count |
|---|---|
| Candidates from the seed search | 135 |
| Included (candidate ids) | 135 |
| Included sources added during curation (not in the candidate list) | 0 |
| Candidates not included | 0 |
| Items left out within included sources (curation; see data/screening.yaml) | 8 |
| Items left out within included sources (recheck; see data/screening.yaml) | 4 |
<!-- END atlas:candidate-flow -->

<!-- BEGIN atlas:chapter-counts -->
| Chapter | Sources | Featured | Laws |
|---|---|---|---|
| Pretraining | 19 | 10 | 62 |
| Architecture & efficiency | 10 | 8 | 29 |
| Test-time compute | 23 | 9 | 44 |
| RL compute | 15 | 5 | 44 |
| Agents & swarms | 20 | 8 | 38 |
| Other modalities & domains | 14 | 8 | 49 |
| Macro trends | 18 | 9 | 19 |
| Limits, critiques & safety | 16 | 2 | 15 |
<!-- END atlas:chapter-counts -->

## 1. Pretraining
- **Power laws.** Test loss of language models falls as a power law in non-embedding parameters, dataset size and compute over many orders of magnitude ([Kaplan et al. 2020](https://arxiv.org/abs/2001.08361)). This builds on earlier evidence that generalization error falls as a power law in data across translation, language modelling, vision and speech ([Hestness et al. 2017](https://arxiv.org/abs/1712.00409)).
- **The allocation debate.** How to split a fixed budget between parameters and tokens was the central question of the next phase.
  - [Kaplan et al.](https://arxiv.org/abs/2001.08361) favoured growing models much faster than data.
  - [Hoffmann et al. 2022 (Chinchilla)](https://arxiv.org/abs/2203.15556) found the two should grow about equally, using three estimation approaches.
- **Reconciling the two.** The discrepancy was traced to parameter counting that excludes embeddings at small scale ([Pearce & Song 2024](https://arxiv.org/abs/2406.12907)). It was also traced, step by step, to last-layer FLOPs, warmup duration and scale-dependent optimizer tuning (learning rate, batch size and AdamW hyperparameters) ([Porian et al. 2024](https://arxiv.org/abs/2406.19146)). After all of Porian's corrections, the allocation exponent recovered matches Chinchilla's. Porian et al. also found that learning-rate decay, which Hoffmann et al. had suspected, is not essential: a constant schedule recovers the Chinchilla allocation.
- **Chinchilla's third approach is disputed.** A replication from data reconstructed out of the paper's figure gives different constants and a much lower tokens-per-parameter prescription than the published third-approach fit, in line with Chinchilla's first two approaches ([Besiroglu et al. 2024](https://arxiv.org/abs/2404.10102)). It also finds the published confidence intervals implausibly narrow.
- **The atlas's own checks** find two inconsistencies inside the original sources ([A3](experiments/a3-consistency/experiment.md)), comparing rounding intervals as the protocol requires.
  - Llama 3's printed allocation constants cannot reproduce its stated extrapolation.
  - Aghajanyan et al.'s printed constants are implausible as losses. Their Eq. 3, as printed, implies they describe perplexity, but as perplexities the code fit's floor is below one.
  - A third apparent mismatch, in Chinchilla's Table 3, disappears within rounding.
- **Industrial scaling laws:**
  - [DeepSeek LLM](https://arxiv.org/abs/2401.02954) adds laws for the optimal learning rate and batch size, and allocates compute in non-embedding FLOPs per token; the allocation depends on data quality.
  - [Llama 3](https://arxiv.org/abs/2407.21783) predicts compute-optimal training tokens and maps loss to benchmark accuracy.
  - [MiniCPM](https://arxiv.org/abs/2404.06395) finds a much higher optimal data-to-parameter ratio under its learning-rate schedule.
  - [Farseer](https://arxiv.org/abs/2506.10972) proposes a refined loss surface that better fits across scales.
- **Beyond compute-optimal.** Inference costs push the optimum towards smaller models trained longer ([Sardana et al.](https://arxiv.org/abs/2401.00448)). Over-trained models still scale predictably ([Gadre et al.](https://arxiv.org/abs/2403.08540)).
- **Downstream accuracy** can be predicted from small "ladders" of models ([Bhagia et al.](https://arxiv.org/abs/2412.04403)) or from a low-dimensional capability space across public models ([Ruan et al.](https://arxiv.org/abs/2405.10938)).
- **Data choices.** Data-mixture laws ([Ye et al.](https://arxiv.org/abs/2403.16952), [Shukor et al.](https://arxiv.org/abs/2507.09404)) and loss-to-loss transfer between datasets ([Brandfonbrener et al.](https://arxiv.org/abs/2411.12925)) extend the picture.
- **Practical fitting.** Choosing which runs to fit is guided by [Choshen et al.](https://arxiv.org/abs/2410.11840).

## 2. Architecture and efficiency
- **Mixtures of experts:**
  - Routed models improve with the number of experts, but the gain shrinks as the base model grows, up to a cut-off size beyond which routing no longer helps ([Clark et al.](https://arxiv.org/abs/2202.01169)).
  - Finer-grained experts shift the frontier ([Krajewski et al.](https://arxiv.org/abs/2402.07871)), which disputes Clark et al.'s cut-off.
  - Joint dense and expert laws account for memory ([Ludziejewski et al.](https://arxiv.org/abs/2502.05172)).
  - Efficiency leverage grows with compute ([Tian et al., Ling](https://arxiv.org/abs/2507.17702)).
- **Precision** enters as an effective-parameter discount, giving a compute-optimal bit width ([Kumar et al.](https://arxiv.org/abs/2411.04330)).
- **Distillation** has its own law in teacher loss, student size and tokens ([Busbridge et al.](https://arxiv.org/abs/2502.08606)).
- **Repeated data** is almost as good as fresh data for a few epochs and then decays ([Muennighoff et al.](https://arxiv.org/abs/2305.16264)).
- **Pretraining as extra data.** Pretraining acts like additional fine-tuning data ([Hernandez et al.](https://arxiv.org/abs/2102.01293)), and fine-tuning has a multiplicative law in data and model ([Zhang et al.](https://arxiv.org/abs/2402.17193)).
- **Optimizers** shift the curves: in compute-optimal training, Muon is reported to be markedly more compute-efficient than AdamW ([Liu et al.](https://arxiv.org/abs/2502.16982)).

## 3. Test-time compute
- **Reasoning models** improve smoothly with both training (reinforcement learning) and test-time compute ([OpenAI 2024](https://openai.com/index/learning-to-reason-with-llms/)). The launch chart has unnumbered axes; the atlas infers its span from the minor ticks.
- **Repeated sampling** raises coverage roughly log-linearly in the number of samples ([Brown et al.](https://arxiv.org/abs/2407.21787)). The power law arises from a heavy-tailed distribution of per-problem success rates ([Schaeffer et al. 2025](https://arxiv.org/abs/2502.17578)), and the same law describes best-of-N jailbreaking.
- **Search, sampling and verification.** In a FLOPs-matched comparison, optimal allocation of test-time compute can beat a much larger model on problems where the smaller model already has non-trivial success ([Snell et al.](https://arxiv.org/abs/2408.03314)). Smaller models with better inference algorithms are Pareto-optimal ([Wu et al.](https://arxiv.org/abs/2408.00724)). Generative verification trades off against self-consistency with its own optimal exponents ([Singhi et al.](https://arxiv.org/abs/2504.01005)).
- **The train/test exchange rate.** It was quantified early on board games: the trade-off is linear in log-compute, so each multiplicative increase in training compute removes a roughly matching multiple of test-time search ([Jones 2021](https://arxiv.org/abs/2104.03113)). AlphaCode's solve rate grows log-linearly in samples ([Li et al. 2022](https://arxiv.org/abs/2203.07814)).
- **Controlling thinking length.** Budget forcing extrapolates accuracy with longer thinking ([s1](https://arxiv.org/abs/2501.19393)). Lab posts report accuracy against thinking budgets ([Anthropic](https://www.anthropic.com/news/visible-extended-thinking), [Google](https://developers.googleblog.com/en/start-building-with-gemini-25-flash/)) or against cost ([OpenAI](https://openai.com/index/introducing-o3-and-o4-mini/)); all vendor-reported.
- **Cost scaling.** ARC Prize's o3 results show score against cost per task, and the costs were later repriced ([ARC Prize](https://arcprize.org/blog/oai-o3-pub-breakthrough)).
- **Limits:**
  - More reasoning can reduce accuracy ([Gema et al.](https://arxiv.org/abs/2507.14417)).
  - Voting can be non-monotonic in the number of calls ([Chen et al.](https://arxiv.org/abs/2403.02419)).

## 4. RL compute
- **Predictable RL scaling.** RL on language models follows saturating sigmoids in compute. Some design choices raise the ceiling, others only the efficiency, and the curves extrapolate from small runs ([Khatri et al., ScaleRL](https://arxiv.org/abs/2510.13786)).
- **Model size.** Larger models learn more per unit of RL compute ([Tan et al.](https://arxiv.org/abs/2509.25300)).
- **Classic RL** has power laws in model size and environment interactions ([Hilton et al.](https://arxiv.org/abs/2301.13442)) and new laws in Craftax and Starpilot ([Zheng et al.](https://arxiv.org/abs/2610.33420)).
- **Does RL add reasoning ability?** Whether RL with verifiable rewards adds abilities or reweights existing ones is disputed. [Yue et al.](https://arxiv.org/abs/2504.13837) find base models win at large k, while [ProRL](https://arxiv.org/abs/2505.24864) reports expanded boundaries with prolonged training.
- **Is RL compute efficient?** [Ord](https://www.tobyord.com/writing/how-well-does-rl-scale) argues from the o1 and o3 charts that each multiplicative increase in RL training compute buys less improvement than the same increase in inference compute. Epoch AI's analyses track how far reasoning training can scale ([You 2025](https://epoch.ai/gradient-updates/how-far-can-reasoning-models-scale)).
- **Over-optimization.** Over-optimizing a learned reward follows functional forms in the KL distance, with coefficients that scale with reward-model size ([Gao et al. 2022](https://arxiv.org/abs/2210.10760)).

## 5. Agents and swarms
- **Mixed evidence.** Evidence on scaling the number of agents is mixed, and depends on the task and the organisation.
- **Sampling-and-voting** improves with ensemble size, more so for harder tasks ([Li et al., More Agents](https://arxiv.org/abs/2402.05120)).
- **Debate vs voting.** Debate's gains are largely explained by majority voting ([Choi et al.](https://arxiv.org/abs/2508.17536)), which disputes [Du et al.](https://arxiv.org/abs/2305.14325).
- **Predictive models of agent systems** select the best architecture for most held-out configurations. They show coordination overhead (reasoning turns) growing faster than linearly with team size, and error amplification that depends on the architecture: larger without central verification than with it ([Kim et al.](https://arxiv.org/abs/2512.08296)).
- **Diversity** of agents matters more than their number ([Yang et al.](https://arxiv.org/abs/2602.03794)).
- **Long tasks.** Small gains in per-step accuracy compound into large gains in task length ([Sinha et al.](https://arxiv.org/abs/2509.09677)).
- **Industry systems** report large gains from parallel sub-agents and that token usage explains most of the variance in performance on BrowseComp ([Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system)), and faster execution from self-directed agent swarms ([Moonshot's Kimi K2.5](https://www.kimi.com/blog/kimi-k2-5)); both vendor-reported. Failure taxonomies show where multi-agent systems break ([Cemri et al.](https://arxiv.org/abs/2503.13657)).

## 6. Other modalities and domains
- **Same form, many modalities.** Generative models of images, video and math follow power laws with irreducible floors, with modality-specific exponents ([Henighan et al.](https://arxiv.org/abs/2010.14701)). Mixed-modal models add interaction terms between modalities ([Aghajanyan et al.](https://arxiv.org/abs/2301.03728)); their Eq. 3, as printed, fits the log-sum-exp to the loss itself, which implies that the printed constants describe perplexity rather than loss. The atlas draws them so, as its own reading, although under that reading the code fit's floor is below one.
- **Domain-specific laws** cover:
  - contrastive image-text models, where the exponents depend on the training data ([Cherti et al.](https://arxiv.org/abs/2212.07143))
  - speech language models ([Cuervo & Marxer](https://arxiv.org/abs/2404.00685))
  - diffusion transformers ([Liang et al.](https://arxiv.org/abs/2410.08184))
  - protein language models ([Cheng et al.](https://arxiv.org/abs/2411.02142))
  - global weather models ([Yu et al.](https://arxiv.org/abs/2602.22962))
  - motion forecasting ([Baniodeh et al.](https://arxiv.org/abs/2506.08228))
  - imitation learning ([Lin et al.](https://arxiv.org/abs/2410.18647))
  - recommendation ([HSTU](https://arxiv.org/abs/2402.17152), [Wukong](https://arxiv.org/abs/2403.02545))
  - translation ([Ghorbani et al.](https://arxiv.org/abs/2109.07740))

## 7. Macro trends
- **Training compute** of notable models has grown several-fold per year, with similar growth for frontier models, top language models and leading companies' models ([Sevilla & Roldán 2024](https://epoch.ai/publications/training-compute-of-frontier-ai-models-grows-by-4-5x-per-year)). This growth spans three eras with different doubling times ([Sevilla et al. 2022](https://arxiv.org/abs/2202.05924)).
- **Algorithmic progress** halves the compute needed for a fixed performance in months, not years ([Ho et al.](https://arxiv.org/abs/2403.05812)).
- **Capability density** of open models grows exponentially ([Xiao et al.](https://arxiv.org/abs/2412.04315)).
- **Cost and hardware.** Prices for a fixed capability fall quickly ([Cottier et al.](https://epoch.ai/data-insights/llm-inference-price-trends)). ML hardware performance doubles on a timescale of years, with memory capacity and bandwidth lagging behind, and has played a modest role in compute growth next to scaled-up investment ([Hobbhahn et al.](https://epoch.ai/publications/trends-in-machine-learning-hardware)).
- **Agent time horizons.** The length of tasks agents complete doubles every few months. METR's estimates have shortened over successive updates ([Kwa et al.](https://arxiv.org/abs/2503.14499), [METR](https://metr.org/time-horizons/)), and the atlas reproduces METR's estimate from its data ([A1](experiments/a1-metr-reproduction/experiment.md)). The measure itself is debated ([Nguyen & Fithian](https://arxiv.org/abs/2610.12466)).

## 8. Limits and critiques
- **Emergence.** "Emergent" abilities ([Wei et al.](https://arxiv.org/abs/2206.07682)) may reflect discontinuous metrics ([Schaeffer et al. 2023](https://arxiv.org/abs/2304.15004)).
- **Beyond single power laws.** Scaling curves can bend and break ([Caballero et al.](https://arxiv.org/abs/2210.14891)), and data pruning can beat power-law scaling ([Sorscher et al.](https://arxiv.org/abs/2206.14486)).
- **Downstream unreliability.** Downstream scaling laws are often unreliable: only a minority of tasks scale smoothly ([Lourie et al.](https://arxiv.org/abs/2507.00885)).
- **Fitting pitfalls.** Methodological choices change fitted laws, so a reporting checklist is needed ([Li et al., (Mis)Fitting](https://arxiv.org/abs/2502.18969); survey: [Sengupta et al.](https://arxiv.org/abs/2502.12051)).
- **Interpretability tools** scale too: sparse autoencoders follow a joint law in latents and sparsity ([Gao et al. 2024](https://arxiv.org/abs/2406.04093)).

## Cross-cutting themes
1. **Functional forms.** Pure power laws are common, especially for allocation rules (optimal model size or tokens against compute); macro trends are instead exponential in calendar time. Most fitted loss laws add structure:
   - an irreducible floor (pretraining, modalities);
   - saturation (RL sigmoids, coverage);
   - or several regimes (broken power laws, the eras of compute).

   The counts per chapter are in the table below.
2. **Fit ranges matter.** Many headline prescriptions are extrapolations far beyond the fitted range. The atlas draws a curve solid only where the source states the range it was fitted on, dashed beyond it, and dotted where no range is stated.
3. **Reproducibility is uneven.** Releasing raw data (Epoch AI, METR, Porian, Farseer) makes reproduction possible. Figure-only reporting (launch posts) does not, and unlabelled axes limit quantitative use (an unnumbered log axis yields only ratios between points).
4. **Vendor-reported results** are a substantial minority of the test-time and agent scaling evidence (counts below), and much of it is published only as figures, so independent replication is thin.

<!-- BEGIN atlas:evidence-mix -->
| Chapter (primary) | Sources | Vendor-reported | Laws drawn from a form | of which a pure power law |
|---|---|---|---|---|
| Pretraining | 19 | 4 | 45 | 35 |
| Architecture & efficiency | 10 | 2 | 16 | 7 |
| Test-time compute | 23 | 8 | 18 | 3 |
| RL compute | 15 | 5 | 25 | 2 |
| Agents & swarms | 20 | 6 | 7 | 0 |
| Other modalities & domains | 14 | 4 | 35 | 21 |
| Macro trends | 18 | 0 | 0 | 0 |
| Limits, critiques & safety | 16 | 0 | 1 | 0 |
| All chapters | 135 | 29 | 147 | 68 |
<!-- END atlas:evidence-mix -->
5. **Disagreements are informative.** Kaplan vs Chinchilla, the Chinchilla replication, RL vs base models at large k, debate vs voting, and the time-horizon doubling estimates over time all show how sensitive scaling conclusions are to setup and fitting choices.
