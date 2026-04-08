"""
ULP — Script de diagnostic pour inspecter la structure des fichiers parquet LMSYS-Chat-1M
"""
import sys
import json
import pandas as pd
from pathlib import Path

data_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")

# Trouver le premier parquet
parquet_files = sorted(data_dir.glob("*.parquet"))
if not parquet_files:
    parquet_files = sorted(data_dir.glob("**/*.parquet"))

if not parquet_files:
    print("Aucun fichier .parquet trouvé")
    sys.exit(1)

print(f"Lecture de {parquet_files[0].name}...")
df = pd.read_parquet(parquet_files[0])

print(f"\n=== STRUCTURE DU DATAFRAME ===")
print(f"Shape : {df.shape}")
print(f"\nColonnes : {list(df.columns)}")
print(f"\nTypes :")
for col in df.columns:
    print(f"  {col}: {df[col].dtype}")

print(f"\n=== PREMIER ENREGISTREMENT ===")
row = df.iloc[0]
for col in df.columns:
    val = row[col]
    val_str = str(val)
    if len(val_str) > 300:
        val_str = val_str[:300] + "..."
    print(f"\n  [{col}] (type: {type(val).__name__})")
    print(f"    {val_str}")

# Inspecter le champ conversation en détail
print(f"\n=== DÉTAIL DU CHAMP 'conversation' ===")
conv = row.get("conversation", None)
if conv is None:
    print("  Pas de champ 'conversation'")
    # Chercher d'autres candidats
    for col in df.columns:
        val = row[col]
        if isinstance(val, (list, dict)):
            print(f"\n  Champ '{col}' est un {type(val).__name__}:")
            print(f"    {str(val)[:500]}")
else:
    print(f"  Type brut : {type(conv).__name__}")
    if isinstance(conv, str):
        print(f"  C'est une string, tentative de JSON parse...")
        try:
            parsed = json.loads(conv)
            print(f"  Parse OK ! Type parsé : {type(parsed).__name__}")
            if isinstance(parsed, list):
                print(f"  Longueur : {len(parsed)}")
                for i, item in enumerate(parsed[:3]):
                    print(f"  Item {i} : {str(item)[:200]}")
        except json.JSONDecodeError as e:
            print(f"  Erreur JSON : {e}")
            print(f"  Premiers 200 chars : {conv[:200]}")
    elif isinstance(conv, list):
        print(f"  C'est une liste de {len(conv)} éléments")
        for i, item in enumerate(conv[:3]):
            print(f"  Item {i} (type: {type(item).__name__}): {str(item)[:200]}")
    elif isinstance(conv, dict):
        print(f"  C'est un dict avec clés : {list(conv.keys())}")
    else:
        print(f"  Valeur : {str(conv)[:300]}")

# Vérifier quelques lignes supplémentaires
print(f"\n=== 5 PREMIÈRES VALEURS DU CHAMP 'conversation' ===")
for i in range(min(5, len(df))):
    conv = df.iloc[i].get("conversation", "N/A")
    conv_type = type(conv).__name__
    conv_preview = str(conv)[:150]
    print(f"  Row {i} [{conv_type}]: {conv_preview}...")
