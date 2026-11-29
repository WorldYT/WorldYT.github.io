#!/tmp/ep25/venv/bin/python3
# headroom-test: real payloads an agent reads -> headroom.compress() (default config, offline) -> tokens before/after
import json, os, sys, warnings; warnings.filterwarnings("ignore"); os.environ.setdefault("HEADROOM_OFFLINE", "1")
from headroom import compress
from headroom.providers.openai_compatible import OpenAICompatibleTokenCounter
tok = OpenAICompatibleTokenCounter(model="gpt-5.6"); D = "/tmp/ep25/"
cases = [("issues (30)", json.dumps(json.load(open(D+"issues.json")))), ("crash log", open(D+"render.log").read()),
         ("contributors", json.dumps(json.load(open(D+"contributors.json")))), ("commits (50)", json.dumps(json.load(open(D+"commits.json"))))]
TB = TA = 0
for name, content in cases:
    msgs = [{"role": "system", "content": "You are a helpful assistant."}, {"role": "user", "content": "Analyse the tool output and answer."},
            {"role": "tool", "tool_call_id": "call_0", "content": content}]
    out = [m for m in compress(msgs, model="gpt-5.6").messages if m["role"] == "tool"][0]["content"]
    b, a = tok.count_text(content), tok.count_text(out); TB += b; TA += a
    print(f"{name:13}{b:>7,} ->{a:>7,}{100*(b-a)/b:>4.0f}%", flush=True)
    if "_rows_offloaded" in out: print("  -> " + out.split("<<ccr:")[1].split()[1].split("_")[0] + " of 50 commits hidden", flush=True)
print(f"{'TOTAL':13}{TB:>7,} ->{TA:>7,}{100*(TB-TA)/TB:>4.0f}%")
