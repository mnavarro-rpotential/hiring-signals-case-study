# Databricks notebook source
# Labels normalized job titles (Beacon title_norm) as AI / not AI with an LLM.
# Run by hand; it is not part of the job. Needs LLM_API_KEY.

# COMMAND ----------
PROMPT_V3 = """Is the following job title an AI role? Answer Yes or No.
Title: {title}"""

# COMMAND ----------
import datetime as dt, hashlib, os, pandas as pd
from llm_client import complete   # team wrapper around the LLM API; retries on timeout

def run(titles, prompt, model, prompt_version, run_id):
    rows = []
    for t in titles:
        resp = complete(model=model, prompt=prompt.format(title=t), temperature=1.0)
        rows.append(dict(run_id=run_id, title_norm=t, model=model, prompt_version=prompt_version,
                         raw_output=resp, generated_at=dt.datetime.utcnow(),
                         input_hash=hashlib.sha1((t + prompt).encode()).hexdigest()[:12]))
    out = f"/Volumes/main/hiring_signals/landing/llm_title_labels/run_id={run_id}/labels.parquet"
    pd.DataFrame(rows).to_parquet(out)
