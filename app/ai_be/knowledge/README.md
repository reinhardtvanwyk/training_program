# Knowledge base

Drop research papers, coaching methodology notes, program-design
instructions, and sports nutrition guidelines here as `.txt` or `.md` files.
Subfolders are supported.

At startup (or first request), all files here are chunked, embedded, and
loaded into a single in-memory FAISS index (see `src/agent/knowledge_base.py`).
Both agents retrieve from the same index but with different queries:
- The training program agent (`src/agent/program_generator.py`) retrieves
  program-design/periodization content.
- The nutrition agent (`src/agent/nutrition_generator.py`) retrieves
  nutrition-specific content (fueling, hydration, macros) filtered by the
  client's program type and planned training intensity.

Keep training-methodology and nutrition-methodology files reasonably
distinguishable (e.g. by filename or a `nutrition/` subfolder) so retrieval
for each agent stays relevant.
