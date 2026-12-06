import os
from pathlib import Path
import shutil
import streamlit as st

# Imports de ton agent
from llm.coder import Coder
from llm.critic import Critic
from llm.planner import Planner
from memory.conversation_memory import ConversationMemory
from tools.dataset_explorer import DatasetExplorer
from tools.execute_python import PythonExecutor
from tools.load_files import LoadFiles
from tools.save_artifact import SaveArtifact

# Configuration de la page Streamlit
st.set_page_config(
    page_title="DS/AI Agent Studio",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 Autonomous Data Science Agent")
st.markdown(
    "Téléverse tes jeux de données, décris ton besoin et laisse l'agent"
    " analyser et coder pour toi."
)

# Dossier du workspace
WORKSPACE_DIR = Path("workspace")
WORKSPACE_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------
# BARRE LATÉRALE : Téléversement de fichiers (Drag & Drop)
# ---------------------------------------------------------
with st.sidebar:
  st.header("📂 Gestion du Workspace")

  # Option pour vider le workspace avant un nouveau run
  if st.button("🗑️ Vider le workspace", type="secondary"):
    for file_path in WORKSPACE_DIR.glob("*"):
      if file_path.is_file():
        file_path.unlink()
    st.success("Workspace vidé !")
    st.rerun()

  # Composant File Uploader style ChatGPT/Claude
  uploaded_files = st.file_uploader(
      "Téléverse tes fichiers (CSV, XLSX, Parquet)",
      type=["csv", "xlsx", "xls", "parquet"],
      accept_multiple_files=True,
  )

  # Sauvegarde des fichiers téléversés dans workspace/
  if uploaded_files:
    for uploaded_file in uploaded_files:
      target_path = WORKSPACE_DIR / uploaded_file.name
      with open(target_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    st.success(f"{len(uploaded_files)} fichier(s) ajouté(s) !")

  st.divider()

  # Inspection des métadonnées des fichiers présents
  st.subheader("🔍 Fichiers Détectés")
  metadata = DatasetExplorer.load_workspace(WORKSPACE_DIR)

  if not metadata:
    st.info("Aucun fichier dans le workspace pour le moment.")
  else:
    for file_name, meta in metadata.items():
      with st.expander(f"📄 {file_name}"):
        if "error" in meta:
          st.error(meta["error"])
        else:
          st.write(f"**Shape :** {meta['shape']}")
          st.write("**Colonnes :**")
          st.json(meta["columns"])

# ---------------------------------------------------------
# ZONE PRINCIPALE : Prompt & Exécution
# ---------------------------------------------------------
user_prompt = st.text_area(
    "💬 Votre instruction pour l'Agent :",
    value="""Analyse tous les fichiers téléversés dans le workspace.

Produis :
- statistiques descriptives
- analyse des valeurs manquantes
- matrice de corrélation
- visualisations clés (distribution, boxplots)

Sauvegarde tous les graphiques interactifs en HTML.""",
    height=150,
)

if st.button("Lancer l'analyse", type="primary"):
  if not metadata:
    st.error(
        "Veuillez téléverser au moins un fichier dans la barre latérale avant de"
        " lancer l'agent."
    )
    st.stop()

  if not user_prompt.strip():
    st.warning("Veuillez saisir une consigne pour l'agent.")
    st.stop()

  # Initialisation du Run
  memory = ConversationMemory()
  files = LoadFiles.get_files()  # Récupère la liste des fichiers
  run_dir = SaveArtifact.create_run()

  st.info(f"Run créé : `{run_dir}`")

  # Phase 1 : Planification
  with st.status("🧠 Phase 1 : Planification...", expanded=True) as status:
    planner = Planner()
    plan = planner.create_plan(
        user_prompt=user_prompt, files=files, metadata=metadata
    )
    SaveArtifact.save_text(run_dir, "plan.txt", plan)
    st.markdown("### Plan généré par l'Agent :")
    st.markdown(plan)
    status.update(label="✅ Plan établi !", state="complete")

  # Phase 2 : Génération du code
  with st.status("💻 Phase 2 : Génération du script Python...", expanded=False):
    coder = Coder()
    code = coder.generate_code(
        user_prompt=user_prompt,
        plan=plan,
        files=files,
        metadata=metadata,
        run_dir=run_dir,
    )

  # Phase 3 : Boucle Agentique (Exécution & Correction)
  critic = Critic()
  max_retries = 3
  success = False

  st.subheader("⚙️ Exécution du Code & Auto-Correction")

  for attempt in range(max_retries):
    with st.expander(f"🔄 Tentative {attempt + 1}/{max_retries}", expanded=True):
      script_path = SaveArtifact.save_code(
          run_dir=run_dir,
          code=code,
          filename=f"generated_code_v{attempt + 1}.py",
      )

      st.code(code, language="python")
      result = PythonExecutor.run(str(script_path))

      if result["success"]:
        success = True
        st.success("✅ Script exécuté sans erreur !")
        SaveArtifact.save_log(run_dir, result["stdout"], "stdout.log")
        break
      else:
        st.error("❌ Erreur lors de l'exécution :")
        st.code(result["stderr"], language="bash")

        SaveArtifact.save_log(
            run_dir, result["stderr"], f"error_attempt_{attempt + 1}.log"
        )

        st.info("🧠 Le Critic analyse l'erreur et adapte le code...")
        code = critic.fix_code(
            current_code=code,
            error_message=result["stderr"],
            plan=plan,
            files=files,
            metadata=metadata,
        )

  # Phase 4 : Affichage des livrables
  if success:
    st.balloons()
    st.header("📊 Artifacts & Visualisations")

    # Lecture des fichiers HTML/PNG générés dans le dossier du run
    html_files = list(Path(run_dir).glob("*.html"))
    png_files = list(Path(run_dir).glob("*.png"))

    if html_files or png_files:
      cols = st.columns(2)
      col_idx = 0

      for html_file in html_files:
        with cols[col_idx % 2]:
          st.caption(f"📈 {html_file.name}")
          with open(html_file, "r", encoding="utf-8") as f:
            st.components.v1.html(f.read(), height=450, scrolling=True)
        col_idx += 1

      for img_file in png_files:
        with cols[col_idx % 2]:
          st.image(str(img_file), caption=img_file.name)
        col_idx += 1
    else:
      st.warning(
          "L'exécution est réussie mais aucune figure n'a été trouvée dans"
          " le dossier du run."
      )

    with st.expander("📄 Logs de sortie (stdout)"):
      st.text(result["stdout"])
  else:
    st.error(
        "❌ L'agent n'a pas réussi à exécuter le script après plusieurs"
        " tentatives."
    )