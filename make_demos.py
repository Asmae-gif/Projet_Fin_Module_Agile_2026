import pandas as pd
from pathlib import Path

SRC = Path(r"C:\Users\PC\Downloads\MachineLearningCSV\MachineLearningCVE")
OUT = Path(r"C:\Users\PC\Downloads\Projet_Fin_Module_Agile_2026\demo")
OUT.mkdir(exist_ok=True)

parts = []
for f in sorted(SRC.glob("*.csv")):
    df = pd.read_csv(f, encoding="latin-1")
    df.columns = df.columns.str.strip()
    for label, grp in df.groupby("Label"):
        parts.append(grp.sample(min(len(grp), 25), random_state=42))
    print("lu :", f.name, len(df))

mix = pd.concat(parts).sample(frac=1, random_state=42)
print(mix["Label"].value_counts())

mix.to_csv(OUT / "demo_mixte_avec_label.csv", index=False)
mix.drop(columns=["Label"]).to_csv(OUT / "demo_mixte_sans_label.csv", index=False)

# CSV invalide pour tester l'erreur 400 (seulement 5 colonnes)
mix.drop(columns=["Label"]).iloc[:, :5].head(20).to_csv(OUT / "demo_invalide.csv", index=False)
print("OK ->", OUT)