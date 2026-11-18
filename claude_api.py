
import streamlit as st
from anthropic import Anthropic


def generer_script_video(
    sujet: str,
    plateforme: str = "YouTube Shorts",
    duree: int = 30,
    ton: str = "Dynamique",
) -> str:
    """Génère un script vidéo avec Claude."""

    try:
        api_key = st.secrets["anthropic"]["api_key"]
    except Exception:
        raise ValueError(
            "Clé API Claude introuvable. "
            "Configure-la dans les secrets Streamlit."
        )

    if not sujet.strip():
        raise ValueError("Indique un sujet pour ta vidéo.")

    client = Anthropic(api_key=api_key)

    prompt = f"""
Tu es un scénariste spécialisé dans les vidéos courtes.

Crée un projet de vidéo avec les paramètres suivants :

Sujet : {sujet}
Plateforme : {plateforme}
Durée visée : {duree} secondes
Ton : {ton}

Respecte exactement cette structure :

# 1. TITRE
Un titre court et accrocheur.

# 2. ACCROCHE
Une phrase qui capte l'attention dès les premières secondes.

# 3. SCRIPT ET SCÈNES
Découpe la vidéo en scènes.
Pour chaque scène, indique :
- Le temps approximatif.
- La narration à prononcer.
- La description visuelle du plan.
- Le texte à afficher à l'écran.

# 4. NARRATION COMPLÈTE
Regroupe toutes les phrases à prononcer dans l'ordre.

# 5. SOUS-TITRES
Fournis les sous-titres dans l'ordre, avec des phrases courtes.

# 6. DESCRIPTION
Une description adaptée à la plateforme.

# 7. HASHTAGS
Propose quelques hashtags pertinents.

N'invente pas de faits présentés comme certains.
Reste clair, naturel et adapté à une vidéo verticale.
"""

    try:
        reponse = client.messages.create(
            model="claude-sonnet-5-5",
            max_tokens=2500,
            messages=[
                {"role": "user", "content": prompt}
            ],
        )

        return "\n".join(
            bloc.text
            for bloc in reponse.content
            if bloc.type == "text"
        )

    except Exception as erreur:
        raise RuntimeError(
            f"Erreur lors de la génération Claude : {erreur}"
        ) from erreur
