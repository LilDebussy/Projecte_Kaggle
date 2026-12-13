# Predicció del rendiment acadèmic: un estudi d'un resultat negatiu

Cas Kaggle de l'assignatura **Aprenentatge Computacional** (Grau en Enginyeria Informàtica, UAB), curs 2026-2027.

**Autors:** Juan Carlos Diaz · Carlota Ferrer

## Pregunta

**Es pot predir la nota final d'un estudiant (`FinalGrade`) a partir de les seves característiques i hàbits d'estudi?** I, com a cas d'ús, **es poden detectar a temps els estudiants en risc de treure una nota baixa** per oferir-los tutories?

**Resposta curta: no, amb aquestes dades no.** L'anàlisi exploratòria mostra que 990 de les 1.000 files del fitxer es van generar triant el valor de cada columna per separat, i per tant no contenen cap relació entre les variables i la nota. El projecte ho demostra amb un protocol complet i comprova que el mateix protocol **sí que detecta** la relació quan existeix.

## Base de dades

- **Font:** [Student Performance Predictions (Kaggle)](https://www.kaggle.com/datasets/haseebindata/student-performance-predictions)
- **Fitxer:** `data/student_performance_updated_1000.csv` (1.000 files, 12 columnes, 77 KB). S'inclou al repositori perquè és petit.
- **Variable objectiu:** `FinalGrade`, de 62 a 92 (10 valors diferents). 40 files no la tenen i s'eliminen.
- **Variables d'entrada:** `AttendanceRate`, `StudyHoursPerWeek`, `PreviousGrade`, `ExtracurricularActivities`, `ParentalSupport` (ordinal), `Gender`, `Online Classes Taken`.
- **Variables descartades:**
  - `StudentID` i `Name`, que són identificadors.
  - `Attendance (%)` i `Study Hours`, que són mesures alternatives sorolloses i tenen 10 valors impossibles: assistència del 200 % i −5 hores d'estudi.

## Estructura del repositori

```
projecte-ml/
├── data/
│   └── student_performance_updated_1000.csv
├── notebooks/
│   ├── 01_exploration.ipynb      # EDA: atributs, valors perduts, anàlisi forense, informació mútua, leakage
│   ├── 02_models.ipynb           # Regressió: baseline, 5 models, validació niuada, test, permutació, control positiu
│   └── 03_classificacio.ipynb    # Cas d'ús: estudiants en risc, matrius de confusió, ROC/PR, errors, grups
├── src/
│   ├── dades.py                  # Càrrega de dades, variables i preprocessament compartits
│   └── executa_notebooks.py      # Executa els tres notebooks en ordre
├── figures/                      # Figures principals (copiades dels notebooks) per a aquest README
├── requirements.txt
└── README.md
```

## Com executar el projecte

Cal Python 3.14. Amb una altra versió de Python, instal·leu les mateixes llibreries sense fixar la versió.

```bash
git clone https://github.com/LilDebussy/Projecte_Kaggle.git
cd Projecte_Kaggle
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Opció 1: executar tots els notebooks de principi a fi
python src/executa_notebooks.py

# Opció 2: obrir-los i executar-los un a un, en ordre (01 → 02 → 03)
jupyter notebook
```

Tota l'aleatorietat té una llavor fixada:
- `SEED = 42`: models i validació creuada.
- `SEED_PARTICIO = 2026`: partició train/test.

Els resultats són reproduïbles amb les versions de `requirements.txt`.

L'execució completa tarda uns **10 minuts en un ordinador de 20 nuclis**, i més en un portàtil, perquè la validació creuada niuada i el test de permutació entrenen milers de models.

## Metodologia

1. **EDA** (`01`):
   - Valors absents: són entre el 2 % i el 5 % per columna i falten a l'atzar (test de Mann-Whitney amb correcció de Bonferroni).
   - Anàlisi forense de com es van generar les dades.
   - Correlació, informació mútua (comparada amb el target barrejat) i test χ² amb la nota final.
   - Revisió dels tipus de *data leakage*.
2. **Partició:** 80/20 estratificada per la nota. Fem servir una llavor nova perquè el test de la primera versió del projecte ja s'havia mirat.
3. **Preprocessament dins d'un `Pipeline`:**
   - Imputació amb la mediana o la moda, amb l'indicador de valor absent com a hiperparàmetre.
   - Escalat.
   - Codificació ordinal de `ParentalSupport` i *one-hot* de les variables nominals.
4. **Models** (regressió):
   - Baseline: predir la mitjana.
   - Ridge, KNN, SVR, arbre de decisió i Random Forest, cadascun amb cerca d'hiperparàmetres (`GridSearchCV`).
5. **Validació creuada niuada:**
   - Bucle intern de 5 particions per triar els hiperparàmetres.
   - Bucle extern de 5 particions × 3 repeticions per avaluar.
   - Mètrica principal: RMSE. Secundàries: MAE i R².
6. **Criteri de selecció fixat abans de veure els resultats:** el millor model només es tria si la seva millora sobre la baseline supera la desviació estàndard de la diferència entre particions. Si no, es tria la baseline.
7. **Test d'un sol ús** amb el model triat.
8. **Comprovacions addicionals:**
   - Test de permutació.
   - Control positiu: el mateix protocol aplicat a targets sintètics amb una relació coneguda.
9. **Cas d'ús en classificació** (`03`):
   - "Estudiant en risc" vol dir nota < 75.
   - Mètrica principal: Average Precision.
   - Llindar triat només amb train, per detectar el 80 % dels estudiants en risc.
   - Matrius de confusió, ROC i PR, falsos positius i falsos negatius, i anàlisi per grups.

## Resultats principals

### 1. Les dades no tenen senyal

Les 10 primeres files del fitxer són el conjunt original. En aquestes files, la nota anterior i la final tenen una correlació de **0,998**. A les 990 files afegides, de **−0,005**: cada columna es va generar per separat.

![Anàlisi forense](figures/forense.png)

### 2. Regressió: cap model supera la mitjana

| Model | Hiperparàmetres triats | RMSE train | RMSE CV niuada | R² CV |
|---|---|---|---|---|
| **Baseline (mitjana)** | — | 9,489 | **9,495 ± 0,237** | −0,005 |
| Ridge | `alpha = 10000` | 9,445 | 9,510 ± 0,230 | −0,008 |
| SVR | `C = 0.1` | 9,451 | 9,512 ± 0,253 | −0,008 |
| Random Forest | `max_depth = 4`, `min_samples_leaf = 5` | 9,291 | 9,524 ± 0,232 | −0,011 |
| KNN | `n_neighbors = 120` | 8,216 | 9,532 ± 0,229 | −0,013 |
| Arbre de decisió | `max_depth = 1` | 9,432 | 9,586 ± 0,228 | −0,024 |

![Comparació de models](figures/comparacio_models.png)

- **Model final:** la baseline (predir 80,04 per a tothom). L'ha triat el criteri fixat abans de mirar el test.
- **Resultat al test (un sol ús):** RMSE = **9,48**, MAE = 8,06, R² = 0,00.
- **Test de permutació:** els models amb les notes reals no es distingeixen dels entrenats amb notes barrejades (Ridge p = 0,58; Random Forest p = 0,13).

### 3. El protocol sí que detecta la relació quan n'hi ha (control positiu)

Amb el mateix protocol i un target sintètic:
- **Relació lineal:** els models obtenen R² ≈ 0,73–0,80, i el màxim teòric és 0,80.
- **Interacció no lineal:** l'arbre i el Random Forest arriben a ≈ 0,27 (màxim 0,34), molt per sobre de Ridge (0,11).
- **Relació molt feble** (només el 6 % de la variància): encara es detecta.

El resultat negatiu es deu a les dades, no al mètode.

![Control positiu](figures/control_positiu.png)

### 4. Cas d'ús: detectar estudiants en risc (nota < 75)

| Model | AP CV niuada | ROC-AUC CV | AP test | ROC-AUC test | Recall test | Precisió test |
|---|---|---|---|---|---|---|
| **Baseline** (atzar: 0,305) | 0,305 | 0,500 | 0,307 | 0,500 | 1,00 (tutoria a tothom) | 0,31 |
| Random Forest (candidat) | 0,332 ± 0,031 | 0,519 | 0,345 | 0,483 | 0,63 | 0,27 |

- **Model triat:** la baseline, perquè el Random Forest millora l'AP en 0,028, menys que la variació entre particions (0,030).
- **Random Forest al test:** el llindar triat perquè detectés el 80 % dels estudiants en risc en detecta només el 63 %, i la seva precisió és inferior a la d'un repartiment de tutories a l'atzar.
- **Per grups:** detecta el 77 % dels estudiants en risc amb suport parental alt i només el 50 % dels que tenen suport baix. Un model que no ha après res tampoc no és neutral.

![Matrius de confusió i corbes](figures/classificacio_test.png)

## Conclusions

- **Amb aquestes dades no es pot predir la nota final ni detectar els estudiants en risc millor que l'atzar.** No s'hauria de posar en marxa cap sistema d'alerta basat en aquest fitxer.
- **Les conclusions són sobre el conjunt de dades, no sobre els estudiants.** Les dades són sintètiques. A les 10 files originals, la nota anterior era un predictor gairebé perfecte.
- **Millores:**
  - Aconseguir dades reals.
  - Afegir variables disponibles durant el curs, com les notes parcials.
  - Avaluar sempre per subgrups abans de posar res en marxa.
- **Un resultat negatiu és fiable només si es demostra que el mètode hauria trobat la relació.** Aquí ho demostren el test de permutació i el control positiu.

## Declaració d'ús d'IA

Hem utilitzat **Claude** (Anthropic) com a assistent durant el projecte, per a:

- Ens va ajudar a analitzar l'origen sintètic de les dades: l'anàlisi forense de les 10 files originals.
- Proposar i escriure part del codi dels notebooks.
- Revisar alguns dels textos explicatius dels notebooks i d'aquest README.

Totes les decisions (la pregunta, la mètrica, el criteri de selecció, el tractament de les dades i la interpretació dels resultats) les hem discutit nosaltres i qualsevol part en la que ens ha ajudat, l’hem revisat posteriorment.
