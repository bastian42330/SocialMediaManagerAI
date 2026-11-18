
import streamlit as st
from datetime import datetime
import os
import csv
import io

from youtube_api import get_my_videos

st.set_page_config(
    page_title="Social Media Manager AI",
    page_icon="🤖",
    layout="wide"
)

# Mémoire de l'application
if "youtube_videos" not in st.session_state:
    st.session_state.youtube_videos = None

if "youtube_auth_url" not in st.session_state:
    st.session_state.youtube_auth_url = None

# Détection du mode local ou Cloud
mode_local = os.path.exists("client_secret.json")

# Gestion du retour Google OAuth
if not mode_local:
    code = st.query_params.get("code")
    state = st.query_params.get("state")
    oauth_error = st.query_params.get("error")

    if oauth_error:
        st.error("La connexion Google a été refusée ou interrompue.")
        st.query_params.clear()

    elif code and state:
        try:
            from youtube_api import complete_youtube_auth

            complete_youtube_auth(code, state)
            st.session_state.youtube_auth_url = None
            st.query_params.clear()
            st.success("Compte YouTube connecté !")
            st.rerun()

        except Exception as error:
            st.error("Erreur pendant la connexion Google.")
            st.code(str(error))

st.title("🤖 Social Media Manager AI")
st.caption("Ton centre de gestion TikTok et YouTube")

st.success("Système opérationnel")

col1, col2 = st.columns(2)

with col1:
    st.subheader("🎵 TikTok")
    st.metric("Vues", "—")
    st.info("Connexion TikTok à configurer")

with col2:
    st.subheader("▶️ YouTube")

    if st.session_state.youtube_videos is not None:
        st.metric(
            "Vidéos récupérées",
            len(st.session_state.youtube_videos)
        )
        st.success("Statistiques récupérées")
    else:
        st.metric("Vidéos récupérées", "—")
        st.info("Connexion YouTube à effectuer")

st.divider()

# Connexion YouTube
st.header("📊 Statistiques YouTube")

if mode_local:
    st.info("Mode local : connexion Google disponible depuis ton ordinateur.")

    if st.button("🔄 Connecter / Actualiser YouTube"):
        try:
            with st.spinner("Connexion et récupération des vidéos..."):
                st.session_state.youtube_videos = get_my_videos(50)

            st.success("Statistiques actualisées !")

        except Exception as error:
            st.error("Impossible de récupérer les statistiques.")
            st.code(str(error))

else:
    if not st.session_state.get("youtube_credentials"):
        st.info("Connecte ton compte YouTube avec Google.")

        if st.button("🔐 Préparer la connexion YouTube"):
            try:
                from youtube_api import get_youtube_auth_url

                st.session_state.youtube_auth_url = get_youtube_auth_url()

            except Exception as error:
                st.error("Impossible de préparer la connexion Google.")
                st.code(str(error))

        if st.session_state.youtube_auth_url:
            st.link_button(
                "Se connecter avec Google",
                st.session_state.youtube_auth_url
            )

    else:
        st.success("Compte Google connecté.")

        if st.button("🔄 Actualiser mes statistiques YouTube"):
            try:
                with st.spinner("Récupération de tes vidéos..."):
                    st.session_state.youtube_videos = get_my_videos(50)

                st.success("Statistiques actualisées !")

            except Exception as error:
                st.error("Impossible de récupérer les statistiques.")
                st.code(str(error))

videos = st.session_state.youtube_videos

# Affichage des statistiques
if videos is not None:

    if videos:
        total_views = sum(v["vues"] for v in videos)
        total_likes = sum(v["likes"] for v in videos)
        total_comments = sum(v["commentaires"] for v in videos)

        st.caption("Statistiques cumulées des 50 vidéos maximum récupérées.")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("🎬 Vidéos", len(videos))
        c2.metric("👁️ Vues", f"{total_views:,}".replace(",", " "))
        c3.metric("❤️ Likes", f"{total_likes:,}".replace(",", " "))
        c4.metric("💬 Commentaires", f"{total_comments:,}".replace(",", " "))

        st.divider()

        st.subheader("📋 Liste de mes vidéos")

        recherche = st.text_input("Rechercher une vidéo par son titre")

        videos_filtrees = [
            v for v in videos
            if recherche.lower() in v["titre"].lower()
        ]

        tri = st.selectbox(
            "Trier les vidéos par",
            [
                "Plus de vues",
                "Plus de likes",
                "Plus de commentaires",
                "Plus récentes"
            ]
        )

        if tri == "Plus de vues":
            videos_filtrees.sort(key=lambda v: v["vues"], reverse=True)
        elif tri == "Plus de likes":
            videos_filtrees.sort(key=lambda v: v["likes"], reverse=True)
        elif tri == "Plus de commentaires":
            videos_filtrees.sort(key=lambda v: v["commentaires"], reverse=True)
        else:
            videos_filtrees.sort(key=lambda v: v["date"], reverse=True)

        lignes = []

        for v in videos_filtrees:
            lignes.append({
                "Titre": v["titre"],
                "Date": v["date"][:10],
                "Vues": v["vues"],
                "Likes": v["likes"],
                "Commentaires": v["commentaires"],
                "Lien": v["url"]
            })

        st.dataframe(
            lignes,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Lien": st.column_config.LinkColumn("Voir la vidéo")
            }
        )

        st.divider()

        st.subheader("🏆 Classement des meilleures vidéos")

        classement = sorted(
            videos,
            key=lambda v: v["vues"],
            reverse=True
        )[:5]

        for i, video in enumerate(classement, start=1):
            st.write(
                f"**{i}. {video['titre']}** — "
                f"{video['vues']:,} vues".replace(",", " ")
            )

        st.divider()

        st.subheader("📈 Analyse des performances")

        taux_engagement = (
            (total_likes + total_comments) / total_views * 100
            if total_views > 0 else 0
        )

        st.metric("Taux d'engagement", f"{taux_engagement:.2f} %")
        st.caption("Calcul : (likes + commentaires) / vues × 100")

        st.subheader("👁️ Vues par vidéo")

        top_vues = sorted(
            videos,
            key=lambda v: v["vues"],
            reverse=True
        )[:10]

        st.bar_chart({
            v["titre"][:35]: v["vues"]
            for v in top_vues
        })

        st.subheader("❤️ Likes par vidéo")

        top_likes = sorted(
            videos,
            key=lambda v: v["likes"],
            reverse=True
        )[:10]

        st.bar_chart({
            v["titre"][:35]: v["likes"]
            for v in top_likes
        })

        sortie = io.StringIO()

        colonnes = [
            "id", "titre", "date",
            "vues", "likes", "commentaires", "url"
        ]

        writer = csv.DictWriter(sortie, fieldnames=colonnes)
        writer.writeheader()
        writer.writerows(videos)

        st.download_button(
            "📥 Télécharger mes statistiques (CSV)",
            data=sortie.getvalue(),
            file_name="statistiques_youtube.csv",
            mime="text/csv"
        )

    else:
        st.warning("Aucune vidéo trouvée sur cette chaîne.")

st.divider()

# Modules
st.header("🧠 Modules de gestion")

modules = [
    "Analyse des statistiques",
    "Gestion des publications",
    "Gestion des commentaires",
    "Calendrier éditorial",
    "Rapports automatiques",
    "Générateur de contenu IA"
]

for module in modules:
    st.write("⚪ " + module + " — En préparation")

st.divider()

# État du système
st.subheader("⚙️ État du système")

st.write("Date :", datetime.now().strftime("%d/%m/%Y %H:%M:%S"))

youtube_connecte = (
    st.session_state.youtube_videos is not None
    or bool(st.session_state.get("youtube_credentials"))
    or (mode_local and os.path.exists("token.json"))
)

st.write("YouTube :", "Connecté" if youtube_connecte else "En attente")
st.write("TikTok : En attente")
st.write("Intelligence artificielle : À connecter")
st.write("Automatisations : En préparation")
