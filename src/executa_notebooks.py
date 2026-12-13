"""Executa tots els notebooks del projecte en ordre, de principi a fi, i hi desa els resultats.

Ús (des de l'arrel del repositori, amb l'entorn virtual activat):

    python src/executa_notebooks.py

Tarda uns minuts: la validació creuada niuada i el test de permutació entrenen milers de models.
"""
import os
import subprocess
import sys
import time
from pathlib import Path

NOTEBOOKS = ["01_exploration.ipynb", "02_models.ipynb", "03_classificacio.ipynb"]
CARPETA = Path(__file__).resolve().parent.parent / "notebooks"

# El kernel de Jupyter arrenca amb l'ordre "python": posem primer al PATH el mateix Python que executa
# aquest script, perquè els notebooks facin servir l'entorn virtual encara que no estigui activat.
ENTORN = dict(os.environ, PATH=str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", ""))

for nom in NOTEBOOKS:
    inici = time.time()
    print(f"Executant {nom}...", flush=True)
    subprocess.run(
        [sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace",
         "--ExecutePreprocessor.timeout=7200", nom],
        cwd=CARPETA, env=ENTORN, check=True,
    )
    print(f"  {nom} executat en {time.time() - inici:.0f} s", flush=True)

print("Tots els notebooks s'han executat correctament.")
