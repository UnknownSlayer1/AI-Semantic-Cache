# AI Semantic Cache

A Python prototype that reuses a stored answer when a new question is close to
an earlier question in embedding space.

## Request flow

1. Generate a 768-dimensional Gemini embedding for the question.
2. Query Supabase's `check_cache` RPC with that embedding and `max_distance=0.1`.
3. If a match exists, return its stored response and skip text generation.
4. Otherwise, request a Gemini answer and store the prompt, response and
   embedding in `semantic_cache`.

Cache hits still require an embedding request and database/network work. This
repository does not include measured latency, cost savings, or cache-quality
benchmarks. The appropriate distance threshold depends on the dataset and the
database function's distance metric.

## Run the prototype

Use a local Python environment and install `requirements.txt`. These dependency
versions are currently unpinned.

```sh
python -m venv .venv
# Activate the environment for your shell, then:
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and supply your own `GEMINI_API_KEY` and
`SUPABASE_SECRET_KEY`. Update `SUPABASE_URL` in `cache.py` to your own project URL.
Keep the Supabase secret key in a trusted local or server environment; do not
embed it in browser code or commit `.env`.

The external database setup is **not included**. Before running, provision your
own `semantic_cache` table with `prompt`, `response` and a 768-dimensional
`embedding`, plus a `check_cache(query_embedding, max_distance)` RPC that returns
matching rows containing `response`. Review database access controls for your
deployment. The model names in `cache.py` must also be available to your Gemini
account.

```sh
python cache.py
```

The script submits one sample question, prints the hit/miss result, and may
insert a new cache entry. Edit the final `ask_question(...)` call to try another
question. Live provider/database integration has not been verified as part of
publishing this source repository.
