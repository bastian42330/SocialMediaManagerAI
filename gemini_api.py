
import streamlit as st
from google import genai


MODEL_GEMINI = "gemini-3.8-flash"


def generer_script_video(
    sujet: str,
    plateforme: str = "YouTube Shorts",
    duree: int = 30,
    ton: str = "Dynamique",
) -> str:
    """Génère un script vidéo avec Google Gemini."""

    if not sujet or not sujet.strip():
        raise ValueError("Indique un sujet pour ta vidéo.")

    try:
        api_key = st.secrets["gemini"]["api_key"]
    except Exception:
        raise ValueError(
            "Clé API Gemini introuvable. "
            "Configure-la dans les secrets Streamlit."
        )

    if not api_key:
        raise ValueError("La clé API Gemini est vide.")

    prompt = f"""
Tu es un scénariste spécialisé dans les vidéos courtes.

Crée un projet de vidéo avec ces paramètres :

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
Fournis les sous-titres dans l'ordre,
avec des phrases courtes.

# 6. DESCRIPTION
Une description adaptée à la plateforme.

# 7. HASHTAGS
Propose quelques hashtags pertinents.

Consignes :
- N'invente pas de faits présentés comme certains.
- Reste clair, naturel et dynamique.
- Adapte le vocabulaire à la plateforme.
- Respecte autant que possible la durée demandée.
- Prévois un format vidéo vertical 9:16.
"""

    client = None

    try:
        client = genai.Client(api_key=api_key)

        reponse = client.models.generate_content(
            model=MODEL_GEMINI,
            contents=prompt,
        )

        texte = reponse.text

        if not texte or not texte.strip():
            raise RuntimeError(
                "Gemini a renvoyé une réponse vide."
            )

        return texte.strip()

    except Exception as erreur:
        raise RuntimeError(
            f"Erreur lors de la génération Gemini : {erreur}"
        ) from erreur

    finally:
        if client is not None:
            client.close()
