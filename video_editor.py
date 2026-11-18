import subprocess
import shutil
from pathlib import Path


def verifier_ffmpeg():
    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg est introuvable.")
    if not shutil.which("ffprobe"):
        raise RuntimeError("FFprobe est introuvable.")


def assembler_videos(fichiers_video, fichier_sortie="publications/video_finale.mp4"):
    verifier_ffmpeg()

    fichiers = [Path(f) for f in fichiers_video]
    if not fichiers:
        raise ValueError("Aucun clip fourni.")

    for fichier in fichiers:
        if not fichier.is_file():
            raise FileNotFoundError(f"Clip introuvable : {fichier}")

    sortie = Path(fichier_sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    dossier_temp = sortie.parent / "temp_montage"
    dossier_temp.mkdir(parents=True, exist_ok=True)
    clips = []

    try:
        for index, fichier in enumerate(fichiers):
            clip = dossier_temp / f"clip_{index}.mp4"
            commande = [
                "ffmpeg", "-y", "-i", str(fichier),
                "-vf",
                "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1",
                "-an", "-c:v", "libx264", "-preset", "veryfast",
                "-pix_fmt", "yuv420p", str(clip)
            ]
            subprocess.run(commande, check=True, capture_output=True, text=True)
            clips.append(clip)

        liste = dossier_temp / "liste.txt"
        with liste.open("w", encoding="utf-8") as fichier_liste:
            for clip in clips:
                fichier_liste.write(f"file '{clip.resolve().as_posix()}'\n")

        commande_finale = [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0",
            "-i", str(liste), "-c", "copy", "-movflags", "+faststart",
            str(sortie)
        ]
        subprocess.run(commande_finale, check=True, capture_output=True, text=True)
        return str(sortie)

    except subprocess.CalledProcessError as erreur:
        details = erreur.stderr or str(erreur)
        raise RuntimeError(details[-2000:]) from erreur

    finally:
        shutil.rmtree(dossier_temp, ignore_errors=True)