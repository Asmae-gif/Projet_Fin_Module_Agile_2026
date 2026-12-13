from pathlib import Path
from huggingface_hub import hf_hub_download

ROOT = Path(__file__).resolve().parent
REPO = 'saidimn/ids-cnn-cicids2017'
FILES = ['cnn1d_binary.pth', 'cnn1d_attacks_only.pth', 'scaler.pkl', 'label_encoder_attacks.pkl', 'README.md']
for name in FILES:
    path = hf_hub_download(repo_id=REPO, filename=name, local_dir=ROOT / 'models')
    print(f'OK: {name} ({Path(path).stat().st_size} octets)')
print('Telechargement termine. Aucun entrainement ni chargement pickle effectue.')
