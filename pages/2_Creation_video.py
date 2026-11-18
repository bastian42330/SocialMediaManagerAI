
import streamlit as st
from gemini_api import generer_script_video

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
