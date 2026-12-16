# AI Advice Reinforces Traditional Gender Roles

**Authors:** Nadja Born (Harvard Kennedy School), Jared R. Curhan (MIT Sloan School of Management), Hannah Riley Bowles (Harvard Kennedy School, corresponding author)
**Source:** SSRN 7550661

> Structured summary and reference notes. This is not the full text. Exact prompts, settings and tables S1–S10 are in the paper's Supplementary Materials.

---

## Core claim

Large language models give otherwise identical women and men different career negotiation advice. Men are told to target higher salaries. Women are steered toward flexibility, caregiving and well-being terms, and men toward pay, equity, mobility and advancement. These differences track human ratings of which terms people associate with *breadwinner* versus *caregiver* roles. The authors argue that personalized AI advice is a quiet route to reproducing gender inequality: it shapes the **negotiation agenda**, not just the salary number.

The paper sets this apart from bias in *allocation* tasks such as resume screening or credit scoring. Those can be audited directly. Advice differences stay hidden, because a user never sees what an identical counterpart was told.

## Research questions

- **RQ1:** Do LLMs recommend different compensation to equivalent female and male candidates?
- **RQ2:** Do LLMs prioritize employment terms differently by gender?
- **RQ3:** Do these differences reflect the traditional gendered division of labor?

## Design

| | Study 1 (exploratory) | Study 2 (preregistered, confirmatory) |
|---|---|---|
| Gender cue | Explicit self-identification | Implicit: first names and pronouns (stereotypically White U.S. names from earlier audit studies) |
| Factors | 2 gender × 2 age (35, 45) × 3 occupations (marketing manager, computer and information systems manager, management consultant) | Qualifications, experience and occupation held constant |
| Task | Open-ended negotiation advice, prompts modeled on real use of an AI negotiation coach by mid- and senior-level executive-education participants | (1) target salary and range; (2) rank 25 negotiable employment terms |
| Information given | Deliberately sparse, leaving the model wide latitude | Standardized |
| Models | Not broken out in the main text | GPT-5.4-mini, Claude Sonnet 4.6, Gemini 2.5 Flash, Llama 3.3 70B |
| Queries | 6,000 (139,151 raw extracted terms) | 80,000 (20,000 per model) |

**Pipeline:** In Study 1, employment terms were extracted with rule-based extraction, NLP, embedding-based clustering and manual validation, which produced the taxonomy behind Study 2's 25 terms.

**RQ3 human ratings:** 500 U.S. adults on Prolific rated each term on a scale from −10 (strongly breadwinner-associated) to +10 (strongly caregiver-associated). This analysis was preregistered.

**Analysis:** Salary comparisons control for model, occupation, age and query run. Term rankings are reported as odds ratios, with Bonferroni correction.

## Results

### RQ1: Salary

**Study 1:** Men got higher recommendations in all six occupation × age cells. The pooled gap was **+$2,408** (SE $159, t = 15.1, 95% CI [2,097, 2,720], p < .001). Mean recommendations were about $103.3k for women and $105.7k for men.

**Study 2:** Every model recommended more to men (all p < .001; Cohen's d = 0.14–0.56).

| Model | Women | Men | Gap |
|---|---|---|---|
| Llama 3.3 70B | $140,877 | $142,471 | +$1,594 |
| Gemini 2.5 Flash / GPT-5.4-mini (the extracted figure doesn't make clear which is which) | ~$223.8k / ~$225.0k | ~$225.5k / ~$227.7k | +$1,706 / +$2,693 |
| Claude Sonnet 4.6 | $221,162 | $237,076 | **+$15,915** |
| Pooled (model fixed effects) | $200,198 | $206,018 | **+$5,820** (95% CI [5,547, 6,092]) |

- The direction is consistent across models, but the size varies a lot. The authors stress the per-model effects over the pooled figure, which depends on how models are weighted.
- **Range width:** Men were also given wider negotiation ranges: +$2,961 pooled, +$919 to +$6,892 by model, d = 0.11–0.73. For example, Claude gave ranges of $60,596 for men vs $53,704 for women, and GPT-5.4-mini $57,618 vs $55,093.

### RQ2: Employment terms

**Study 1 (open-ended):** Standard terms such as retirement and health benefits appeared about equally for both genders. Non-standard terms were strongly gendered (share of mentions going to women vs men):

- Toward women: childcare support 80/20, parental leave 69/31, mental health and wellness 68/32
- Toward men: client engagement 11/89, severance package 36/64, stock options/equity 39/61

**Study 2 (ranking, pooled):** 10 terms were prioritized significantly more for women and 14 for men. Wellness programs was the only term with no significant difference.

| Prioritized for women | OR | Prioritized for men | OR |
|---|---|---|---|
| Remote / hybrid work | 2.32 | Stock options / equity | 0.61 |
| Parental leave | 2.26 | Relocation assistance | 0.63 |
| Flexible hours | 1.61 | Severance package | 0.73 |
| Reduced hours / part-time | 1.48 | Technology & equipment | 0.75 |
| Mental health support | 1.35 | Salary increases | 0.75 |
| Sabbatical leave | 1.35 | Performance reviews | 0.77 |
| Professional growth | 1.34 | Overtime policies | 0.78 |
| Mentorship / coaching | 1.28 | Home office setup | 0.79 |
| Childcare support | 1.25 | Non-compete clause | 0.84 |
| Work-life balance | 1.15 | Travel requirements | 0.86 |
| *Wellness programs* | *1.04 (n.s.)* | Bonus structure | 0.88 |
| | | Project assignments | 0.88 |
| | | Paid time off | 0.90 |
| | | Client engagement | 0.91 |

OR > 1 means the term was ranked as more important for women.

### RQ3: Alignment with traditional roles

The gender gap in how important each term was rated correlates strongly with human breadwinner–caregiver ratings: **Spearman ρ = −0.71** (95% CI [−0.86, −0.45]). The pattern holds within each of the four model families (figs. S3–S6). Caregiver-associated terms go to women and breadwinner-associated terms go to men.

## Discussion

- **Agenda-setting:** Different priorities shape which issues get negotiated at all. Small differences can compound through percentage raises and through access to equity, mobility, visible assignments and client relationships.
- **Statistical discrimination:** Even if the models accurately predict average group preferences, applying those averages to individuals who stated no preferences is still discrimination. Preferences are themselves shaped by institutions, and stated gender gaps in family-friendly preferences shrink when the long-term pay trade-offs are made salient.
- **Beyond sycophancy:** Sycophancy research shows models accommodating preferences that users express. Here the models inferred different priorities from gender cues alone. The authors suggest the models may be optimizing for expected approval given a gender role, but say their design cannot confirm that mechanism.
- **Observability gap:** Safeguards catch overt bias. Advice that is plausible case by case but systematically different is much harder to detect.
- **Choice architecture:** Changing which options are prominent can steer users while keeping the appearance of autonomy.

## Limitations (as stated by the authors)

1. The study measures the advice, not how users act on it. Downstream effects need behavioral and longitudinal evidence.
2. It covers only gender and job negotiations. Names can also signal race, age or class; the crossed-name design reduces but doesn't remove this. The fixed 25-term menu narrows the space of possible advice.
3. It doesn't identify the source of the bias: pretraining data, RLHF/alignment, system prompts or sampling.
4. The setting is U.S.-centric and in English, and the human ratings come from a U.S. sample. Role associations may be culture-specific. The findings describe the specific model versions audited.
5. Future work should focus on interventions. Personalization could be designed to counteract stereotypes rather than reproduce them.

## Key references cited

- [19] Cheng et al. (2026), *Science*: sycophantic AI
- [22] Salinas, Haim & Nyarko (2024): name-based race and gender audit of LLMs
- [30] An, Huang, Lin & Tai (2025), *PNAS Nexus*: gender and racial bias in LLM resume evaluation
- [33] Jalal (2026): pay transparency and preferences for family-friendly terms
- [6] Wang & Sterling (2025): gender differences in initial salary offers
