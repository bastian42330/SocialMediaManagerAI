import os
import streamlit as st


def verifier_configuration_fal():
    try:
        api_key = st.secrets.get("fal", {}).get("api_key", "")
    except Exception:
        api_key = ""

    if not api_key:
        return False, "Clé API fal.ai non configurée."

    return True, "Configuration fal.ai détectée."


def configurer_fal():
    api_key = st.secrets.get("fal", {}).get("api_key", "")

    if not api_key:
        raise RuntimeError("La clé API fal.ai n'est pas configurée.")

    os.environ["FAL_KEY"] = api_key
    return True