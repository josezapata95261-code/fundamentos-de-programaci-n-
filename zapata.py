
import streamlit as st
import pandas as pd
import unicodedata
import re
import plotly.express as px
import random

# -----------------------------------------
# 1. CONFIGURACIÓN
# -----------------------------------------

st.set_page_config(
    page_title="Dashboard de estudiantes",
    page_icon="📊",
    layout="wide"
)

ROJO = "#E00000"
AZUL = "#2391FF"
FONDO = "#F4F7FB"

st.markdown("""
<style>
    .stApp {
        background-color: #F4F7FB;
    }

    .main-title {
        font-size: 32px;
        font-weight: 800;
        color: #172033;
        margin-bottom: 0;
    }

    .subtitle {
        color: #718096;
        font-size: 15px;
        margin-bottom: 25px;
    }

    .metric-card {
        background: white;
        padding: 22px;
        border-radius: 15px;
        border: 1px solid #E5EAF2;
        box-shadow: 0 3px 12px rgba(0,0,0,0.04);
    }

    .metric-label {
        color: #718096;
        font-size: 14px;
        font-weight: 600;
    }

    .metric-value {
        color: #172033;
        font-size: 29px;
        font-weight: 800;
        margin-top: 7px;
    }

    .category-text {
        background: white;
        border-left: 5px solid #2391FF;
        padding: 15px 20px;
        border-radius: 9px;
        color: #526174;
        margin: 12px 0 22px 0;
        font-size: 14px;
    }

    div[data-baseweb="tab-list"] {
        gap: 12px;
    }

    button[data-baseweb="tab"] {
        background-color: white;
        border-radius: 9px;
        padding: 10px 22px;
        font-weight: 600;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #E00000;
        color: white;
    }

    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
    }

    div.stButton > button {
        border-radius: 8px;
    }

    h1, h2, h3 {
        color: #172033;
    }

    .stDownloadButton button {
        background-color: #2391FF;
        color: white;
        border-radius: 9px;
        border: none;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------------------
# 2. ENCABEZADO
# -----------------------------------------

st.markdown(
    '<p class="main-title">📊 Dashboard de estudiantes matriculados</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Institución Universitaria Colegio Mayor de Antioquia | Análisis estadístico de matrícula</p>',
    unsafe_allow_html=True
)

RUTA = (
    "database\\Estudiantes_Matriculados_en_Programas_Académicos_-_"
    "Institución_Universitaria_Colegio_Mayor_de_Antioquia_20261126.csv"
)


# -----------------------------------------
# 3. CARGAR DATOS
# -----------------------------------------

@st.cache_data
def cargar_datos(ruta):
    datos = pd.read_csv(ruta, encoding="utf-8-sig")
    datos.columns = datos.columns.str.strip()
    return datos

df = cargar_datos(RUTA)


# -----------------------------------------
# 4. NORMALIZAR COLUMNAS
# -----------------------------------------

def normalizar(texto):
    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(
        c for c in texto
        if not unicodedata.combining(c)
    )
    return re.sub(r"[^A-Z0-9]", "", texto.upper())


# -----------------------------------------
# 5. CATEGORÍAS DEL DASHBOARD
# -----------------------------------------

columnas_requeridas = {
    "Tipo de inscripción": [
        "TIPO INSCRIPCION",
        "TIPO DE INSCRIPCION"
    ],

    "Programa": [
        "PROGRAMA CONSECUTIVO",
        "PROGRAMA",
        "NOMBRE PROGRAMA"
    ],

    "Sexo biológico": [
        "SEXO BIOLOGICO",
        "SEXO",
        "GENERO"
    ]
}

columnas_normalizadas = {
    normalizar(col): col for col in df.columns
}

columnas = {}

for nombre, alternativas in columnas_requeridas.items():

    encontrada = None

    for alternativa in alternativas:

        clave = normalizar(alternativa)

        if clave in columnas_normalizadas:
            encontrada = columnas_normalizadas[clave]
            break

    if encontrada is None:

        st.error(
            f"No se encontró la columna: {nombre}"
        )

        st.write(
            "Columnas disponibles:",
            df.columns.tolist()
        )

        st.stop()

    columnas[nombre] = encontrada


# -----------------------------------------
# 6. PREPARAR INFORMACIÓN
# -----------------------------------------

filtros = list(columnas.keys())

for columna in columnas.values():

    df[columna] = (
        df[columna]
        .fillna("(Sin valor)")
        .astype(str)
        .str.strip()
    )


# -----------------------------------------
# 7. FILTROS LATERALES
# -----------------------------------------

st.sidebar.markdown("## 🔎 Panel de filtros")

st.sidebar.caption(
    "Selecciona las categorías para personalizar el análisis."
)

for nombre in filtros:

    clave = f"filtro_{nombre}"

    if clave not in st.session_state:
        st.session_state[clave] = []


def aplicar_filtros(datos, excluir=None):

    resultado = datos.copy()

    for nombre in filtros:

        if nombre == excluir:
            continue

        seleccion = st.session_state[
            f"filtro_{nombre}"
        ]

        if seleccion:

            resultado = resultado[
                resultado[columnas[nombre]].isin(seleccion)
            ]

    return resultado


for nombre in filtros:

    clave = f"filtro_{nombre}"

    columna = columnas[nombre]

    datos_opciones = aplicar_filtros(
        df,
        excluir=nombre
    )

    opciones = sorted(
        datos_opciones[columna].unique().tolist()
    )

    st.session_state[clave] = [
        valor
        for valor in st.session_state[clave]
        if valor in opciones
    ]

    st.sidebar.multiselect(
        nombre,
        options=opciones,
        key=clave,
        placeholder="Todos"
    )


# -----------------------------------------
# 8. DATOS FILTRADOS
# -----------------------------------------

df_filtrado = aplicar_filtros(df)


# -----------------------------------------
# 9. INDICADORES PRINCIPALES
# -----------------------------------------

st.markdown("## Resumen general")

c1, c2, c3 = st.columns(3)

metricas = [
    ("Estudiantes encontrados", len(df_filtrado), ROJO),
    ("Total de registros", len(df), AZUL),
    (
        "Programas disponibles",
        df_filtrado[columnas["Programa"]].nunique(),
        ROJO
    )
]

for col, (titulo, valor, color) in zip(
    [c1, c2, c3],
    metricas
):

    with col:

        st.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-label">{titulo}</div>
                <div class="metric-value" style="color:{color}">
                    {valor:,}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

st.write("")


# -----------------------------------------
# 10. TEXTOS ALEATORIOS POR CATEGORÍA
# -----------------------------------------

mensajes = {

    "Tipo de inscripción": [
        "Cada inscripción representa una oportunidad para avanzar en la formación académica.",
        "Conocer los tipos de inscripción permite comprender el comportamiento de la matrícula.",
        "La información de inscripción ayuda a identificar las preferencias de los estudiantes."
    ],

    "Programa": [
        "Los programas académicos reflejan la diversidad de opciones de formación profesional.",
        "Analizar los programas permite conocer cuáles tienen mayor participación estudiantil.",
        "Cada programa representa una oportunidad de aprendizaje y desarrollo profesional."
    ],

    "Sexo biológico": [
        "Esta categoría permite observar la distribución de los registros según el sexo biológico.",
        "Los datos permiten conocer la composición de la población estudiantil registrada.",
        "La información estadística facilita la comprensión de la distribución de estudiantes."
    ]
}


# -----------------------------------------
# 11. FUNCIÓN PARA CREAR GRÁFICOS
# -----------------------------------------

def crear_grafico(datos, nombre, columna):

    frecuencias = (
        datos[columna]
        .value_counts()
        .reset_index()
    )

    frecuencias.columns = [
        "Categoría",
        "Cantidad"
    ]

    frecuencias = frecuencias.sort_values(
        "Cantidad",
        ascending=True
    )

    total = frecuencias["Cantidad"].sum()

    frecuencias["Porcentaje"] = (
        frecuencias["Cantidad"] / total * 100
    ).round(1)

    fig = px.bar(
        frecuencias,
        x="Cantidad",
        y="Categoría",
        orientation="h",
        text="Cantidad",
        color="Porcentaje",
        color_continuous_scale=[
            AZUL,
            ROJO
        ],
        hover_data={
            "Cantidad": True,
            "Porcentaje": True
        }
    )

    fig.update_traces(
        textposition="outside",
        textfont=dict(
            size=12,
            color="#344054"
        ),
        marker_line_width=0,
        cliponaxis=False
    )

    fig.update_layout(
        height=max(380, len(frecuencias) * 45),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            family="Arial",
            color="#344054",
            size=12
        ),
        margin=dict(
            l=20,
            r=55,
            t=30,
            b=30
        ),
        xaxis=dict(
            title="Cantidad de estudiantes",
            showgrid=True,
            gridcolor="#EDF1F7",
            zeroline=False
        ),
        yaxis=dict(
            title="",
            showgrid=False,
            automargin=True
        ),
        coloraxis_showscale=False,
        showlegend=False,
        bargap=0.35
    )

    return fig, frecuencias


# -----------------------------------------
# 12. PESTAÑAS POR CATEGORÍA
# -----------------------------------------

st.markdown("## Análisis por categorías")

pestanas = st.tabs([
    "📋 Tipo de inscripción",
    "🎓 Programa",
    "👥 Sexo biológico"
])

for pestana, nombre in zip(pestanas, filtros):

    with pestana:

        st.markdown(
            f"### Distribución por {nombre}"
        )

        mensaje = random.choice(
            mensajes[nombre]
        )

        st.markdown(
            f'<div class="category-text">💡 {mensaje}</div>',
            unsafe_allow_html=True
        )

        columna = columnas[nombre]

        if df_filtrado.empty:

            st.warning(
                "No hay información disponible para los filtros seleccionados."
            )

            continue

        fig, frecuencias = crear_grafico(
            df_filtrado,
            nombre,
            columna
        )

        total_categoria = len(df_filtrado)

        categoria_principal = (
            frecuencias
            .sort_values("Cantidad", ascending=False)
            .iloc[0]
        )

        m1, m2, m3 = st.columns(3)

        with m1:
            st.metric(
                "Total de estudiantes",
                f"{total_categoria:,}"
            )

        with m2:
            st.metric(
                "Categorías registradas",
                f"{len(frecuencias):,}"
            )

        with m3:
            st.metric(
                "Categoría predominante",
                str(categoria_principal["Categoría"])[:25]
            )

        st.write("")

        st.markdown("#### Gráfico de distribución")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.markdown("#### Detalle estadístico")

        detalle = frecuencias.sort_values(
            "Cantidad",
            ascending=False
        ).copy()

        detalle["Porcentaje"] = (
            detalle["Porcentaje"].astype(str) + "%"
        )

        st.dataframe(
            detalle,
            use_container_width=True,
            hide_index=True
        )


# -----------------------------------------
# 13. TABLA GENERAL
# -----------------------------------------

st.divider()

with st.expander("📑 Consultar registros filtrados"):

    st.dataframe(
        df_filtrado,
        use_container_width=True,
        hide_index=True
    )


# -----------------------------------------
# 14. DESCARGAR INFORMACIÓN
# -----------------------------------------

st.markdown("### Exportar información")

st.download_button(
    label="⬇️ Descargar datos filtrados",
    data=df_filtrado.to_csv(
        index=False
    ).encode("utf-8-sig"),
    file_name="estudiantes_filtrados.csv",
    mime="text/csv"
)

st.caption(
    "Dashboard de análisis estadístico | Colegio Mayor de Antioquia"
)

