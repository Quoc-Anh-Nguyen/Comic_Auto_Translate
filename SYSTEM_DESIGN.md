# AI Comic Translator --- System Design

**Version:** 0.1\
**Sprint:** 0\
**Primary research focus:** Context-aware English → Vietnamese comic
translation\
**Product goal:** Portfolio-grade, human-in-the-loop comic localization
prototype\
**Timebox:** 10--12 weeks total; Sprint 0 is the first setup/design
sprint

------------------------------------------------------------------------

## 1. Product definition

Build a modular pipeline that accepts a comic page or chapter, detects
text-bearing regions, extracts English dialogue, translates it into
natural Vietnamese using character and dialogue context, removes the
source text, and renders Vietnamese lettering. A human editor can review
and correct every uncertain stage.

The primary research contribution is **context-aware comic
translation**. Detection, OCR, inpainting, and typesetting are
supporting capabilities and should initially use pretrained models or
deterministic algorithms unless evaluation identifies a clear domain
gap.

### In-scope for the first portfolio release

-   Input: individual PNG/JPEG pages; chapter-level ZIP support may
    follow.
-   English text detection and OCR.
-   Structured dialogue representation with speaker/context fields.
-   LLM translation baseline and parameter-efficient fine-tuning
    (LoRA/QLoRA).
-   Character memory and bounded dialogue-history retrieval.
-   Text-region masking and pretrained inpainting.
-   Vietnamese text layout and raster rendering.
-   Human review/editing of OCR, translation, masks, and lettering.
-   Reproducible experiments and an evaluation report.

### Explicitly out of scope for v1

-   Training a foundation model from scratch.
-   Fully autonomous speaker identification when visual evidence is
    ambiguous.
-   Guaranteed preservation of every complex background after
    inpainting.
-   Real-time video/comic translation.
-   Commercial distribution of copyrighted comic content without the
    necessary rights.

------------------------------------------------------------------------

## 2. Quality goals and design principles

1.  **Translation quality first:** allocate the largest research effort
    to translation data, evaluation, and controlled experiments.
2.  **Modular boundaries:** each stage has a stable input/output schema
    and can be replaced independently.
3.  **Human review by design:** low-confidence OCR, uncertain speaker
    attribution, and poor layout are flagged, not silently accepted.
4.  **Reproducibility:** pin model revisions, package versions, data
    manifests, random seeds, and experiment configs.
5.  **Data provenance:** every sample records source,
    license/permission, collection date, and transformations.
6.  **No train/test leakage:** split by series or chapter before
    generating crops, dialogue windows, or synthetic derivatives.
7.  **Graceful degradation:** a translation can still be reviewed if
    inpainting or lettering fails.

------------------------------------------------------------------------

## 3. High-level architecture

``` text
                 ┌──────────────────────────────┐
                 │ Upload page / chapter archive│
                 └──────────────┬───────────────┘
                                │
                      Validate / normalize
                                │
                 ┌──────────────▼───────────────┐
                 │ Page + asset registry        │
                 │ IDs, dimensions, provenance │
                 └──────────────┬───────────────┘
                                │
            ┌───────────────────▼───────────────────┐
            │ Perception pipeline                  │
            │ detector → region crop → OCR          │
            │ reading order / manual correction     │
            └───────────────────┬───────────────────┘
                                │
            ┌───────────────────▼───────────────────┐
            │ Dialogue assembly                    │
            │ bubble grouping, speaker, order,      │
            │ page/chapter context                  │
            └───────────────────┬───────────────────┘
                                │
            ┌───────────────────▼───────────────────┐
            │ Context manager                      │
            │ character profiles + relationship    │
            │ facts + relevant dialogue retrieval  │
            └───────────────────┬───────────────────┘
                                │
            ┌───────────────────▼───────────────────┐
            │ Translation service                  │
            │ prompt baseline / fine-tuned adapter │
            │ constrained structured output       │
            └───────────────────┬───────────────────┘
                                │
                 ┌──────────────▼───────────────┐
                 │ Translation review          │
                 │ edit / approve / alternatives│
                 └──────────────┬───────────────┘
                                │
            ┌───────────────────▼───────────────────┐
            │ Rendering pipeline                   │
            │ text mask → inpainting → typesetting │
            └───────────────────┬───────────────────┘
                                │
                 ┌──────────────▼───────────────┐
                 │ Export PNG / page bundle     │
                 │ + editable project metadata │
                 └──────────────────────────────┘
```

### Recommended implementation choices

  -----------------------------------------------------------------------
  Concern                 Initial choice          Reason
  ----------------------- ----------------------- -----------------------
  Language                Python 3.11             Broad ML ecosystem

  Model training          PyTorch                 Detection and LLM
                                                  fine-tuning

  LLM adaptation          Transformers + PEFT +   LoRA/QLoRA workflows
                          TRL                     

  Quantization            bitsandbytes where      Lower VRAM requirement
                          compatible              

  OCR                     PaddleOCR baseline      Strong practical OCR
                                                  pipeline

  Detection               one maintained detector Fine-tune only after
                          implementation          baseline

  Inpainting              pretrained LaMa         Avoid unnecessary
                          implementation          training in v1

  Image operations        OpenCV + Pillow         Masks, crops,
                                                  compositing, fonts

  API                     FastAPI                 Lightweight Python
                                                  inference API

  UI                      React / Next.js         Review-oriented editor

  Metadata DB             SQLite for local MVP;   Keep v1 simple
                          PostgreSQL if           
                          multi-user              

  Experiment tracking     MLflow or Weights &     Metrics, configs,
                          Biases                  artifacts

  Data versioning         DVC or immutable        Dataset reproducibility
                          manifests               

  Packaging               Docker                  Reproducible
                                                  environment
  -----------------------------------------------------------------------

Do not force all components into one Python environment if PaddleOCR and
the chosen PyTorch/CUDA stack conflict. Use separate containers or
lockfiles for OCR, training, and API services.

------------------------------------------------------------------------

## 4. Service boundaries and contracts

Use a versioned JSON contract between modules. Coordinates are pixel
coordinates on the original page, with `[x1, y1, x2, y2]` and origin at
the top-left. Preserve original page dimensions and record any resize
transform.

### 4.1 Page record

``` json
{
  "schema_version": "1.0",
  "project_id": "project_001",
  "series_id": "series_001",
  "chapter_id": "chapter_001",
  "page_id": "page_001",
  "image": {
    "path": "assets/page_001.png",
    "width": 1600,
    "height": 2400,
    "sha256": "..."
  },
  "provenance": {
    "source": "licensed_dataset_or_user_upload",
    "license": "record_exact_license",
    "permission_notes": "..."
  },
  "elements": []
}
```

### 4.2 Text element record

``` json
{
  "element_id": "page_001_element_001",
  "type": "speech_bubble",
  "bbox_xyxy": [120, 150, 450, 320],
  "polygon": null,
  "reading_order": 1,
  "ocr": {
    "source_text": "What are you doing?",
    "confidence": 0.96,
    "engine": "ocr_model_name",
    "needs_review": false
  },
  "dialogue": {
    "speaker_id": "character_alex",
    "addressee_id": "character_mira",
    "emotion": "confused",
    "speech_act": "question",
    "source_text": "What are you doing?",
    "translation": null,
    "translation_status": "not_translated"
  },
  "mask_path": null,
  "layout": {
    "font_family": null,
    "font_size": null,
    "alignment": "center"
  },
  "review": {
    "status": "pending",
    "edited_by_human": false
  }
}
```

### 4.3 Translation request/response

Request:

``` json
{
  "task": "comic_en_vi_translation",
  "source_text": "I told you this would go wrong!",
  "speaker_id": "character_alex",
  "addressee_id": "character_mira",
  "character_profile": {
    "personality": ["sarcastic", "confident"],
    "voice": "informal"
  },
  "relationship": {
    "summary": "close friends",
    "pronoun_policy": "use tao-may only when supported by approved series style guide"
  },
  "relevant_history": [
    {
      "source_text": "You said you could handle this.",
      "approved_translation": "Cậu bảo cậu xử lý được mà."
    }
  ],
  "style_guide": {
    "locale": "vi-VN",
    "naturalness": "high",
    "preserve_meaning": true,
    "avoid_overexplaining": true
  },
  "constraints": {
    "max_characters": 70,
    "return_alternatives": 2
  }
}
```

Response:

``` json
{
  "translation": "Tôi đã bảo cậu chuyện này sẽ hỏng bét mà!",
  "alternatives": [
    "Đã bảo chuyện này sẽ không ổn mà!",
    "Tôi nói trước rồi, kiểu gì cũng hỏng việc!"
  ],
  "notes": [],
  "uncertainties": [],
  "needs_human_review": false
}
```

Treat `max_characters` as a soft layout constraint, not permission to
omit meaning. If no faithful translation fits, return a review flag.

------------------------------------------------------------------------

## 5. Translation context design

Do not send the entire chapter history to the LLM. Build a compact,
explicit context package:

-   **Stable character facts:** name, known personality, recurring
    speech traits.
-   **Relationship facts:** relationship between speaker and addressee,
    confidence/source.
-   **Series style guide:** approved pronouns, names, honorific policy,
    terminology.
-   **Relevant history:** a small set of approved preceding/following
    lines where available.
-   **Current scene:** page summary or scene notes only if reliable.
-   **Uncertainty:** mark unknown speaker/addressee instead of guessing.

### Context retrieval policy

1.  Retrieve by speaker and addressee IDs.
2.  Prefer human-approved translations over model-generated ones.
3.  Retrieve recent dialogue from the same relationship/scene.
4.  Apply a token budget; prioritize stable facts and relevant examples.
5.  Never treat uncertain speaker attribution as ground truth.
6.  Log exactly which context records were used for every prediction.

### Character memory schema

``` json
{
  "character_id": "character_alex",
  "canonical_name": "Alex",
  "aliases": ["Alexander"],
  "traits": ["sarcastic", "confident"],
  "voice_description": "short, informal, occasionally sarcastic",
  "pronoun_preferences": [
    {
      "addressee_id": "character_mira",
      "pronouns": "cậu-tớ",
      "confidence": 0.75,
      "evidence": ["approved_dialogue_014"]
    }
  ],
  "terminology": {},
  "last_updated": "YYYY-MM-DD"
}
```

Pronoun policy should be evidence-based and editable. Vietnamese
pronouns are context-sensitive; do not infer them from character gender
alone.

------------------------------------------------------------------------

## 6. Human-in-the-loop workflow

The editor must allow the user to:

1.  Correct detected region boundaries.
2.  Correct OCR text.
3.  Set or change speaker/addressee.
4.  Edit character profile and pronoun policy.
5.  Compare translation alternatives.
6.  Approve or edit the translation.
7.  Edit text masks and inpainting results.
8.  Change font, size, line breaks, and alignment.
9.  Export final image and an editable project JSON.

Store raw model output separately from human-approved output. Human
corrections are valuable labels, but they should not automatically enter
training data until reviewed for quality and rights.

### Review triggers

-   OCR confidence below a configurable threshold.
-   Empty or malformed OCR output.
-   Unknown speaker where pronoun choice matters.
-   Contradictory character memory.
-   Translation output fails schema validation.
-   Text does not fit bubble at minimum allowed font size.
-   Inpainting produces visible artifacts.

------------------------------------------------------------------------

## 7. API outline

Initial endpoints:

  Method   Endpoint                              Purpose
  -------- ------------------------------------- ---------------------
  POST     `/api/v1/projects`                    Create project
  POST     `/api/v1/pages`                       Upload page
  POST     `/api/v1/pages/{page_id}/detect`      Run detection
  POST     `/api/v1/pages/{page_id}/ocr`         Run OCR
  POST     `/api/v1/pages/{page_id}/translate`   Translate dialogue
  PATCH    `/api/v1/elements/{element_id}`       Save human edits
  POST     `/api/v1/pages/{page_id}/render`      Clean and typeset
  GET      `/api/v1/pages/{page_id}`             Retrieve page state
  GET      `/api/v1/health`                      Health check

Long-running tasks should return a job ID and status rather than
blocking an HTTP request. For a single-user MVP, a simple background
worker is sufficient; introduce a queue only when required.

------------------------------------------------------------------------

## 8. Observability and reproducibility

For each inference/training run, log:

-   `run_id`, timestamp, git commit.
-   Model name, exact revision, adapter version.
-   Config hash and random seed.
-   Dataset manifest/version.
-   Input asset hash.
-   OCR output and confidence.
-   Context record IDs used.
-   Raw translation and final approved translation.
-   Latency and peak VRAM where available.
-   Human edits and review outcome.

Never log credentials or private user content to a public tracking
workspace. Use anonymized IDs and access controls.

------------------------------------------------------------------------

## 9. Repository structure

``` text
ai-comic-translator/
├── README.md
├── pyproject.toml
├── .env.example
├── configs/
│   ├── detection/
│   ├── ocr/
│   ├── translation/
│   └── rendering/
├── data/
│   ├── manifests/
│   ├── raw/                 # ignored by git
│   ├── interim/             # ignored by git
│   └── processed/           # ignored by git
├── schemas/
│   ├── page.schema.json
│   └── translation.schema.json
├── src/
│   ├── detection/
│   ├── ocr/
│   ├── translation/
│   ├── context/
│   ├── inpainting/
│   ├── typesetting/
│   ├── pipeline/
│   └── api/
├── scripts/
│   ├── validate_manifest.py
│   ├── build_translation_dataset.py
│   └── run_page.py
├── experiments/
│   ├── exp01_prompt_baseline/
│   ├── exp02_lora_no_context/
│   └── exp03_lora_context/
├── evaluations/
├── tests/
├── artifacts/               # ignored by git
└── docker/
```

------------------------------------------------------------------------

## 10. Definition of Done for Sprint 0

-   [ ] Repository created with documented setup.
-   [ ] Python/CUDA/container compatibility tested on the selected cloud
    GPU.
-   [ ] Page and translation JSON schemas committed.
-   [ ] Dataset provenance and license fields are mandatory.
-   [ ] Train/validation/test split policy documented before data
    collection.
-   [ ] Translation evaluation rubric drafted.
-   [ ] Baseline model shortlist recorded with exact license and
    revision checks pending.
-   [ ] One sample page can pass through a mocked pipeline using the
    agreed contracts.
-   [ ] Experiment tracking can record a dummy run.
-   [ ] No copyrighted or restricted dataset is assumed to be reusable
    without checking its terms.
