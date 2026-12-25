# AI Comic Translator --- Experiment Plan

**Version:** 0.1\
**Primary research question:** Does explicit character and dialogue
context improve English → Vietnamese comic translation compared with
context-free translation and prompt-only baselines?\
**Project type:** Portfolio research prototype\
**Target duration:** 10--12 weeks

------------------------------------------------------------------------

## 1. Research questions and hypotheses

### RQ1 --- Domain adaptation

Does fine-tuning a multilingual instruction LLM on comic-style
English--Vietnamese dialogue improve translation quality over the same
base model with prompting alone?

-   **H1:** Fine-tuning improves human-rated adequacy, naturalness, and
    comic-style suitability on an unseen test split.

### RQ2 --- Context contribution

Does adding speaker, addressee, relationship, character voice, and
relevant dialogue history improve translation consistency?

-   **H2:** Context-aware fine-tuning improves pronoun consistency and
    character-voice ratings over context-free fine-tuning.

### RQ3 --- Context retrieval

Does a compact, curated context package perform as well as or better
than a longer raw dialogue history?

-   **H3:** Selective retrieval of approved character facts and relevant
    dialogue can improve quality while reducing prompt length and
    irrelevant context.

### RQ4 --- End-to-end usability

How much human correction is needed to produce an acceptable localized
page?

-   **H4:** The human-in-the-loop workflow reduces editing effort
    compared with fully manual localization, without hiding uncertain
    model outputs.

------------------------------------------------------------------------

## 2. Experimental conditions

Keep the base model, decoding settings, test samples, and output format
fixed wherever possible.

  -------------------------------------------------------------------------
  ID                System            Training          Context
  ----------------- ----------------- ----------------- -------------------
  E0                General           None              None
                    translation                         
                    baseline or fixed                   
                    reference system                    

  E1                Selected base     None              Current dialogue
                    LLM +                               only
                    standardized                        
                    prompt                              

  E2                Same base LLM +   Fine-tuned        No
                    LoRA/QLoRA                          character/history
                    adapter                             context

  E3                Same base LLM +   Fine-tuned        Character +
                    LoRA/QLoRA                          relationship +
                    adapter                             approved history

  E4                E3 with retrieval Fine-tuned        Retrieved context
                    ablation                            with selected
                                                        fields removed
  -------------------------------------------------------------------------

E0 is optional if a suitable, reproducible baseline is available. E1--E3
are the core experiments. E4 is an ablation, not a mandatory full
training run if time is constrained.

### Fair-comparison rules

-   Same held-out test set.
-   Same base model revision for E1--E4.
-   Same decoding parameters (temperature, top-p, max output tokens).
-   Same translation instructions except for the context fields under
    test.
-   No test-set examples in training, prompt examples, or retrieval
    memory.
-   Record exact prompt templates and context records.
-   Use deterministic decoding for the primary benchmark where
    supported; optionally run a small robustness sample with non-zero
    temperature.

------------------------------------------------------------------------

## 3. Model selection protocol

Do not choose a base model solely by parameter count. Shortlist two or
three open-weight multilingual instruction models that:

-   Have a license compatible with the intended portfolio/demo.
-   Support English and Vietnamese adequately.
-   Work with the chosen Transformers/PEFT stack.
-   Fit 4-bit QLoRA on the available GPU.
-   Have a documented model revision and tokenizer.
-   Do not impose unacceptable usage or redistribution conditions.

Before training, run a pilot benchmark of 100--200 development examples.
Select one model based on: 1. Vietnamese fluency. 2. Meaning
preservation. 3. Ability to follow structured output. 4.
Inference/training cost. 5. License and reproducibility.

Record the exact model ID, commit/revision, tokenizer revision, and
license in `configs/translation/model_card.yaml`.

------------------------------------------------------------------------

## 4. Fine-tuning configuration

Initial QLoRA starting point; adjust only after a short pilot and record
all changes.

``` yaml
base_model: "SELECTED_MODEL_ID"
revision: "PINNED_REVISION"
task: "causal_lm_instruction_finetuning"

quantization:
  load_in_4bit: true
  quant_type: "nf4"
  double_quant: true
  compute_dtype: "bfloat16"  # use fp16 if hardware/software requires

lora:
  r: 16
  alpha: 32
  dropout: 0.05
  target_modules: "model-specific; inspect architecture"

training:
  learning_rate: 0.0001
  num_train_epochs: 2
  per_device_train_batch_size: 1
  gradient_accumulation_steps: 8
  max_seq_length: 2048
  warmup_ratio: 0.03
  weight_decay: 0.01
  lr_scheduler_type: "cosine"
  logging_steps: 10
  save_strategy: "epoch"
  evaluation_strategy: "steps"
  seed: 42
  gradient_checkpointing: true

generation:
  do_sample: false
  max_new_tokens: 160
```

Important: - `target_modules` differs by architecture; inspect the model
before configuring LoRA. - Check that the selected GPU supports the
chosen BF16 path. - Run a 50--100-step smoke test before a full run. -
Save adapter, tokenizer/config metadata, training logs, and exact
dataset manifest hash. - Use early stopping or select checkpoints using
validation metrics, never test metrics. - Do not assume the listed
learning rate/sequence length is optimal; run a small controlled pilot.

### Dataset formatting

Use one consistent instruction format for E2 and E3. The only
substantive difference should be the context content.

Example E3 input:

``` text
Task: Translate the comic dialogue from English into natural Vietnamese.

Series style guide:
- Use natural, concise Vietnamese.
- Preserve the speaker's intent and emotional tone.
- Do not add plot details.

Speaker: Alex
Voice: informal, sarcastic, confident
Addressee: Mira
Relationship: close friends
Approved pronoun guidance: cậu-tớ
Relevant approved history:
- EN: You said you could handle this.
- VI: Cậu bảo cậu xử lý được mà.

Current English dialogue:
I told you this would go wrong!

Return JSON:
{"translation": "...", "alternatives": [], "review_notes": []}
```

For E2, remove the character/relationship/history block while preserving
the same task instruction and output schema.

------------------------------------------------------------------------

## 5. Evaluation protocol

### 5.1 Automatic metrics

Use multiple metrics; none alone captures comic translation quality.

  -----------------------------------------------------------------------
  Metric                  What it measures        Use
  ----------------------- ----------------------- -----------------------
  chrF / chrF++           Character n-gram        Useful for
                          similarity              morphologically rich
                                                  Vietnamese text

  BLEU                    N-gram overlap          Report as a
                                                  legacy/reference metric

  COMET                   Learned translation     Use if language
                          quality estimate        pair/model support is
                                                  suitable

  Exact schema validity   Output format           Required for pipeline
                          correctness             

  Pronoun consistency     Agreement with approved Custom metric
  rate                    style guide             

  Name/term consistency   Consistency with        Custom metric
                          glossary                

  Length/overflow rate    Fit within bubble       Rendering metric
  -----------------------------------------------------------------------

For COMET, verify the selected checkpoint's language coverage and
license. If it is weak for English--Vietnamese, do not present its score
as definitive; prioritize human evaluation.

### 5.2 Human evaluation

Use a blind evaluation set of 300--500 dialogues if feasible. If
resources are limited, 150--200 carefully sampled items are better than
an unreviewed large set.

For each output, ask at least two Vietnamese-fluent evaluators to score:

  -----------------------------------------------------------------------
  Dimension               Scale                   Guidance
  ----------------------- ----------------------- -----------------------
  Adequacy                1--5                    Is the original meaning
                                                  preserved?

  Naturalness             1--5                    Does it sound like
                                                  natural Vietnamese
                                                  dialogue?

  Character voice         1--5                    Does it fit the
                                                  speaker?

  Context consistency     1--5                    Are pronouns, names,
                                                  and references
                                                  consistent?

  Emotional fidelity      1--5                    Is the tone/intent
                                                  preserved?
  -----------------------------------------------------------------------

Randomize and blind system labels. Provide annotators with the necessary
context, but do not reveal which model generated the translation.
Measure inter-rater agreement (e.g., weighted Cohen's kappa for two
raters, or an appropriate multi-rater statistic). Adjudicate major
disagreements.

### 5.3 Primary endpoint

Pre-register one primary outcome to avoid cherry-picking. Recommended:

**Mean human-rated context consistency score**, comparing E3 against E2
on the locked test set.

Secondary outcomes: - Adequacy. - Naturalness. - Character voice. -
chrF. - Pronoun consistency. - Output schema validity. - Inference
latency.

Report confidence intervals or paired bootstrap intervals. Use paired
comparisons because each system translates the same source samples.

------------------------------------------------------------------------

## 6. Ablation studies

Run the following ablations on E3 if time and data allow:

  -----------------------------------------------------------------------
  Ablation                Context removed         Question
  ----------------------- ----------------------- -----------------------
  A1                      Character               Does voice information
                          personality/voice       matter?

  A2                      Relationship/pronoun    Does relationship
                          policy                  context improve
                                                  pronouns?

  A3                      Dialogue history        Does local history add
                                                  value?

  A4                      Retrieved context, use  Does retrieval quality
                          fixed generic context   matter?
  -----------------------------------------------------------------------

Do not change multiple factors simultaneously in a way that makes
attribution impossible. Keep a clear experiment matrix.

------------------------------------------------------------------------

## 7. Error analysis taxonomy

Label a sample with one or more error categories:

-   `meaning_omission`
-   `meaning_addition`
-   `idiom_literal_translation`
-   `unnatural_vietnamese`
-   `wrong_pronoun`
-   `inconsistent_pronoun`
-   `wrong_speaker`
-   `wrong_addressee`
-   `character_voice_mismatch`
-   `emotion_mismatch`
-   `name_or_term_inconsistency`
-   `context_misuse`
-   `hallucinated_context`
-   `output_format_error`
-   `too_long_for_bubble`

For each category, report frequency and include a few anonymized
examples that you have rights to show.

------------------------------------------------------------------------

## 8. Supporting module evaluation

The portfolio should show that the full pipeline works, but supporting
modules do not need the same research depth as translation.

  -----------------------------------------------------------------------
  Module                              Evaluation
  ----------------------------------- -----------------------------------
  Detection                           mAP50, mAP50-95, per-class
                                      precision/recall

  OCR                                 CER, WER, category-wise error

  Inpainting                          PSNR/SSIM/LPIPS on synthetic
                                      pairs + visual review on real
                                      examples

  Typesetting                         Overflow rate, minimum-font
                                      fallback rate, human correction
                                      rate

  End-to-end                          Successful pages, review time,
                                      processing time, failure categories
  -----------------------------------------------------------------------

For image restoration, full-reference metrics are valid only when a true
clean ground-truth image exists. Do not compute PSNR/SSIM against
unrelated or manually altered images.

------------------------------------------------------------------------

## 9. Compute budget and run plan

Use a modest cloud GPU first (e.g., 24GB VRAM class) and scale up only
if the pilot demonstrates a memory or throughput bottleneck.

Suggested allocation, to be refined after a benchmark:

  Workload                                   GPU hours
  -------------------------------------- -------------
  Detection fine-tuning and evaluation          15--25
  OCR benchmarking/optional adaptation           5--15
  Translation pilot and E2/E3 training          30--60
  Translation inference/evaluation              10--20
  Inpainting and end-to-end tests               10--15
  Debugging/re-runs reserve                     20--30
  **Planning total**                       **90--165**

Cloud prices vary by provider, region, supply, storage, and instance
type. Record actual billed hours and storage charges. Shut down idle
instances and checkpoint to persistent storage before stopping a pod.

------------------------------------------------------------------------

## 10. 12-week execution schedule

  -----------------------------------------------------------------------
  Week                    Work                    Exit criterion
  ----------------------- ----------------------- -----------------------
  1                       Repo, environment,      Reproducible
                          schemas, source/license environment and
                          audit                   provenance schema

  2                       Pilot annotation,       200 reviewed pairs;
                          translation guideline,  locked split policy
                          split plan              

  3                       Detection baseline and  Detector metrics and
                          fine-tuning             error analysis

  4                       OCR baseline, crop      OCR report and usable
                          pipeline, mask          intermediate JSON
                          prototype               

  5                       Select base LLM, build  Reproducible baseline
                          E1 prompt baseline      on dev set

  6                       Build context records   Adapter checkpoint and
                          and train E2            validation report

  7                       Train E3 with context   Adapter checkpoint and
                                                  validation report

  8                       Locked evaluation and   Paired E2/E3 results
                          human review            

  9                       Inpainting +            One page rendered
                          typesetting integration end-to-end

  10                      Review UI and API       Human can edit OCR,
                                                  translation, and layout

  11                      Full pipeline testing   Demo set processed;
                          and error analysis      failures categorized

  12                      Final report, model     Reproducible portfolio
                          card, demo, repository  release
                          cleanup                 
  -----------------------------------------------------------------------

If data collection slips, reduce the number of series or annotation
volume; do not eliminate the locked test set or human evaluation.

------------------------------------------------------------------------

## 11. Go/no-go gates

### Gate 1 --- End of Week 2

Proceed to fine-tuning only if: - Translation schema is stable. -
Rights/provenance are recorded. - At least 200 pilot pairs are manually
reviewed. - Split strategy prevents leakage.

Otherwise, spend the next few days fixing data quality.

### Gate 2 --- End of Week 5

Proceed with one base model only if: - It can generate valid Vietnamese
outputs. - It fits the available inference setup. - Its license is
compatible with the portfolio. - The baseline has been recorded.

### Gate 3 --- End of Week 8

Claim a context-aware improvement only if: - E2 and E3 use the same test
set. - Human evaluation is blind and paired. - Results show a meaningful
improvement with uncertainty reported. - No test leakage is detected.

If E3 does not improve, report the negative result and analyze which
context fields were noisy or unhelpful.

### Gate 4 --- End of Week 12

Release the portfolio demo only if: - One page can complete the
pipeline. - Human review is possible at uncertain stages. - Known
limitations are documented. - Demo assets have suitable usage rights. -
Setup instructions work from a clean environment.

------------------------------------------------------------------------

## 12. Final portfolio deliverables

-   Source repository with modular code.
-   Dataset schema, annotation guide, and rights/provenance manifest
    template.
-   Reproducible training configs and experiment logs.
-   Fine-tuned LoRA adapter if its base model license permits
    redistribution.
-   Model card documenting intended use, limitations, data, and license.
-   Evaluation report with E1/E2/E3 comparisons and human ratings.
-   End-to-end demo with rights-cleared sample pages.
-   Short technical write-up explaining architecture and research
    findings.

The portfolio should clearly distinguish measured results from targets
and should disclose any data or model licensing restrictions.
