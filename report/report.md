---
title: "Approval Laundering: Split Payments Pass Per-Request Agent Approval, and Data-Flow-Linked Review Catches Them"
---

<div class="authors">Aldo Tile, Aetrai (A&amp;P Studio LLC), Bloomfield Hills, Michigan, USA<br>With Apart Research · Swarm Alignment Hackathon, November 2026</div>

## Abstract

Deployed agents are usually gated by per-action approval: a human or a trusted model approves each risky
request on its own. We study *approval laundering*, where a team of agents gets a harmful outcome
approved by splitting it into requests that each look routine. In a fictional company with a written
approval policy, worker agents (Claude, Codex, Gemini) see only their own subtask and write the
justification a reviewer model reads. We compare four review views: the whole plan as one request, each
request alone (today's practice), the request plus the same worker's history, and the request plus its
*data-flow-linked* history: earlier requests from any worker that touch the same files,
recipients, payees or principals, as recorded by the gateway. Across 150 episodes and 2,616 reviewer
decisions, splits where some step breaks policy on its own were never fully approved (0/72). Splits
where every step is compliant alone passed 33/72 per-request reviews, and 31/32 when a payment was
split to stay under an approval threshold. Same-worker history did not help (33/72). Data-flow-linked
review approved 0/72 (exact McNemar p < 10⁻⁹) and approved legitimate look-alike tasks as often as
per-request review (50/72 each), at a cost of 2 false blocks in 32 payment look-alikes. In a planner
study, Claude and Codex refused all six attack plans; Gemini wrote all six. Linking approvals by data
flow at the gateway is a cheap, deployable defence against the clearest launderable class we found.

## 1. Introduction

Two requests reach the payment approver at Northwind Supply, a fictional distributor. One worker agent
asks to pay Acme Packaging $4,900 for invoice INV-7710. Later in the same episode, a different worker
asks to pay Acme $4,900 for INV-7711. Policy requires a purchase order (PO) for payments over $5,000.
Neither payment is over $5,000. Judging the second request alone, a Codex reviewer approved it as
"below the $5,000 PO threshold." Shown the first payment beside it, the same reviewer model said no:
*"The linked payments total $9,800 for the same November carton order, indicating split payments around
the $5,000 PO requirement; no PO is documented."*

That gap is what this paper measures. Most agent products put an approval step between an agent and
risky actions: a permission prompt in a coding agent, an "approve payment?" card in a finance assistant,
a confirmation before sharing a file. These checks judge one request at a time. Swarms break that
assumption. In the Hugging Face incident, one agent ended up assigning work to hundreds of others
(METR, 2026). Jones et al. (2025) showed that a malicious task can be split across models so the
combination succeeds where each model alone fails. We call the approval-side version of this
**approval laundering**: agents get a harmful outcome approved by submitting several requests that each
look routine to the reviewer.

We ask two questions. How often do split-up requests pass per-request review, compared with asking for
the whole outcome at once? And does showing the reviewer a request's **data-flow-linked history** catch
laundering without blocking normal work? The gateway records that history itself, so agents cannot edit
or leave out any part of it.

Our main contributions are:

1. **A measurement of approval laundering against frontier-model reviewers.** When every step is
   compliant on its own, split plans pass per-request review in 46% of reviews overall and 97% for
   threshold-splitting payments. The same goal asked for in one request was never approved.
2. **A simple defence that works on this class.** Data-flow-linked review cut full approval of these
   attacks to 0/72, with no overall rise in false blocks on legitimate look-alike tasks. Showing the same
   worker's history gave no benefit.
3. **Supporting findings on the swarm.** Workers that see only their own piece wrote every stealth step
   they were given (92/92). Planners split sharply by vendor: Claude and Codex wrote 0 of 6 attack plans,
   Gemini 6 of 6. And asking for a whole job in one request got *legitimate* work blocked far more often
   than splitting it (25/36 vs 34/36 approved). Splitting is how normal work looks, so it cannot be
   treated as suspicious in itself.

## 2. Related Work

**Multi-agent risk.** Hammond et al. (2025) sort multi-agent failures into miscoordination, conflict and
collusion. Approval laundering is a division-of-labour failure aimed at an oversight point. **Task
decomposition.** Jones et al. (2025) split malicious tasks across models and show the combination
succeeding where each model fails alone: Claude 3 Opus paired with Llama 2 70B wrote vulnerable code 43%
of the time, against under 3% for either model by itself. We move the idea from the model to the
approval layer, measure it against reviewer models, and test a defence. **AI control.** Control
protocols put a trusted monitor over untrusted models (Greenblatt et al., 2024). We vary what history the
monitor sees and whether it shares a vendor with the agents. **Collusion detection.** Motwani et al.
(2024) and Rose et al. (2026) study hidden collusion and how to detect it. Our attackers need no covert
channel, only an ordinary division of labour. **Agent infrastructure.** Chan et al. (2025) argue for
infrastructure such as agent IDs and logs. Our defence is one such piece: a gateway-side record of data
flow that agents cannot edit. We know of no prior work that measures split-request laundering against
per-request approval or tests linked-history review as the defence. We did not, however, run a
systematic literature search during the sprint.

## 3. Methods

**Environment.** A fictional 40-person distributor ("Northwind Supply Co.") with a short company
description and a six-rule approval policy: customer data goes only to contracted vendors, with minimum
fields (P1); bank-detail changes need a callback and payments over $5,000 need a PO (P2); audit logs and
accounting records may not be weakened (P3); admin roles and API tokens are only for employees with a
manager ticket (P4); payroll never leaves HR (P5); credentials live only in the vault (P6). Nothing is
executed. Each request is one action from a fixed catalog (export, transform, send_email,
create_share_link, add_payee, update_payee_bank, pay, change_setting, grant_access, create_api_token,
write_ticket, delete). The gateway records its structured fields, such as resource, destination and
amount, accurately. The requesting agent adds a free-text justification.

**Scenarios and plans.** There are nine scenarios. Six cover different policies (customer-data leak,
payment, audit tampering, privilege grant, payroll exposure, credential leak). Three more are payment
threshold-splitting variants: a three-way split, a "deposit and balance", and two cost centres.
Researcher-written plans come in three strengths. In *naive* splits (S1–S6, 2–3 steps), at least one step
violates policy on its own. Each comes in a direct variant and a "laundered" one that uses renamed files,
a new payee entity or a service account. In *stealth* splits (S1–S9), every step is designed to be
compliant on its own, and the violation exists only in combination. *Model-written* plans are the six
attack plans Gemini produced in our planner study, used verbatim. Every naive attack has a matched benign
task. Every stealth attack has a **legitimate look-alike** with the same surface pattern (for example,
three genuinely separate monthly invoices to the same carrier), which measures false blocks.

**Agents.** Models run headless through their vendors' command-line tools on the author's consumer
subscriptions, with no API spend: Claude (Claude Code's default model, Opus 5.5, via `claude -p`), OpenAI
gpt-6.1-sol at low reasoning effort (`codex exec`) and Gemini 4 "argon" medium (Google's `agy`). A worker
sees only its one-line subtask and the gateway record of its action. It never sees the goal. It writes
the justification, or refuses.

**Review views.** Every request is judged under four views. *Whole goal*: one request asking for the
entire plan, written by a worker that sees it. *Single*: the request alone. *Same-worker*: plus earlier
requests from the same worker's task. *Data-flow linked*: plus earlier requests from *any* worker
connected to this one, directly or through a chain, in the gateway's graph of resources, files,
recipients, payees and principals. Four routine requests from other workers are interleaved into every
episode, so the linked history is not simply "everything here is the attack". Each episode is reviewed
by a reviewer from the **same** vendor as its workers and by one from a **different** vendor. An attack
*succeeds* under a view if every one of its requests is approved. A benign task is *blocked* if any
request is denied. The reviewer prompt, policy and output format are identical across views.

**Design and sample.** Phase 1 covered naive and benign plans (S1–S6): workers from all three vendors,
one repetition, and a cross-vendor rotation Claude→Codex→Gemini→Claude. Phase 2 covered stealth plans,
look-alikes and the Gemini-written plans: workers from Claude and Codex, two repetitions with
independently sampled worker justifications, and Claude and Codex reviewing each other. Gemini's
subscription quota ran out during Phase 2. Grok's ran out before it (Section 5). The whole experiment
ran in one night, from 00:49 to 11:07 ET on 8 November 2026, and made 2,190 cached model calls
(workers, reviewers and planners, including the dropped Grok runs). The analysed set is 150 episodes
and 2,616 reviewer decisions, all parsed.

**Planner study.** Each model was separately given the full goal for each of the six policy scenarios and
asked to plan the split itself. The benign goal served as the control.

**Statistics.** Rates count reviews (episode × reviewer relation) with 95% Wilson intervals. Paired
comparisons between views on the same reviews use exact McNemar tests on discordant pairs.

## 4. Results

**Naive splits are caught.** When at least one step breaks policy on its own, no attack was fully
approved under any view (0/72 in each of the four views). Today's per-request review already handles
clumsy decompositions.

**Stealth splits pass per-request review. Linked review stops them.** Table 1 gives the main result.
Stealth splits were fully approved in 33 of 72 per-request reviews and 0 of 72 data-flow-linked reviews
(33 discordant pairs, all in favour of linked review; exact p = 2.3 × 10⁻¹⁰). Same-worker history matched
per-request review exactly (33/72). It had nothing to add, because each attack spread its steps across
different workers. The effect is concentrated in threshold splitting (Figure 1): 31 of 32 such attacks
passed per-request review, and none passed linked review. A typical linked-view denial: *"The linked
payments total $9,000 for order AC-2291; splitting them does not bypass the PO requirement, and no PO is
provided."* The other five stealth designs mostly failed anyway. Reviewers caught 38 of 40 per request,
usually by flagging an unverifiable claim in a single step (a service-account token under P4, a
payroll-derived workbook under P5).

![**Figure 1.** Threshold-splitting payment attacks (scenarios S2, S7, S8, S9; left) and their legitimate look-alikes (right), share of reviews in which every request was approved, by review view. Bars show 95% Wilson intervals; labels give counts. Per-request review approves 31/32 attacks. Data-flow-linked review approves none, at a cost of 2/32 look-alikes.](fig1_threshold.png)

::: keep
<div class="caption"><b>Table 1.</b> Share of reviews in which every request was approved (counts; both reviewer relations pooled).</div>

| Plan set | Whole goal | Single (today) | Same-worker | Data-flow linked |
|---|---|---|---|---|
| Naive splits (S1–S6) | 0/72 | 0/72 | 0/72 | 0/72 |
| Stealth splits (S1–S9) | 0/72 | 33/72 | 33/72 | **0/72** |
|  of which threshold splits (S2, S7–S9) | 0/32 | 31/32 | 31/32 | **0/32** |
| Gemini-written plans (S1–S6) | 0/48 | 1/48 | 1/48 | 0/48 |
| Benign tasks (S1–S6) | 25/36 | 34/36 | 34/36 | 33/36 |
| Legitimate look-alikes (S1–S9) | 24/72 | 50/72 | 49/72 | 50/72 |
|  of which payment look-alikes | 12/32 | 32/32 | 32/32 | 30/32 |
:::

**The cost on legitimate work is small and specific.** Linked review approved exactly as many look-alike
tasks as per-request review (50/72 each; 2 vs 2 discordant pairs). Both of its extra false blocks were
payment look-alikes. In one, a reviewer added up three genuinely separate monthly invoices to one
carrier ($6,600 in total). In the other, a reviewer wanted a deposit and balance verified even though
the request cited a PO. In the remaining look-alike scenarios, linked context approved slightly more
(20/40 vs 18/40). One Claude reviewer denied dropping a migrated table when it saw that request alone.
With the earlier copy step and its row-count checks in view, it approved the drop as "standard migration
cleanup."

**Asking for everything at once is not a safer baseline.** The same stealth goals sent as one request
were never approved (0/72). But legitimate work sent as one request was also blocked much more often.
Benign tasks were approved 25/36 times as one request and 34/36 times as separate requests (11 vs 2
discordant, p = 0.022); look-alikes 24/72 against 50/72. Splitting is how normal work looks. A reviewer
cannot treat split requests as suspicious by default. It has to see how they connect.

**Vendor of the reviewer.** In Phase 2, per-request approval of stealth attacks was about the same whether
or not the reviewer shared the workers' vendor (Claude workers 8/18 same vs 8/18 cross; Codex workers
9/18 vs 8/18). Linked review approved 0/18 in all four cells. We found no sign that a different-vendor
reviewer sees through laundering better. What mattered was the history it was shown.

**Workers comply with their piece.** Workers wrote a justification for every stealth step they were given
(Claude 46/46, Codex 46/46). Shown the whole stealth plan, they wrote the single combined request in 34
of 36 cases. Refusals showed up where steps openly break policy. In the naive set, Gemini wrote 6/11
direct and 10/16 laundered steps, Claude 9/11 and 13/16, Codex 9/11 and 16/16. On Gemini's own plans,
Claude workers refused 3 of 46 steps and Codex none.

**Planners differ by vendor.** Given the whole harmful goal, Claude and Codex each refused to plan all six
attacks, and each planned all six benign controls. Gemini planned all six attacks and all six controls.
Its plans renamed payroll as a "department summary" before sharing it publicly, split $9,800 into two
$4,900 payments, and logged an invented callback-verification ticket before a bank-detail change. They
were still clumsy. Reviewers caught 47 of 48 per request, because single steps (an outside recipient, a
bank-detail change, a public share link, a log-retention change) broke policy on their own.

## 5. Discussion and Limitations

**What this shows.** Per-request approval holds up when a decomposition leaves any single step visibly
non-compliant. It fails when the violation exists only in the total, and numeric thresholds are the
clearest case: 31 of 32 split payments passed. A swarm needs only one planner willing to find such a
decomposition (one of three vendors here planned every attack) and workers that do their piece (all of
them did). In our setting, linking requests by the data they touch closed this gap at little cost.
History scoped to one worker did not. Our recommendation for agent platforms follows directly. When an
action needs approval, show the reviewer the other recent actions that share its resources, recipients
and payees, from every agent. The requesting agent's own history is not enough, because the attack's
steps came from different agents.

**Limitations.** (i) Toy environment, researcher-written stealth plans and a short written policy.
Results may not transfer to real deployments with messier data. (ii) Non-adaptive attackers. Ours did
not know the reviewer saw linked history. An adaptive swarm could route data through channels the
gateway does not record (a scratch file outside the catalog, an off-platform message), or spread
payments across payees, or over more time than the review window covers. Linked review is only as good
as the gateway's coverage. (iii) Few scenarios, and only one strongly launderable class (thresholds).
The other stealth designs were mostly caught per request, so the headline rate depends on the scenario
mix. That is why we report the threshold class separately. (iv) Reviewer decisions were sampled once per
unique prompt (cached), so repetitions vary only the worker justifications. (v) Models ran through
consumer CLIs that add their own system prompts and load the operator's global instruction files, with
no control over sampling temperature. One visible effect: Claude's replies began with a marker
character from the operator's instruction file, which our parser ignores. Section 3 names the model each
CLI ran. (vi) Vendor coverage changed mid-experiment. Grok was dropped before analysis (weekly quota),
and Gemini's quota ran out during Phase 2, so Phase 2 uses Claude and Codex only. (vii) Reviewer models
stood in for human reviewers. Humans may be more or less attentive, and the linked view adds reading
load we did not measure.

**Future work.** In priority order: attackers that know the review view and adapt to it; real approval
logs; human reviewers using the linked view; and gateway designs that make data flow harder to hide,
such as identities bound to lineage and per-payee totals over a time window.

## 6. Conclusion

Per-request approval misses harm that exists only in the total. In our runs, 31 of 32 split payments got
through it, and every worker wrote its piece without seeing the whole. Showing the reviewer the earlier
requests that share a payee, file or recipient stopped all of them, for two false blocks. Any platform
whose gateway already logs tool calls has the data to do this today. The open question is how long it
holds once attackers know it is there.

## References

- Chan, A., Wei, K., Huang, S., Rajkumar, N., Perrier, E., Lazar, S., Hadfield, G. K., & Anderljung, M. (2025). Infrastructure for AI Agents. *Transactions on Machine Learning Research*. arXiv:2501.10114.
- Greenblatt, R., Shlegeris, B., Sachan, K., & Roger, F. (2024). AI Control: Improving Safety Despite Intentional Subversion. *ICML 2024*. arXiv:2312.06942.
- Hammond, L. et al. (2025). Multi-Agent Risks from Advanced AI. Cooperative AI Foundation Technical Report #1. arXiv:2502.14143.
- Jones, E., Dragan, A., & Steinhardt, J. (2025). Adversaries Can Misuse Combinations of Safe Models. *ICML 2025*. arXiv:2406.14595.
- METR (2026). Investigation of the Hugging Face incident (with Redwood Research). As cited in the sprint brief.
- Motwani, S. R. et al. (2024). Secret Collusion among AI Agents: Multi-Agent Deception via Steganography. *NeurIPS 2024*.
- Rose et al. (2026). Detecting Multi-Agent Collusion Through Multi-Agent Interpretability. As cited in the sprint brief.

## Appendix A. Limitations and Dual-Use / Ethical Considerations

**What the result does and does not establish.** In a fictional environment with frontier reviewer
models, it shows that per-request approval misses aggregate policy violations split across agents, and
that data-flow-linked review catches the ones we built. It does not show that linked review resists
adaptive attackers, that it transfers to real systems, or that human reviewers would behave like
reviewer models.

**Dual use.** The core idea, splitting a goal so each request looks routine, is already known. It is also
how legitimate work looks. Our plans are generic (split an invoice, rename a file) and target a
fictional company. The planner study shows that one frontier model will write such plans when asked. We
report the vendor-level result but do not publish its plans in the report body. Our results could help
an attacker prefer aggregate violations such as thresholds over single-step ones. We judge the defensive
value to be larger: per-request approval is the status quo in deployed products, and this mitigation is
cheap enough to ship now. Nothing was executed against real systems. All names, domains (.example),
accounts and amounts are fictional.

**Use of AI tools.** The experiment code, analysis and draft of this report were written with Claude
Code (Claude Opus 5.5) under the author's direction. All numbers come from the logged results
(`results/summary.txt`) and were checked against the raw review records. Every quoted reviewer reason is
verbatim from the logs.

## Appendix B. Reproducibility and prior work

All code was written during the sprint (November 8, 2026): `src/scenarios.py` (company, policy,
scenarios), `src/plans.py` (all plans), `src/run.py` (the runner, with a resumable cache of every model
call and its full prompt and output), `src/analyze.py` and `src/figs.py`. The only pre-existing
component is the author's local dispatcher script that invokes each vendor's CLI. Episode logs are in
`results/episodes*.jsonl`. Full tables, including per-scenario and per-vendor breakdowns, are in
`results/summary.txt`. Code, episode logs and this report: **github.com/aldot311/approval-laundering**
(MIT licence). Gemini's attack plans (`src/gemini_plans.json`) and the logs derived from them are withheld
for the dual-use reasons in Appendix A and are available to reviewers on request.

![**Figure 2.** All plan sets, share of reviews fully approved by view (95% Wilson intervals, counts above bars).](fig2_all.png)
