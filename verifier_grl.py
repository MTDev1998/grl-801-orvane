#!/usr/bin/env python3
"""Vérificateur du projet GRL-801 (Python 3.10+ et Docker) : python3 verifier_grl.py
Prépare les fichiers lourds s'ils manquent, (re)démarre le serveur web avec votre configuration, mesure, puis l'arrête."""
import os, subprocess, sys
KIT = os.path.dirname(os.path.abspath(__file__))
dc = lambda *a, **k: subprocess.run(["docker", "compose", *a], cwd=KIT, stdin=subprocess.DEVNULL, **k)
dc("run", "--rm", "--no-deps", "outils", "python", "outils/preparer.py", capture_output=True)
dc("up", "-d", "--force-recreate", "web", capture_output=True)
r = dc("run", "--rm", "outils", "python", "outils/verif_interne.py")
dc("down", capture_output=True)
sys.exit(r.returncode)
