"""src/llm/ollama_client.py — Interface to local Ollama LLM."""
import json
import time
from .prompts import SYSTEM_PROMPT, USER_TEMPLATE

try:
    import ollama
    OLLAMA_OK = True
except ImportError:
    OLLAMA_OK = False

def ask_llm(context: dict, model: str = "mistral", batch_size: int = 10) -> dict:
    if not OLLAMA_OK:
        print("  ⚠ ollama not installed: pip install ollama")
        return {}

    evidence = context["statistical_evidence"]
    print(f"  Querying local {model} for {len(evidence)} links (batch={batch_size})...")

    results = {}
    for i in range(0, len(evidence), batch_size):
        batch = evidence[i:i+batch_size]
        nb = i//batch_size + 1
        total = (len(evidence)+batch_size-1)//batch_size
        print(f"    Batch {nb}/{total}...", end=" ", flush=True)
        t0 = time.time()

        var_reg = {k: f"{v['role']}|{v['unit']}|{v['range']}"
                   for k, v in context["variable_registry"].items()}
        prompt = USER_TEMPLATE.format(
            plant_name=context["plant_name"],
            plant_description=context["plant_description"],
            variable_registry=json.dumps(var_reg, indent=2),
            evidence=json.dumps(batch, indent=2),
        )
        try:
            resp = ollama.chat(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user",   "content": prompt},
                ],
                options={"temperature": 0.1, "num_predict": 2000},
            )
            raw = resp["message"]["content"].strip()
            if "```json" in raw: raw = raw.split("```json")[1].split("```")[0]
            elif "```"   in raw: raw = raw.split("```")[1].split("```")[0]
            parsed = json.loads(raw.strip())
            for link in parsed.get("causal_links", []):
                key = (link.get("cause"), link.get("effect"))
                results[key] = link
            print(f"✓ {round(time.time()-t0,1)}s  ({len(parsed.get('causal_links',[]))} assessed)")
        except json.JSONDecodeError as e:
            print(f"⚠ JSON error: {e}")
        except Exception as e:
            print(f"⚠ LLM error: {e}")

    print(f"  LLM assessed {len(results)} links")
    return results
