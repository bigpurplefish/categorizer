# CLAUDE.md — Categorizer

Stage 2 of the pipeline (see root `garoppos/CLAUDE.md`). Reads collector JSON, assigns taxonomy, estimates weight, rewrites descriptions via Claude or OpenAI.

**Entry points:** `gui.py` (ttkbootstrap), `main.py` (CLI).

## Shared Docs (NEVER duplicate)

- Taxonomy hierarchy: `../shared-docs/PRODUCT_TAXONOMY.md`
- Voice/tone: `../shared-docs/VOICE_AND_TONE_GUIDELINES.md`
- Collector output schema: `../shared-docs/python/COLLECTOR_OUTPUT_FORMAT.md`
- Python standards: `/Users/moosemarketer/Code/shared-docs/python/` (PROJECT_STRUCTURE, GIT_WORKFLOW, LOGGING, GUI_DESIGN, GRAPHQL_OUTPUT, COMPLIANCE_CHECKLIST, PACKAGING_WEIGHT_REFERENCE)

Use Context7 MCP (`resolve-library-id` → `get-library-docs`) for `anthropic`, `openai`, `ttkbootstrap` API questions.

## Commands

| Task | Command |
|------|---------|
| GUI | `python3 gui.py` |
| CLI | `python3 main.py --input input/products.json --output output/enhanced.json --provider claude` |
| CLI + batch | `python3 main.py ... --provider openai --batch-mode` |
| Install core | `pip install -r requirements.txt` |
| Install + GUI | `pip install -r requirements-gui.txt` |
| Install + dev | `pip install -r requirements-dev.txt` |
| Tests | `pytest tests/ -v` |
| Coverage | `pytest tests/ --cov=src --cov-report=html` |
| Batch mode test | `python3 test_batch_mode.py --provider {openai\|claude} --batch-mode` |

Core deps: `anthropic>=0.18`, `openai>=1.0`, `requests>=2.28`. GUI adds `ttkbootstrap>=1.10`. Dev adds `pytest>=7.4`, `pytest-cov>=4.1`.

## Source Layout (`src/`)

| Module | Purpose |
|--------|---------|
| `ai_provider.py` | Abstract provider interface |
| `claude_api.py` | Anthropic implementation |
| `openai_api.py` | OpenAI implementation |
| `taxonomy_mapper.py` | Maps internal taxonomy → Shopify Standard Product Taxonomy |
| `taxonomy_search.py` | Shopify taxonomy search/matching |
| `embedding_manager.py` | Embedding-based similarity for taxonomy decisions |
| `product_utils.py` | Product manipulation helpers |
| `utils.py` | Misc utilities (image fns moved to upscaler) |
| `config.py` | Config + logging |
| `api/`, `config/`, `image/`, `processing/` | Subpackages |

Tests: `tests/test_ai_provider.py` (39), `test_taxonomy_search.py`, `test_utils.py` (27), `test_config.py`, `conftest.py`.

## Config (`config.json`)

- `AI_PROVIDER`: `"claude"` or `"openai"`
- Claude: `CLAUDE_API_KEY`, `CLAUDE_MODEL` (Sonnet 4.5, Opus 3.5, Sonnet 3.5, Haiku 3.5)
- OpenAI: `OPENAI_API_KEY`, `OPENAI_MODEL` (GPT-5, GPT-5 Mini/Nano, GPT-4o, GPT-4o Mini)
- Processing: `PROCESSING_MODE` (`skip`|`overwrite`), `START_RECORD`, `END_RECORD` (1-based, optional)
- Batch: `USE_BATCH_MODE`, `BATCH_COMPLETION_WINDOW` (default `"24h"`), `BATCH_POLL_INTERVAL` (default 60s)

## Output Enhancements

Adds to collector JSON: `product_type` (Department), `tags` (`[Category, Subcategory]`), rewritten `body_html`, `weight` (lb), `weight_unit: "lb"`, `metafields` (weight confidence + purchase options).

## AI Behavior

**Three-step processing per product:**
1. Taxonomy + weight + purchase-option analysis (1 call)
2. Description rewrite per voice/tone (1 call)
3. Collection description generation (as needed, 100 words, department tone)

**Batch Mode (50% savings):** Both providers support Batch API. Use for 10+ products when non-urgent. Avoid for 1–5 products (overhead). Not compatible with input-scoped taxonomy refresh.

**Taxonomy → Shopify mapping (semantic-first, context-aware):**
1. Extract rightmost term from internal category path
2. Validate full-path semantic context (type/customer/use-case) to reject wrong-context literal matches
3. Prefer semantic fit over exact term (e.g., "Pavers" → Home & Garden > Outdoor Living, NOT Heavy Machinery)
4. Confidence: `high` (term+context match), `medium` (context only), `low` (generic)

Rationale: "Pavers", "Collars", "Blocks" etc. are ambiguous; literal matching produces wrong taxonomy placement.

## Cache Files

- `product_taxonomy.json` — internal category → Shopify GID map
- `shopify_taxonomy_cache.json` — Shopify GitHub taxonomy, 30-day TTL
- `cache/taxonomy_mapping.json` — AI-generated mappings

## Force Refresh (GUI)

- **Force Refresh AI Cache**: re-run all products through AI (use after voice/tone or taxonomy changes)
- **Force Refresh Taxonomy Mapping (input-scoped)**: remaps ONLY categories present in current input (~5–10 vs 114 full set, ~80–95% cost savings). Auto-runs if cache missing/incomplete. Not supported in batch mode.
- **NEVER auto-maps all 114 categories** — even with deleted cache, only input-file categories get mapped (prevents accidental $0.10+ spends).

## Git Workflow

Automatic commit + push after significant changes. Use `feat:`/`fix:` prefixes, include Claude Code footer, don't ask for approval. Repo: https://github.com/bigpurplefish/categorizer
