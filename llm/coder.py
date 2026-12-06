import re
import ollama


class Coder:

  def __init__(self, model="qwen2.5-coder:14b"):
    self.model = model

  def generate_code(self, user_prompt, plan, files, run_dir, metadata=None):
    prompt = f"""
Tu es un Data Scientist expert en Python.

CONSIGNES STRICTES :
1. Retourne UNIQUEMENT du code Python exécutable.
2. Pas de balises Markdown (PAS de ```python, PAS de ```).
3. Pour charger les CSV, utilise TOUJOURS : `pd.read_csv(filepath, sep=None, engine='python')`.
4. Avant de calculer des corrélations (.corr()), filtre TOUJOURS les colonnes numériques avec `df.select_dtypes(include=['number'])`.
5. RÈGLE CRITIQUE POUR LES SAUVEGARDES : 
   Tous les fichiers générés (images, HTML, CSV, logs) doivent IMPÉRATIVEMENT être sauvegardés DANS LE DOSSIER DE SORTIE fourni.
   Utilise `pathlib.Path` pour construire les chemins, par exemple :
   `output_dir = Path(r"{run_dir}")`
   `fig.write_html(output_dir / "heatmap.html")`
# Dans llm/coder.py (dans la section CONSIGNES STRICTES) :

6. SÉCURITÉ PANDAS : 
   - N'utilise JAMAIS `df.append()`, cette méthode est supprimée dans Pandas 2+.
   - Utilise `pd.concat([df1, df2])` pour combiner des DataFrames.
   - Pour les corrélations multi-fichiers, calcule les corrélations fichier par fichier et stocke-les dans un dictionnaire.
7. GESTION DES CSV & ENCODAGE :
   Pour charger les fichiers CSV, gère systématiquement l'encodage pour éviter les erreurs 'UnicodeDecodeError'.
   Utilise : `pd.read_csv(filepath, sep=None, engine='python', encoding='latin1')` 
   ou `encoding='utf-8'` avec un fallback en cas d'erreur.
8. RÈGLE STRICTE VISUALISATIONS & SAUVEGARDE :
   - Si tu utilises PLOTLY : sauvegarde en HTML avec `fig.write_html(output_dir / "nom.html")`.
   - Si tu utilises MATPLOTLIB / SEABORN : sauvegarde OBLIGATOIREMENT en PNG avec `plt.savefig(output_dir / "nom.png")`.
   - Ne passe JAMAIS une extension '.html' à `plt.savefig()`.

FICHIERS SOURCES :
{files}

METADONNÉES :
{metadata}

PLAN À SUIVRE :
{plan}

DOSSIER DE SORTIE D'EXÉCUTION (À UTILISER OBLIGATOIREMENT) :
{run_dir}

MISSION :
{user_prompt}
"""

    response = ollama.chat(
        model=self.model,
        messages=[{"role": "user", "content": prompt}],
    )

    code = response["message"]["content"]
    code = re.sub(r"```python", "", code, flags=re.IGNORECASE)
    code = code.replace("```", "").strip()

    return code