
import streamlit as st
from datetime import datetime
import os
import csv
import io

from youtube_api import (
    get_my_videos,
    get_youtube_auth_url,
    complete_youtube_auth
)

st.set_page_config(
    page_title="Social Media Manager AI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Social Media Manager AI")
st.caption("Ton centre de gestion TikTok et YouTube")


# ---------- GESTION DU RETOUR GOOGLE ----------

if "youtube_videos" not in st.session_state:
    st.session_state.youtube_videos = None

if "youtube_credentials" not in st.session_state:
    st.session_state.youtube_credentials = None

code = st.query_params.get("code")
state = st.query_params.get("state")
oauth_error = st.query_params.get("error")

if oauth_error:
    st.error("La connexion Google a été refusée ou annulée.")
    st.query_params.clear()

elif code and state:
    try:
        complete_youtube_auth(code, state)
        st.query_params.clear()
        st.success("Compte Google connecté !")
        st.rerun()
    except Exception as error:
        st.error("Erreur pendant la connexion Google.")
        st.code(str(error))
        st.query_params.clear()


# ---------- ANALYSE AUTOMATIQUE ----------

def analyser_performances(videos):

    if not videos:
        return None

    total_vues = sum(v["vues"] for v in videos)
    total_likes = sum(v["likes"] for v in videos)
    total_commentaires = sum(v["commentaires"] for v in videos)

    engagement = (
        (total_likes + total_commentaires) / total_vues * 100
        if total_vues > 0 else 0
    )

    moyenne_vues = total_vues / len(videos)

    meilleure_video = max(
        videos,
        key=lambda v: v["vues"]
    )

    meilleure_interaction = max(
        videos,
        key=lambda v: v["likes"] + v["commentaires"]
    )

    videos_avec_vues = [
        v for v in videos if v["vues"] > 0
    ]

    meilleure_engagement = max(
        videos_avec_vues,
        key=lambda v: (
            (v["likes"] + v["commentaires"]) / v["vues"]
        ),
        default=None
    )

    conseils = []

    if total_vues == 0:
        conseils.append(
            "Tes vidéos n'ont pas encore de vues enregistrées."
        )
    elif engagement < 2:
        conseils.append(
            "Essaie de poser une question à ton audience pour "
            "encourager les commentaires."
        )
    else:
        conseils.append(
            "Ton engagement est encourageant. Continue à favoriser "
            "les échanges avec ton audience."
        )

    if meilleure_video["vues"] > moyenne_vues:
        conseils.append(
            "Étudie le sujet et le format de ta vidéo la plus vue "
            "pour comprendre ce qui a attiré ton audience."
        )

    if meilleure_engagement is not None:
        conseils.append(
            "Observe le contenu de ta vidéo avec le meilleur taux "
            "d'engagement pour identifier ce qui plaît à ton audience."
        )

    return {
        "engagement": engagement,
        "moyenne_vues": moyenne_vues,
        "meilleure_video": meilleure_video,
        "meilleure_interaction": meilleure_interaction,
        "meilleure_engagement": meilleure_engagement,
        "conseils": conseils
    }


def afficher_analyse_automatique(videos):

    analyse = analyser_performances(videos)

    if not analyse:
        st.info("Aucune vidéo disponible pour l'analyse.")
        return

    st.header("🧠 Analyse intelligente de ta chaîne")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Moyenne de vues par vidéo",
            f"{analyse['moyenne_vues']:,.0f}"
        )

    with col2:
        st.metric(
            "Engagement global",
            f"{analyse['engagement']:.2f} %"
        )

    st.subheader("🏆 Vidéo la plus vue")

    st.write(
        "**" + analyse["meilleure_video"]["titre"] + "**"
    )

    st.write(
        f"{analyse['meilleure_video']['vues']:,} vues"
    )

    st.subheader("💬 Vidéo avec le plus d'interactions")

    st.write(
        "**" + analyse["meilleure_interaction"]["titre"] + "**"
    )

    st.subheader("📈 Meilleur taux d'engagement")

    video = analyse["meilleure_engagement"]

    if video is not None:
        taux = (
            (video["likes"] + video["commentaires"])
            / video["vues"] * 100
        )

        st.write(f"**{video['titre']}**")
        st.metric(
            "Taux d'engagement",
            f"{taux:.2f} %"
        )
    else:
        st.info("Pas assez de vues pour calculer ce taux.")

    st.subheader("💡 Conseils personnalisés")

    for conseil in analyse["conseils"]:
        st.info(conseil)


# ---------- CONNEXION ----------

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
        st.info("En attente de connexion")


st.divider()


# ---------- CONNEXION GOOGLE ----------

st.header("📊 Statistiques YouTube")

mode_local = os.path.exists("client_secret.json")

if not mode_local:

    if not st.session_state.youtube_credentials:

        st.write(
            "Connecte ton compte Google pour récupérer tes statistiques."
        )

        try:
            if st.button("🔗 Préparer la connexion YouTube"):
                url = get_youtube_auth_url()
                st.session_state.youtube_auth_url = url

            if st.session_state.get("youtube_auth_url"):
                st.link_button(
                    "Se connecter avec Google",
                    st.session_state.youtube_auth_url
                )

        except Exception as error:
            st.error("Impossible de préparer la connexion Google.")
            st.code(str(error))

    else:
        st.success("Compte Google autorisé.")

else:
    st.info("Mode ordinateur : connexion Google locale disponible.")


# ---------- ACTUALISATION DES STATISTIQUES ----------

if st.button("🔄 Actualiser mes statistiques YouTube"):

    if not mode_local and not st.session_state.youtube_credentials:
        st.warning("Connecte d'abord ton compte Google.")

    else:
        try:
            with st.spinner("Récupération de tes vidéos YouTube..."):
                st.session_state.youtube_videos = get_my_videos(50)

            st.success("Statistiques actualisées !")

        except Exception as error:
            st.error("Impossible de récupérer les statistiques.")
            st.code(str(error))


videos = st.session_state.youtube_videos


# ---------- AFFICHAGE DE L'ANALYSE ----------

if videos is not None:
    afficher_analyse_automatique(videos)

st.divider()


# ---------- AFFICHAGE DES STATISTIQUES ----------

if videos is not None:

    if videos:

        total_views = sum(v["vues"] for v in videos)
        total_likes = sum(v["likes"] for v in videos)
        total_comments = sum(v["commentaires"] for v in videos)

        st.caption(
            "Statistiques cumulées des vidéos récupérées (50 maximum)."
        )

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("🎬 Vidéos", len(videos))
        c2.metric("👁️ Vues", f"{total_views:,}".replace(",", " "))
        c3.metric("❤️ Likes", f"{total_likes:,}".replace(",", " "))
        c4.metric("💬 Commentaires", f"{total_comments:,}".replace(",", " "))

        st.divider()

        # Liste des vidéos

        st.subheader("📋 Liste de mes vidéos")

        recherche = st.text_input(
            "Rechercher une vidéo par son titre"
        )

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
            videos_filtrees.sort(
                key=lambda v: v["vues"],
                reverse=True
            )

        elif tri == "Plus de likes":
            videos_filtrees.sort(
                key=lambda v: v["likes"],
                reverse=True
            )

        elif tri == "Plus de commentaires":
            videos_filtrees.sort(
                key=lambda v: v["commentaires"],
                reverse=True
            )

        else:
            videos_filtrees.sort(
                key=lambda v: v["date"],
                reverse=True
            )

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

        # Classement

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

        sortie = io.StringIO()

        colonnes = [
            "id",
            "titre",
            "date",
            "vues",
            "likes",
            "commentaires",
            "url"
        ]

        writer = csv.DictWriter(
            sortie,
            fieldnames=colonnes
        )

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
    st.info(
        "Connecte ton compte YouTube puis actualise tes statistiques."
    )


# ---------- MODULES ----------

st.divider()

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


# ---------- ETAT DU SYSTEME ----------

st.divider()

st.subheader("⚙️ État du système")

st.write(
    "Date :",
    datetime.now().strftime("%d/%m/%Y %H:%M:%S")
)

st.write(
    "YouTube :",
    "Connecté" if (
        mode_local or st.session_state.youtube_credentials
    ) else "En attente"
)

st.write("TikTok : En attente")
st.write("Intelligence artificielle : À connecter")
st.write("Automatisations : En préparation")
