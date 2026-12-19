from pathlib import Path
import shutil
import pandas as pd

demo = Path("demo")
data = Path("tests/data")
data.mkdir(parents=True, exist_ok=True)

shutil.copy(demo / "demo_mixte_sans_label.csv", data)
shutil.copy(demo / "demo_invalide.csv", data)

df = pd.read_csv(demo / "demo_mixte_sans_label.csv")
df.head(15).to_csv(data / "demo_petit.csv", index=False)
pd.concat([df] * 10).to_csv(data / "demo_trop_gros.csv", index=False)

(data / "vide.csv").write_text("")
(data / "pas_un_csv.txt").write_text("bonjour, ceci n'est pas un CSV")
print("Fichiers créés dans", data)