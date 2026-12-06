import re
import ollama


class Critic:

  def __init__(self, model="qwen2.5-coder:14b"):
    self.model = model

  def fix_code(
      self, current_code, error_message, plan, files=None, metadata=None
  ):
    prompt = f"""
Le script Python suivant a échoué ou contient une mauvaise gestion des fichiers.

CODE D'ORIGINE :
{current_code}

MESSAGE D'ERREUR :
{error_message}

STRUCTURE DES DONNÉES :
{metadata}

CONSIGNES DE CORRECTION :
1. Corrige l'erreur d'exécution.
2. S'assure que TOUTES les sauvegardes de figures ou données pointent bien vers le dossier du run en utilisant `Path(run_dir) / "fichier.ext"`.
3. Retourne UNIQUEMENT du code Python valide, sans texte d'explication ni Markdown.
4. Si l'erreur mentionne `AttributeError: 'DataFrame' object has no attribute 'append'`, remplace l'utilisation de `.append()` par `pd.concat([...])` ou par une gestion via des listes/dictionnaires Python.
5. Si l'erreur mentionne `UnicodeDecodeError`, ajoute l'argument `encoding='latin1'` (ou `encoding='iso-8859-1'`) dans l'appel à `pd.read_csv()`.
6. Si l'erreur contient `ValueError: Format 'html' is not supported`, remplace `plt.savefig('...html')` par `plt.savefig('...png')` (pour Matplotlib/Seaborn) ou migre le graphique vers Plotly avec `fig.write_html('...html')`.
"""

    response = ollama.chat(
        model=self.model,
        messages=[{"role": "user", "content": prompt}],
    )

    fixed_code = response["message"]["content"]
    fixed_code = re.sub(r"```python", "", fixed_code, flags=re.IGNORECASE)
    fixed_code = fixed_code.replace("```", "").strip()

    return fixed_code