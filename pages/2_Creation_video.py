
import re
import tempfile
from pathlib import Path

import streamlit as st
from gemini_api import generer_script_video
from youtube_api import upload_video

st.set_page_config(
    page_title="Création vidéo IA",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Création de vidéos avec l'IA")
st.write("Transforme une idée en projet de vidéo courte avec Gemini.")

st.divider()

sujet = st.text_area(
    "Quel est le sujet de ta vidéo ?",
    placeholder="Exemple : 5 astuces pour mieux jouer à Roblox..."
)

col1, col2, col3 = st.columns(3)

with col1:
    plateforme = st.selectbox(
        "Plateforme",
        ["YouTube Shorts", "TikTok", "Instagram Reels"]
    )

with col2:
    duree = st.select_slider(
        "Durée souhaitée",
        options=[15, 30, 45, 60],
        value=30
    )

with col3:
    ton = st.selectbox(
        "Style de narration",
        ["Dynamique", "Humoristique", "Professionnel", "Éducatif"]
    )

st.divider()

if st.button("✨ Générer mon script", type="primary"):
    if not sujet.strip():
        st.warning("Écris d'abord un sujet.")
    else:
        try:
            with st.spinner("Gemini prépare ton scénario..."):
                script = generer_script_video(
                    sujet=sujet,
                    plateforme=plateforme,
                    duree=duree,
                    ton=ton
                )

            st.session_state["script_video"] = script
            st.success("Ton scénario est prêt !")

        except Exception as erreur:
            st.error(str(erreur))

if "script_video" in st.session_state:
    st.subheader("📝 Ton scénario")
    st.markdown(st.session_state["script_video"])

    st.download_button(
        "📥 Télécharger le scénario",
        data=st.session_state["script_video"],
        file_name="mon_script_video.md",
        mime="text/markdown"
    )


# ---------- PUBLICATION SUR YOUTUBE ----------

def extraire_section(script, numero):
    """Récupère le texte d'une section '# N. ...' du scénario Gemini."""
    if not script:
        return ""

    motif = rf"#+\s*{numero}\.[^\n]*\n(.*?)(?=\n#+\s*\d+\.|\Z)"
    trouve = re.search(motif, script, re.S)

    return trouve.group(1).strip() if trouve else ""


st.divider()
st.header("📤 Publier sur YouTube")

script = st.session_state.get("script_video", "")
titre_propose = extraire_section(script, 1).strip("*# \n")
description_proposee = extraire_section(script, 6)
hashtags_proposes = extraire_section(script, 7)

if hashtags_proposes:
    description_proposee = (
        description_proposee + "\n\n" + hashtags_proposes
    ).strip()

fichier = st.file_uploader(
    "Ta vidéo finale (MP4)",
    type=["mp4", "mov"]
)

titre = st.text_input(
    "Titre",
    value=titre_propose,
    max_chars=100
)

if plateforme == "YouTube Shorts" and titre and "#shorts" not in titre.lower():
    st.caption("Astuce : ajoute #shorts à la fin du titre.")

description = st.text_area(
    "Description",
    value=description_proposee,
    height=150
)

col_a, col_b = st.columns(2)

with col_a:
    choix_visibilite = st.selectbox(
        "Visibilité",
        ["Publique", "Non répertoriée", "Privée"]
    )

with col_b:
    pour_enfants = st.checkbox(
        "Vidéo conçue pour les enfants",
        value=False,
        help="Si coché, YouTube désactive les commentaires."
    )

visibilites = {
    "Publique": "public",
    "Non répertoriée": "unlisted",
    "Privée": "private",
}

if st.button("🚀 Publier sur YouTube", type="primary"):
    if fichier is None:
        st.warning("Ajoute d'abord ta vidéo.")
    elif not titre.strip():
        st.warning("Écris un titre.")
    else:
        dossier = Path(tempfile.mkdtemp())
        chemin = dossier / fichier.name
        chemin.write_bytes(fichier.getbuffer())

        barre = st.progress(0.0, text="Envoi vers YouTube...")

        try:
            video_id = upload_video(
                str(chemin),
                titre,
                description,
                visibilite=visibilites[choix_visibilite],
                pour_enfants=pour_enfants,
                progression=lambda p: barre.progress(
                    min(p, 1.0),
                    text=f"Envoi vers YouTube... {int(p * 100)} %"
                ),
            )

            lien = f"https://youtube.com/shorts/{video_id}"
            st.success("Vidéo publiée !")
            st.markdown(f"[Voir la vidéo]({lien})")
            st.caption(
                "Si la vidéo apparaît en privé, c'est que le projet "
                "Google Cloud n'a pas encore passé l'audit YouTube : "
                "passe-la en public dans YouTube Studio."
            )

        except Exception as erreur:
            st.error("Impossible de publier la vidéo.")
            st.code(str(erreur))

        finally:
            chemin.unlink(missing_ok=True)
