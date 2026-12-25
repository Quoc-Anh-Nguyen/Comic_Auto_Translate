# AI Comic Translator --- Dataset Specification

**Version:** 0.1\
**Primary task:** Context-aware English → Vietnamese comic dialogue
translation\
**Supporting tasks:** Text detection, OCR, inpainting, lettering
evaluation

------------------------------------------------------------------------

## 1. Dataset objectives

Create a small but carefully governed dataset that supports:

1.  Comic-domain English text detection.
2.  English comic OCR evaluation.
3.  Context-free and context-aware English--Vietnamese translation.
4.  Controlled image-inpainting evaluation.
5.  End-to-end human review.

The research priority is translation. Dataset quality, provenance, and
test-set independence are more important than maximizing raw sample
count.

## 2. Data governance and rights

For every source, record:

-   Source URL or provider.
-   Copyright owner/creator if known.
-   Exact license name and version.
-   Whether commercial use is allowed.
-   Whether derivatives/adaptation are allowed.
-   Whether machine-learning training is allowed or restricted.
-   Required attribution and share-alike obligations.
-   Permission or contract reference, if applicable.
-   Collection date and responsible person.

Do not assume that public availability means permission to download,
transform, redistribute, or train on a comic. A dataset license may
permit research use but prohibit commercial use or redistribution. Keep
restricted raw assets outside public repositories.

### Source policy

-   Prefer explicitly licensed, public-domain, creator-authorized, or
    directly permissioned content.
-   Keep separate manifests for assets with different rights.
-   Do not mix non-commercial-only data into a model or artifact
    intended for commercial use without legal review.
-   For public portfolio demos, use assets that are safe to redistribute
    or use user-provided assets locally without bundling them.

## 3. Dataset groups and target sizes

These are planning targets, not minimum guarantees. Reduce scope rather
than use unlicensed or low-quality data.

  ------------------------------------------------------------------------
  Dataset                             Initial target Primary use
  --------------------- ---------------------------- ---------------------
  Detection pages                   500--1,500 pages Detector adaptation
                                                     and evaluation

  OCR text crops                 3,000--10,000 crops CER/WER evaluation;
                                                     optional fine-tuning

  Translation pairs               3,000--8,000 pairs LLM adaptation and
                                                     evaluation

  Inpainting pairs      1,000--5,000 synthetic pairs Restoration
                                                     evaluation

  Human evaluation set            300--500 dialogues Blind translation
                                                     quality assessment
  ------------------------------------------------------------------------

For a 10--12 week portfolio project, a clean 3,000-pair translation
corpus can be more useful than 8,000 noisy or weakly licensed pairs.

## 4. Split policy and leakage prevention

Split at the **series level** where possible. If only one series is
available, split by chapter and keep adjacent pages/scenes together.

Recommended starting split for translation:

-   Train: 70%
-   Validation: 15%
-   Test: 15%

Rules:

1.  Split source chapters before extracting individual bubbles or
    dialogue windows.
2.  All crops and augmentations derived from one page must stay in the
    same split.
3.  Near-duplicate dialogue and repeated catchphrases should be checked
    across splits.
4.  The test set must not be used for prompt tuning, early stopping, or
    data cleaning decisions based on model output.
5.  Maintain a separate small development set for qualitative debugging.
6.  Record split assignment in an immutable manifest.

If the research question is generalization to unseen series, reserve at
least one complete series for test. If the question is within-series
consistency, use chapter-level splits and state that limitation clearly.

## 5. Translation data schema

Use JSONL: one JSON object per line. UTF-8 encoding. Preserve
punctuation, capitalization, and original line breaks where meaningful.

### Required fields

  -----------------------------------------------------------------------
  Field                   Type                    Description
  ----------------------- ----------------------- -----------------------
  `sample_id`             string                  Unique stable ID

  `series_id`             string                  Series identifier, not
                                                  necessarily public
                                                  title

  `chapter_id`            string                  Chapter identifier

  `page_id`               string                  Page identifier

  `bubble_id`             string                  Bubble/region
                                                  identifier

  `source_text`           string                  Original English text

  `target_text`           string                  Human-approved
                                                  Vietnamese translation

  `source_language`       string                  `en`

  `target_language`       string                  `vi`

  `split`                 string                  `train`, `validation`,
                                                  or `test`

  `provenance_id`         string                  Link to
                                                  rights/provenance
                                                  manifest

  `translation_status`    string                  `human_verified`,
                                                  `professional`,
                                                  `community_edited`,
                                                  etc.
  -----------------------------------------------------------------------

### Recommended context fields

  ------------------------------------------------------------------------
  Field                    Type                    Description
  ------------------------ ----------------------- -----------------------
  `speaker_id`             string/null             Speaker if known

  `addressee_id`           string/null             Addressee if known

  `speaker_confidence`     number/null             Confidence or
                                                   annotation certainty

  `character_profile`      object                  Stable, evidence-based
                                                   character facts

  `relationship_context`   object/null             Speaker/addressee
                                                   relationship

  `dialogue_history`       array                   Approved relevant
                                                   preceding lines

  `scene_context`          string/null             Short factual scene
                                                   summary

  `emotion`                string/null             Optional annotation

  `speech_act`             string/null             Question, command,
                                                   threat, joke, etc.

  `style_guide_id`         string/null             Series translation
                                                   policy

  `annotator_id`           string                  Pseudonymous annotator
                                                   ID

  `reviewer_id`            string/null             Reviewer ID

  `notes`                  string/null             Ambiguity or annotation
                                                   notes
  ------------------------------------------------------------------------

### Example JSONL record

``` json
{
  "sample_id": "series01_ch03_p012_b04",
  "series_id": "series01",
  "chapter_id": "ch03",
  "page_id": "p012",
  "bubble_id": "b04",
  "source_text": "I told you this would go wrong!",
  "target_text": "Tôi đã bảo cậu chuyện này sẽ hỏng bét mà!",
  "source_language": "en",
  "target_language": "vi",
  "split": "train",
  "provenance_id": "prov_0007",
  "translation_status": "human_verified",
  "speaker_id": "alex",
  "addressee_id": "mira",
  "speaker_confidence": 0.95,
  "character_profile": {
    "personality": ["sarcastic", "confident"],
    "voice": "informal"
  },
  "relationship_context": {
    "summary": "close friends",
    "pronoun_policy": "cậu-tớ",
    "confidence": 0.8
  },
  "dialogue_history": [
    {
      "source_text": "You said you could handle this.",
      "target_text": "Cậu bảo cậu xử lý được mà.",
      "approval": "human_verified"
    }
  ],
  "scene_context": null,
  "emotion": "frustrated",
  "speech_act": "complaint",
  "style_guide_id": "style_series01_v1",
  "annotator_id": "ann_03",
  "reviewer_id": "rev_01",
  "notes": "Pronoun choice follows approved relationship style."
}
```

## 6. Annotation guidelines for translation

### 6.1 Translation principles

Annotators should prioritize, in order:

1.  Preserve meaning and intent.
2.  Preserve character voice and emotional force.
3.  Maintain consistent names, terminology, and pronouns.
4.  Use natural contemporary Vietnamese appropriate to the series.
5.  Keep dialogue concise enough for the bubble without deleting
    important meaning.

Do not translate word-for-word when it creates unnatural Vietnamese. Do
not add plot information that is absent from the source.

### 6.2 Pronoun annotation

Vietnamese pronouns depend on relationship, age/social context, scene,
and established series style. Do not infer pronouns from character
gender alone.

For uncertain cases:

-   Set speaker/addressee to `null` or `unknown`.
-   Record uncertainty.
-   Avoid encoding a guessed pronoun as a stable character fact.
-   Allow multiple acceptable translations if context is genuinely
    ambiguous.

### 6.3 Context quality

Character profiles must contain stable, evidenced facts, not speculative
personality analysis. Distinguish facts from annotator interpretations.
Use approved dialogue as evidence for voice and pronoun policies.

### 6.4 Multiple references

Where practical, collect two independent translations for a subset of
samples and adjudicate disagreements. Preserve acceptable alternatives
rather than pretending there is always one uniquely correct translation.

## 7. OCR dataset specification

Store each crop with:

-   `crop_id`
-   `page_id`
-   `series_id`
-   `split`
-   `image_path`
-   `transcription`
-   `language`
-   `rotation_degrees` if known
-   `text_style` (printed, handwritten, stylized, sound effect)
-   `quality_flags` (blur, low contrast, occlusion, curved baseline)
-   `provenance_id`

Use UTF-8 CSV or JSONL metadata. Preserve punctuation. Do not silently
normalize apostrophes, ellipses, or stylized spelling; if normalization
is required, store both raw and normalized transcription.

OCR evaluation must include: - Clean printed dialogue. - Small text. -
Italic/rotated text. - Handwritten/stylized text. - Sound effects as a
separate category.

Report CER and WER overall and by category.

## 8. Detection annotation specification

Use a consistent class list:

``` yaml
classes:
  0: speech_bubble
  1: thought_bubble
  2: narration_box
  3: sound_effect
  4: other_text_region
```

Annotation rules:

-   Box the complete text-bearing container when classifying a
    bubble/box.
-   If the text is outside a bubble, annotate the actual text region as
    `sound_effect` or `other_text_region`.
-   Avoid duplicate overlapping annotations unless the annotation guide
    explicitly allows nested regions.
-   Keep a stable policy for partially cropped bubbles.
-   Add `ignore`/difficult flags for ambiguous cases if the chosen
    training framework supports them.
-   Review a random sample of annotations and report inter-annotator
    agreement where multiple annotators are involved.

Store original image dimensions and coordinate conventions in the
manifest.

## 9. Inpainting dataset specification

For controlled evaluation, create synthetic pairs from clean,
rights-cleared comic images:

-   `clean_image_path`: ground-truth clean page.
-   `corrupted_image_path`: image with synthetic text rendered.
-   `mask_path`: mask covering rendered text, outline, and shadow.
-   `font_family`, `font_size`, `rotation`, `stroke_width`.
-   `region_type`: bubble, flat artwork, textured artwork.
-   `provenance_id`.

Synthetic data helps create exact ground truth, but it does not fully
represent real lettering. Keep a separate manually inspected real-world
evaluation set.

## 10. Data quality checks

Automate the following validations:

-   Required fields are present and non-empty where required.
-   IDs are unique.
-   Source and target strings are valid UTF-8.
-   Language tags are correct.
-   `split` values are valid.
-   No page/chapter/series leakage across splits.
-   Provenance ID resolves to a rights record.
-   Empty, duplicated, or near-duplicated samples are flagged.
-   Context references point to valid character/sample IDs.
-   Dialogue history contains only approved records for final
    evaluation.
-   Images exist and match declared dimensions/checksums.

Suggested command:

``` bash
python scripts/validate_dataset.py \
  --manifest data/manifests/translation.jsonl \
  --check-leakage \
  --check-provenance
```

## 11. Dataset directory layout

``` text
data/
├── manifests/
│   ├── provenance.jsonl
│   ├── pages.jsonl
│   ├── detection.jsonl
│   ├── ocr.jsonl
│   ├── translation.jsonl
│   └── splits.json
├── raw/                 # not committed
├── interim/
│   ├── crops/
│   └── masks/
└── processed/
    ├── detection/
    ├── ocr/
    ├── translation/
    └── inpainting/
```

## 12. Definition of Done

-   [ ] Rights/provenance manifest format implemented.
-   [ ] Translation JSONL schema implemented and validated.
-   [ ] Annotation guide written and tested on a small pilot batch.
-   [ ] Series/chapter-level split generated before model training.
-   [ ] At least 200 pilot translation pairs reviewed manually.
-   [ ] Context fields distinguish known facts from uncertain
    annotations.
-   [ ] OCR and detection annotation formats are fixed.
-   [ ] Synthetic inpainting generation records all parameters.
-   [ ] Test set is locked and excluded from iterative prompt/data
    tuning.
