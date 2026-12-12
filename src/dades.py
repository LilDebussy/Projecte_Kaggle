"""Funcions compartides pels notebooks del projecte: càrrega de dades, variables i preprocessament."""
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

SEED = 42             # llavor de l'aleatorietat dels models i de la validació creuada
SEED_PARTICIO = 2026  # llavor de la partició train/test (vegeu 02_models.ipynb, secció 2)

VAR_OBJECTIU = "FinalGrade"
VAR_NUMERIQUES = ["AttendanceRate", "StudyHoursPerWeek", "PreviousGrade", "ExtracurricularActivities"]
VAR_ORDINALS = ["ParentalSupport"]
VAR_NOMINALS = ["Gender", "Online Classes Taken"]
VARIABLES = VAR_NUMERIQUES + VAR_ORDINALS + VAR_NOMINALS

FITXER_DADES = "student_performance_updated_1000.csv"


def arrel_projecte() -> Path:
    """Arrel del repositori, tant si s'executa des de l'arrel com des de notebooks/."""
    actual = Path.cwd()
    return actual if (actual / "data").exists() else actual.parent


def carrega_dades() -> pd.DataFrame:
    """Llegeix el CSV original de Kaggle des de data/."""
    return pd.read_csv(arrel_projecte() / "data" / FITXER_DADES)


def dades_per_modelar(df: pd.DataFrame) -> pd.DataFrame:
    """Files amb nota final coneguda i `Online Classes Taken` com a text ("Sí"/"No").

    Les transformacions d'aquí són fixes (no aprenen res de les dades), de manera que es poden
    aplicar abans de partir train/test sense risc de data leakage.
    """
    dades = df[df[VAR_OBJECTIU].notna()].copy()
    dades["Online Classes Taken"] = dades["Online Classes Taken"].map({True: "Sí", False: "No"})
    return dades


def crear_preprocessament() -> ColumnTransformer:
    """ColumnTransformer nou (sense ajustar), idèntic al de 02_models.ipynb, secció 3."""
    numeric = Pipeline([
        ("imputer", SimpleImputer(strategy="median", add_indicator=False)),
        ("escalat", StandardScaler()),
    ])
    ordinal = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("codificador", OrdinalEncoder(categories=[["Low", "Medium", "High"]])),
        ("escalat", StandardScaler()),
    ])
    nominal = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("codificador", OneHotEncoder(drop="if_binary", handle_unknown="ignore")),
    ])
    return ColumnTransformer([
        ("num", numeric, VAR_NUMERIQUES),
        ("ord", ordinal, VAR_ORDINALS),
        ("nom", nominal, VAR_NOMINALS),
    ])
