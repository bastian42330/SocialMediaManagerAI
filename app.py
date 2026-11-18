import streamlit as st
from datetime import datetime
import os

st.set_page_config(
    page_title="Social Media Manager AI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Social Media Manager AI")
st.caption("Ton centre de gestion TikTok et YouTube")

# Mémoire temporaire des statistiques
if "youtube_videos" not in st.session_state:
    st.session_state.youtube_videos = None

# En-tête
st.success("Système opérationnel")

col1, col2 = st.columns(2)

with col1:
    st.subheader("🎵 TikTok")
    st.metric("Vues", "—")
    st.info("Connexion TikTok à configurer")

with col2:
    st.subheader("▶️ YouTube")
    if st.session_state.youtube_videos is not None:
        videos = st.session_state.youtube_videos
        st.metric("Vidéos récupérées", len(videos))
        st.success("Compte connecté")
    else:
        st.metric("Vidéos récupérées", "—")
        st.info("Prêt à récupérer les statistiques")

st.divider()

# Connexion et actualisation YouTube
st.header("📊 Statistiques YouTube")

if not os.path.exists("client_secret.json"):
    st.error("Fichier client_secret.json introuvable.")
elif st.button("🔄 Actualiser mes statistiques YouTube"):
    try:
        from youtube_api import get_my_videos

        with st.spinner("Récupération de tes vidéos YouTube..."):
            st.session_state.youtube_videos = get_my_videos(50)

        st.success("Statistiques actualisées !")

    except Exception as error:
        st.error("Impossible de récupérer les statistiques.")
        st.code(str(error))

videos = st.session_state.youtube_videos

if videos is not None:
    if videos:
        total_views = sum(v["vues"] for v in videos)
        total_likes = sum(v["likes"] for v in videos)
        total_comments = sum(v["commentaires"] for v in videos)

        st.caption("Statistiques cumulées des vidéos récupérées (50 maximum).")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("🎬 Vidéos", len(videos))
        c2.metric("👁️ Vues", f"{total_views:,}".replace(",", " "))
        c3.metric("❤️ Likes", f"{total_likes:,}".replace(",", " "))
        c4.metric("💬 Commentaires", f"{total_comments:,}".replace(",", " "))

        st.divider()

        # Liste des vidéos
        st.subheader("📋 Liste de mes vidéos")

        recherche = st.text_input("Rechercher une vidéo par son titre")

        videos_filtrees = [
            v for v in videos
            if recherche.lower() in v["titre"].lower()
        ]

        tri = st.selectbox(
            "Trier les vidéos par",
            ["Plus de vues", "Plus de likes", "Plus de commentaires", "Plus récentes"]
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

        # Meilleures vidéos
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

        # Analyse des performances
        st.subheader("📈 Analyse des performances")

        taux_engagement = (
            (total_likes + total_comments) / total_views * 100
            if total_views > 0 else 0
        )

        st.metric(
            "Taux d'engagement",
            f"{taux_engagement:.2f} %"
        )

        st.caption(
            "Calcul : (likes + commentaires) / vues × 100"
        )

        # Graphique des vues
        st.subheader("👁️ Vues par vidéo")

        top_vues = sorted(
            videos,
            key=lambda v: v["vues"],
            reverse=True
        )[:10]

        donnees_vues = {
            v["titre"][:35]: v["vues"]
            for v in top_vues
        }

        st.bar_chart(donnees_vues)

        # Graphique des likes
        st.subheader("❤️ Likes par vidéo")

        top_likes = sorted(
            videos,
            key=lambda v: v["likes"],
            reverse=True
        )[:10]

        donnees_likes = {
            v["titre"][:35]: v["likes"]
            for v in top_likes
        }

        st.bar_chart(donnees_likes)

        # Export CSV
        import csv
        import io

        sortie = io.StringIO()
        colonnes = ["id", "titre", "date", "vues", "likes", "commentaires", "url"]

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

else:
    st.info("Clique sur « Actualiser mes statistiques YouTube » pour charger tes vidéos.")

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
st.write("YouTube :", "Connecté" if videos is not None else "En attente")
st.write("TikTok : En attente")
st.write("Intelligence artificielle : À connecter")
st.write("Automatisations : En préparation")
