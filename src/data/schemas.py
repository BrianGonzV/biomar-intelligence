"""Esquema de validacion de la tabla de desembarques (E1-P1-05)."""
import pandera.pandas as pa

COLUMNAS = ["puerto", "especie", "anio", "mes", "toneladas", "fuente", "fecha_descarga"]

esquema_desembarques = pa.DataFrameSchema(
    {
        "puerto": pa.Column(str, pa.Check.str_length(min_value=1), nullable=False),
        "especie": pa.Column(str, pa.Check.str_length(min_value=1), nullable=False),
        "anio": pa.Column(int, pa.Check.in_range(1990, 2100)),
        "mes": pa.Column(int, pa.Check.in_range(1, 12)),
        "toneladas": pa.Column(float, pa.Check.ge(0), nullable=True),
        "fuente": pa.Column(
            str, pa.Check.str_length(min_value=1), nullable=False
        ),
        "fecha_descarga": pa.Column(
            str, pa.Check.str_length(min_value=1), nullable=False
        ),
    },
    unique=["puerto", "especie", "anio", "mes", "fuente"],
    coerce=True,
    strict=False,
)


def validar(df):
    """Devuelve el dataframe validado o lanza pandera.errors.SchemaErrors."""
    return esquema_desembarques.validate(df, lazy=True)


def reporte_calidad(df):
    """Resumen simple de faltantes y duplicados para el informe."""
    claves = ["puerto", "especie", "anio", "mes"]
    return {
        "filas": len(df),
        "faltantes_por_columna": df.isna().sum().to_dict(),
        "duplicados_por_clave": int(df.duplicated(subset=claves).sum()),
        "toneladas_negativas": int((df["toneladas"] < 0).sum()),
    }
