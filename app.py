from llm.coder import Coder
from llm.critic import Critic
from llm.planner import Planner
from memory.conversation_memory import ConversationMemory
from tools.dataset_explorer import DatasetExplorer
from tools.execute_python import PythonExecutor
from tools.load_files import LoadFiles
from tools.save_artifact import SaveArtifact

MAX_RETRIES = 3


def main():
  memory = ConversationMemory()

  files = LoadFiles.get_files()

  # Exploration des métadonnées des fichiers
  metadata = DatasetExplorer.load_workspace("workspace")

  print("=== METADATAS DÉTECTÉES ===")
  print(metadata)

  user_prompt = """
    Analyse tous les fichiers présents dans le workspace.

    Produis :
    - statistiques descriptives
    - valeurs manquantes
    - corrélations
    - heatmap
    - histogrammes

    Utilise Plotly.
    Sauvegarde tous les résultats et visualisations dans le dossier de sortie.
    """

  # Création du dossier de run
  run_dir = SaveArtifact.create_run()

  # Phase 1 : planification (avec injection des metadata)
  planner = Planner()
  plan = planner.create_plan(
      user_prompt=user_prompt, files=files, metadata=metadata
  )

  print("\n================ PLAN ================\n")
  print(plan)

  SaveArtifact.save_text(run_dir, "plan.txt", plan)

  # Phase 2 : génération du code (avec injection des metadata)
  coder = Coder()
  code = coder.generate_code(
      user_prompt=user_prompt,
      plan=plan,
      files=files,
      metadata=metadata,
      run_dir=run_dir,
  )

  critic = Critic()
  success = False
  final_result = None

  # Phase 3 : boucle agentique d'exécution / correction
  for attempt in range(MAX_RETRIES):
    print(f"\n========== Tentative {attempt + 1} ==========\n")

    script_path = SaveArtifact.save_code(
        run_dir=run_dir, code=code, filename=f"generated_code_v{attempt + 1}.py"
    )

    result = PythonExecutor.run(str(script_path))
    final_result = result

    if result["success"]:
      success = True
      print("\n✅ EXECUTION REUSSIE")

      SaveArtifact.save_log(
          run_dir=run_dir, content=result["stdout"], filename="stdout.log"
      )

      memory.add(
          {"type": "success", "observation": result["stdout"]}
      )
      break

    print("\n❌ EXECUTION EN ECHEC")
    print(result["stderr"])

    SaveArtifact.save_log(
        run_dir=run_dir,
        content=result["stderr"],
        filename=f"error_attempt_{attempt + 1}.log",
    )

    memory.add(
        {"type": "error", "observation": result["stderr"]}
    )

    # Appel au Critic avec tous les arguments requis
    code = critic.fix_code(
        current_code=code,
        error_message=result["stderr"],
        plan=plan,
        files=files,
        metadata=metadata,
    )

  # Phase 4 : rapport final
  if not success:
    print("\n❌ ECHEC APRES PLUSIEURS TENTATIVES")
    SaveArtifact.save_text(run_dir, "final_status.txt", "FAILED")
    return

  print("\n✅ RUN TERMINE AVEC SUCCÈS")
  SaveArtifact.save_text(run_dir, "final_status.txt", "SUCCESS")

  report = f"""# Rapport Agent DS

## Prompt utilisateur :
{user_prompt}

## Fichiers :
{files}

## Plan :
{plan}

## Résultat Exécution :
{final_result['stdout']}
"""

  SaveArtifact.save_text(run_dir, "report.md", report)
  print(f"\nArtifacts sauvegardés dans : {run_dir}")


if __name__ == "__main__":
  main()