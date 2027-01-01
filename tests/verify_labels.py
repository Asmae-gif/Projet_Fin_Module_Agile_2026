import re, sys
import httpx
import pandas as pd

df = pd.read_csv(sys.argv[1], encoding_errors="replace")
df.columns = df.columns.str.strip()
norm = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())

pred = []
for i in range(0, len(df), 100):
    part = df.iloc[i:i+100].to_csv(index=False)
    r = httpx.post("http://127.0.0.1:8000/predict/csv",
                   files={"file": ("part.csv", part, "text/csv")}, timeout=120)
    r.raise_for_status()
    pred += [p["attack_type"] for p in r.json()["predictions"]]

res = pd.DataFrame({"reel": df["Label"].map(norm), "predit": [norm(p) for p in pred]})
res["ok"] = res.reel == res.predit
print(f"Correct : {res.ok.sum()} / {len(res)}")
print(res.groupby("reel").ok.agg(["sum", "count"]))
print(res[~res.ok].groupby(["reel", "predit"]).size())