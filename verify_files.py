from pathlib import Path
import hashlib
root = Path(__file__).resolve().parent / 'models'
files = ['cnn1d_binary.pth', 'cnn1d_attacks_only.pth', 'scaler.pkl', 'label_encoder_attacks.pkl']
ok = True
for name in files:
    p = root / name
    if not p.is_file() or p.stat().st_size == 0:
        print('MANQUANT:', name); ok = False; continue
    print('OK:', name, p.stat().st_size, 'octets', 'SHA256:', hashlib.sha256(p.read_bytes()).hexdigest())
print('Fichiers presents (integrite de reference et inference non validees).' if ok else 'Telechargement incomplet.')
raise SystemExit(0 if ok else 1)
