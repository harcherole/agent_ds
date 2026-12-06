import ollama


class Planner:

  def __init__(self, model="qwen2.5-coder:14b"):
    self.model = model

  def create_plan(self, user_prompt, files, metadata=None):
    prompt = f"""
Tu es un Senior Data Scientist.

FICHIERS DISPONIBLES :
{files}

METADONNÉES DES FICHIERS (Colonnes, Types, Structure) :
{metadata}

MISSION :
{user_prompt}

Découpe la mission en étapes claires et logiques.
Prends en compte la structure réelle des données (séparateurs CSV, colonnes numériques vs texte).

Format attendu :

ETAPE 1 :
...

ETAPE 2 :
...
"""

    response = ollama.chat(
        model=self.model,
        messages=[{"role": "user", "content": prompt}],
    )

    return response["message"]["content"]