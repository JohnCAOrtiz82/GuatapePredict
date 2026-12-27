# ==============================================================================
# 13. Cabecera e identidad visual de la aplicación
# ==============================================================================
import streamlit as st

st.set_page_config(
    page_title="GuatapéPredict",
    page_icon="🚢",
    layout="wide"
)

# Definir los estilos y la estructura HTML de la cabecera institucional
st.html("""
<style>
    .cabecera {
        display: flex;
        align-items: center;
        gap: 30px;
        background: #0B253A;
        padding: 25px 35px;
        border-radius: 14px;
        border-bottom: 5px solid #26C6BA;
    }
    .logo {
        width: 300px;
        max-width: 100%;
        background: #FFFFFF;
        padding: 12px;
        border-radius: 10px;
    }
    .titulo {
        color: #FFFFFF;
        font-size: 28px;
        font-weight: 700;
    }
    .subtitulo {
        color: #26C6BA;
        font-size: 19px;
    }
    .descripcion {
        color: #B5CCD9;
        font-size: 15px;
        margin-top: 10px;
    }
    @media (max-width: 700px) {
        .cabecera {
            flex-direction: column;
            text-align: center;
        }
    }
</style>
<div class="cabecera">
    <img class="logo"
        src="https://drive.google.com/thumbnail?id=1_pxyiAxmUKAVjDNe2-x95HcTwtFJv2aj&sz=w800" alt="Logotipo">
    <div>
        <div class="titulo">Predicción de la demanda de pasajeros</div>
        <div class="subtitulo">Embarcadero Único Guatapé</div>
        <div class="descripcion">Análisis histórico y pronóstico de demanda</div>
    </div>
</div>
""")
# 13.1. Navegación — Creación de pestañas principales
tab1, tab2, tab3, tab4, tab5 = st.tabs([
	"Resumen",
	"Exploración de datos",
	"Demanda histórica",
	"Evaluación de modelos",
	"Pronóstico"
])
# Pestaña 1: Resumen operativo
with tab1:
	st.header("Resumen operativo")
# Pestaña 2: Exploración de datos
with tab2:
	st.header("Exploración de datos")
# Pestaña 3: Demanda histórica
with tab3:
	st.header("Demanda histórica")
# Pestaña 4: Evaluación comparativa
with tab4:
	st.header("Evaluación de modelos")
# Pestaña 5: Pronóstico de demanda
with tab5:
	st.header("Pronóstico de demanda")
# ==============================================================================
# 13.2. Exploración de datos — Consulta y filtrado dinámico
# ==============================================================================
import os
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

import pandas as pd

# Nombres amigables para los conjuntos de datos
NOMBRES_CONJUNTOS = {
    "01_Empresas": "Empresas",
    "02_Embarcaciones": "Embarcaciones",
    "03_Categorias": "Categorías",
    "Reservas": "Reservas",
}

# Subtítulos descriptivos por conjunto
SUBTITULOS_CONJUNTOS = {
    "01_Empresas": "Empresas · Catálogo operativo",
    "02_Embarcaciones": "Embarcaciones · Flota registrada",
    "03_Categorias": "Categorías · Tipos de embarcación",
}

# Nombres amigables en español para las columnas de todos los conjuntos
NOMBRES_COLUMNAS = {
    # Reservas
    "fecha_salida": "Fecha",
    "id_reserva": "ID reserva",
    "empresa_embarcacion": "Empresa",
    "nombre_embarcacion": "Embarcación",
    "tipo_embarcacion": "Tipo",
    "numero_pasajeros": "Pasajeros",
    "hora_salida": "Hora de salida",
    "nombre_completo": "Nombre completo",
    "tipo_documento": "Tipo de documento",
    "numero_documento": "Número de documento",
    "email_contacto": "Correo electrónico",
    "telefono_contacto": "Teléfono",
    "autorizacion_datos": "Autorización de datos",
    "id_empresa": "ID empresa",
    "id_registro_turnero": "ID turnero",
    "fecha_hora_registro": "Fecha registro",
    "fecha_hora_recepcion": "Fecha recepción",
    "estado_reserva": "Estado",
    "origen": "Origen",
    "Año archivo": "Año",
    # Catálogos
    "ID empresa": "ID empresa",
    "Empresa normalizada": "Empresa",
    "Empresa publicada": "Empresa publicada",
    "ID registro": "ID embarcación",
    "Categoría": "Categoría",
    "ID categoría": "ID categoría",
    "Posición": "Posición",
    "Estado publicado": "Estado",
    "Tarifa ref. COP": "Tarifa ref. (COP)",
    "Unidad de cobro": "Unidad de cobro",
    "Total registros": "Total flota",
    "Registros": "Total flota",
    "En turno": "En turno",
    "Suspendidos": "Suspendidos",
    "LANCHA TAXI": "Lancha taxi",
    "DEPORTIVA": "Deportiva",
    "PLANCHÓN": "Planchón",
    "CARGUERO": "Carguero",
    "BARCO": "Barco",
    "YATE": "Yate",
}

# Etiquetas cortas para los filtros del panel lateral
ETIQUETAS_FILTROS = {
    "fecha_salida": "Fecha de salida",
    "tipo_embarcacion": "Tipo de embarcación",
    "numero_pasajeros": "Pasajeros",
    "id_reserva": "Buscar reserva",
    "id_registro_turnero": "Buscar turnero",
    "ID registro": "Buscar embarcación",
    "Empresa normalizada": "Empresa",
    "Estado publicado": "Estado",
    "Tarifa ref. COP": "Tarifa ref. (COP)",
    "Total registros": "Total flota",
}

# Columnas visibles por defecto en la tabla (el resto se activa desde "Columnas")
COLUMNAS_COMPACTAS = {
    "Reservas": [
        "fecha_salida",
        "id_reserva",
        "empresa_embarcacion",
        "nombre_embarcacion",
        "tipo_embarcacion",
        "numero_pasajeros",
    ],
    "02_Embarcaciones": [
        "ID registro",
        "Empresa normalizada",
        "Categoría",
        "Posición",
        "Estado publicado",
        "Tarifa ref. COP",
    ],
}

# Columnas numéricas principales que se resaltan en negrita y alinean a la derecha
COLUMNAS_DESTACADAS = {"numero_pasajeros", "Total registros", "Registros"}

# Opciones de registros por página
OPCIONES_PAGINA = [8, 10, 25, 50, 100]

# Umbral máximo de valores únicos para tratar texto como selector múltiple
UMBRAL_CATEGORICO = 60

# Patrón ISO para detección de columnas de fecha/hora almacenadas como texto
PATRON_FECHA_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}(?:[ T]\d{2}:\d{2}(?::\d{2})?)?$")


def _svg_data_uri(svg_paths, color="#1E3546"):
    """Convierte iconos SVG simples en data-URI para CSS o etiquetas <img>."""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{svg_paths}</svg>'
    )
    return f"data:image/svg+xml,{quote(svg)}"


def _css_svg_url(svg_paths, color="#1E3546"):
    """Devuelve la expresión CSS url(...) para usar un icono SVG en pseudo-elementos."""
    return f'url("{_svg_data_uri(svg_paths, color)}")'


def _img_svg(svg_paths, size=24, color="#0C283B", alt=""):
    """Devuelve un <img> vectorial que no es eliminado por el sanitizador de st.html()."""
    uri = _svg_data_uri(svg_paths, color)
    return (
        f'<img src="{uri}" width="{size}" height="{size}" alt="{escape(alt)}" '
        f'style="display:block;flex-shrink:0;width:{size}px;height:{size}px;" />'
    )


def _slug_clave(texto):
    """Genera una clave estable y segura para widgets de Streamlit."""
    limpio = re.sub(r"[^a-zA-Z0-9]+", "_", str(texto)).strip("_").lower()
    return limpio or "col"


def _fmt_entero(valor):
    """Formatea enteros con separador de miles en estilo colombiano (punto)."""
    return f"{int(valor):,}".replace(",", ".")


def _nombre_amigable(grupo):
    """Devuelve el nombre legible en español para un conjunto de datos."""
    if grupo in NOMBRES_CONJUNTOS:
        return NOMBRES_CONJUNTOS[grupo]
    limpio = re.sub(r"^\d+[_\-\s]+", "", grupo)
    limpio = re.sub(r"[_\-]+", " ", limpio).strip()
    return limpio.title() if limpio else grupo


def _etiqueta_col(col):
    """Devuelve el nombre amigable en español para una columna."""
    return NOMBRES_COLUMNAS.get(col, str(col).replace("_", " ").capitalize())


def _etiqueta_filtro(col):
    """Devuelve la etiqueta amigable para el control de filtro en el panel lateral."""
    return ETIQUETAS_FILTROS.get(col, _etiqueta_col(col))


def _resolver_directorio_datos():
    """Localiza los datos de forma compatible con Colab y Streamlit Cloud."""
    candidatos = []
    env_dir = os.environ.get("GUATAPE_DATA_DIR")
    if env_dir:
        candidatos.append(Path(env_dir))
    base_app = Path(__file__).resolve().parent
    candidatos.extend([
        base_app / "datos",
        Path.cwd() / "datos",
        (Path(__file__).resolve().parent / "datos"),
    ])
    for ruta in candidatos:
        if ruta.exists() and any(ruta.rglob("*.csv")):
            return ruta
    return candidatos[0] if candidatos else Path("datos")


def _leer_csv_rapido(ruta):
    """Lee un CSV usando motor C por defecto y autodetección como respaldo."""
    try:
        df_tmp = pd.read_csv(ruta, encoding="utf-8-sig")
        if df_tmp.shape[1] == 1:
            primera = str(df_tmp.columns[0])
            if any(sep in primera for sep in (";", "\t", "|")):
                return pd.read_csv(ruta, sep=None, engine="python", encoding="utf-8-sig")
        return df_tmp
    except Exception:
        return pd.read_csv(ruta, sep=None, engine="python", encoding="utf-8-sig")


def _es_columna_fecha(serie):
    """Detecta si una columna contiene fechas nativas o cadenas en formato ISO."""
    if pd.api.types.is_datetime64_any_dtype(serie):
        return True
    if not (pd.api.types.is_object_dtype(serie) or pd.api.types.is_string_dtype(serie)):
        return False
    muestra = serie.dropna().astype(str).str.strip()
    if muestra.empty:
        return False
    if len(muestra) > 200:
        muestra = muestra.head(200)
    return muestra.str.match(PATRON_FECHA_ISO).mean() >= 0.9


@st.cache_data(show_spinner="Cargando conjunto de datos...")
def cargar_datos_exploracion(firmas_archivos):
    """Carga, concatena y precalcula series de fecha usando firmas de archivo."""
    tablas = []
    for ruta_str, _tam, _mtime in firmas_archivos:
        tabla = _leer_csv_rapido(ruta_str)
        anio = re.search(r"(?<!\d)(19|20)\d{2}(?!\d)", Path(ruta_str).stem)
        if anio:
            tabla["Año archivo"] = int(anio.group())
        tablas.append(tabla)
    combinado = pd.concat(tablas, ignore_index=True)

    # Precalcular series datetime y columnas buscables para filtrado ultrarrápido
    fechas_cache = {}
    for col in combinado.columns:
        if col == "Año archivo":
            continue
        if _es_columna_fecha(combinado[col]):
            convertida = pd.to_datetime(combinado[col], errors="coerce")
            if convertida.notna().any():
                fechas_cache[col] = convertida

    return combinado, fechas_cache


def _clasificar_columnas(df, columnas_fecha):
    """Clasifica dinámicamente cada columna en fecha, numerico, categorico o texto."""
    tipos = {}
    set_fechas = set(columnas_fecha)
    for col in df.columns:
        serie = df[col]
        n_unicos = int(serie.nunique(dropna=True))
        if col in set_fechas:
            tipos[col] = "fecha"
        elif pd.api.types.is_numeric_dtype(serie) and not pd.api.types.is_bool_dtype(serie):
            tipos[col] = "numerico" if n_unicos >= 2 else "categorico"
        elif pd.api.types.is_bool_dtype(serie) or n_unicos <= UMBRAL_CATEGORICO:
            tipos[col] = "categorico"
        else:
            tipos[col] = "texto"
    return tipos


def _filtros_principales(df, tipos):
    """Define los filtros visibles por defecto en el panel lateral según el dataset."""
    preferencias = [
        ("fecha", ("fecha_salida",)),
        ("categorico", ("tipo_embarcacion", "Categoría", "Empresa normalizada")),
        ("numerico", ("numero_pasajeros", "Tarifa ref. COP", "Total registros")),
        ("texto", ("id_reserva", "ID registro")),
    ]
    elegidas = []
    for tipo_obj, prefs in preferencias:
        candidatas = [
            c for c in df.columns
            if c != "Año archivo" and tipos.get(c) == tipo_obj and df[c].nunique(dropna=True) >= 2
        ]
        if not candidatas:
            continue
        elegidas.append(next((c for c in prefs if c in candidatas), candidatas[0]))

    # Si es Embarcaciones, incluir también Estado publicado como filtro principal
    if "Estado publicado" in df.columns and "Estado publicado" not in elegidas:
        elegidas.insert(min(1, len(elegidas)), "Estado publicado")
    return elegidas[:4]


def _serializar_csv(dataframe):
    """Serializa el DataFrame completo a CSV UTF-8 con BOM solo bajo demanda."""
    return dataframe.to_csv(index=False).encode("utf-8-sig")


def _subtitulo_conjunto(conjunto_id, df):
    """Construye el subtítulo contextual que acompaña al encabezado principal."""
    if conjunto_id in SUBTITULOS_CONJUNTOS:
        return SUBTITULOS_CONJUNTOS[conjunto_id]
    nombre = _nombre_amigable(conjunto_id)
    if "Año archivo" in df.columns:
        anios = sorted(int(a) for a in df["Año archivo"].dropna().unique())
        if len(anios) > 1:
            return f"{nombre} · {anios[0]}–{anios[-1]}"
        if len(anios) == 1:
            return f"{nombre} · {anios[0]}"
    return f"{nombre} · {_fmt_entero(len(df))} registros"


def _formatear_valor_celda(col, val, tipo):
    """Aplica formato visual amigable a una celda sin alterar el dato original."""
    if pd.isna(val):
        return "—"
    if col == "Año archivo":
        return str(int(val))
    if col == "Tarifa ref. COP":
        return f"$ {_fmt_entero(val)}"
    if tipo == "fecha":
        texto = str(val).strip()
        m_dt = re.match(r"^(\d{4})-(\d{2})-(\d{2})(?:[ T](\d{2}:\d{2}))?", texto)
        if m_dt:
            anio, mes, dia, hora = m_dt.groups()
            return f"{dia}/{mes}/{anio} {hora}" if hora else f"{dia}/{mes}/{anio}"
        return texto
    if tipo == "numerico":
        if isinstance(val, (int,)) or (isinstance(val, float) and val.is_integer()):
            return _fmt_entero(val)
        return f"{val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return str(val)


def _limpiar_todo(prefijo, anios_todos):
    """Callback que restablece filtros, extras, búsqueda global y página a 1."""
    patrones_borrar = (
        f"{prefijo}_filtro_",
        f"{prefijo}_min_",
        f"{prefijo}_max_",
        f"{prefijo}_f_ini_",
        f"{prefijo}_f_fin_",
        f"{prefijo}_slider_",
    )
    for k in list(st.session_state.keys()):
        if k.startswith(patrones_borrar):
            del st.session_state[k]
    if anios_todos:
        st.session_state[f"{prefijo}_anios_activos"] = list(anios_todos)
    st.session_state[f"{prefijo}_filtros_extra"] = []
    st.session_state[f"{prefijo}_buscar_global"] = ""
    st.session_state[f"{prefijo}_pagina"] = 1


def _toggle_anio(prefijo, anio, anios_todos):
    """Callback que activa o desactiva un botón de año."""
    clave = f"{prefijo}_anios_activos"
    actuales = list(st.session_state.get(clave, anios_todos))
    if anio in actuales:
        actuales.remove(anio)
    else:
        actuales.append(anio)
    st.session_state[clave] = sorted(actuales)
    st.session_state[f"{prefijo}_pagina"] = 1


def _agregar_filtro_extra(prefijo, columna):
    """Callback que incorpora un nuevo filtro dinámico elegido por el usuario."""
    clave = f"{prefijo}_filtros_extra"
    actuales = list(st.session_state.get(clave, []))
    if columna not in actuales:
        actuales.append(columna)
    st.session_state[clave] = actuales
    st.session_state[f"{prefijo}_pagina"] = 1


def _quitar_filtro_extra(prefijo, columna):
    """Callback que retira un filtro dinámico y limpia su estado asociado."""
    clave = f"{prefijo}_filtros_extra"
    slug = _slug_clave(columna)
    actuales = [c for c in st.session_state.get(clave, []) if c != columna]
    st.session_state[clave] = actuales
    for p in ("filtro_", "min_", "max_", "f_ini_", "f_fin_", "slider_"):
        k = f"{prefijo}_{p}{slug}"
        if k in st.session_state:
            del st.session_state[k]
    st.session_state[f"{prefijo}_pagina"] = 1


def _sync_slider_a_num(clave_slider, clave_min, clave_max):
    """Sincroniza los campos Mín/Máx cuando el usuario mueve el deslizador."""
    v_min, v_max = st.session_state[clave_slider]
    st.session_state[clave_min] = v_min
    st.session_state[clave_max] = v_max


def _sync_num_a_slider(clave_slider, clave_min, clave_max, lim_min, lim_max):
    """Sincroniza el deslizador cuando el usuario edita los campos Mín o Máx."""
    a = st.session_state[clave_min]
    b = st.session_state[clave_max]
    a = max(lim_min, min(a, lim_max))
    b = max(lim_min, min(b, lim_max))
    if a > b:
        a, b = b, a
    st.session_state[clave_min] = a
    st.session_state[clave_max] = b
    st.session_state[clave_slider] = (a, b)


def _toggle_direccion_orden(clave_dir):
    """Alterna la dirección de ordenamiento entre ascendente y descendente."""
    st.session_state[clave_dir] = not st.session_state.get(clave_dir, True)


def _ir_a_pagina(clave_pagina, destino):
    """Callback para navegar a una página específica."""
    st.session_state[clave_pagina] = int(destino)


def _set_columnas_visibles(clave_cols, clave_ms, lista_cols):
    """Callback para aplicar un conjunto rápido de columnas visibles."""
    copia = list(lista_cols)
    st.session_state[clave_cols] = copia
    st.session_state[clave_ms] = copia


def _calcular_items_paginacion(pagina_actual, total_paginas):
    """Calcula la secuencia compacta de botones de página (ej: 1 2 3 4 5 ... 4517)."""
    if total_paginas <= 7:
        return list(range(1, total_paginas + 1))
    if pagina_actual <= 4:
        return [1, 2, 3, 4, 5, "...", total_paginas]
    if pagina_actual >= total_paginas - 3:
        return [1, "...", total_paginas - 4, total_paginas - 3, total_paginas - 2, total_paginas - 1, total_paginas]
    return [1, "...", pagina_actual - 1, pagina_actual, pagina_actual + 1, "...", total_paginas]


def _render_css_global_exploracion():
    """Inyecta el tema visual GuatapéPredict (#0C283B, #23C7B7, #F3F7FA) sin rojo."""
    ico_home = _css_svg_url('<path d="M3 10.5 12 3l9 7.5"></path><path d="M5 10v10h14V10"></path>')
    ico_home_on = _css_svg_url('<path d="M3 10.5 12 3l9 7.5"></path><path d="M5 10v10h14V10"></path>', "#0E8F83")
    ico_chart = _css_svg_url('<path d="M4 20V10"></path><path d="M12 20V4"></path><path d="M20 20v-7"></path>')
    ico_chart_on = _css_svg_url('<path d="M4 20V10"></path><path d="M12 20V4"></path><path d="M20 20v-7"></path>', "#0E8F83")
    ico_cal = _css_svg_url('<rect x="3" y="4" width="18" height="18" rx="2"></rect><path d="M16 2v4M8 2v4M3 10h18"></path>')
    ico_cal_on = _css_svg_url('<rect x="3" y="4" width="18" height="18" rx="2"></rect><path d="M16 2v4M8 2v4M3 10h18"></path>', "#0E8F83")
    ico_layers = _css_svg_url('<polygon points="12 2 2 7 12 12 22 7 12 2"></polygon><polyline points="2 17 12 22 22 17"></polyline><polyline points="2 12 12 17 22 12"></polyline>')
    ico_layers_on = _css_svg_url('<polygon points="12 2 2 7 12 12 22 7 12 2"></polygon><polyline points="2 17 12 22 22 17"></polyline><polyline points="2 12 12 17 22 12"></polyline>', "#0E8F83")
    ico_trend = _css_svg_url('<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"></polyline><polyline points="16 7 22 7 22 13"></polyline>')
    ico_trend_on = _css_svg_url('<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"></polyline><polyline points="16 7 22 7 22 13"></polyline>', "#0E8F83")

    st.html(f"""
    <style>
        /* Variables globales y fondo claro #F3F7FA */
        :root {{
            --primary-color: #23C7B7 !important;
            --st-primary-color: #23C7B7 !important;
            --gp-navy: #0C283B;
            --gp-teal: #23C7B7;
            --gp-teal-dark: #0E8F83;
            --gp-mint: #E2F7F4;
            --gp-bg: #F3F7FA;
            --gp-border: #DCE6EE;
        }}
        .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
            background-color: #F3F7FA !important;
            color: #0C283B;
        }}
        [data-testid="stHeader"], [data-testid="stToolbar"] {{
            background: transparent !important;
            display: none !important;
        }}
        [data-testid="stDecoration"] {{
            display: none !important;
        }}
        [data-testid="stMainBlockContainer"] {{
            padding-top: 0.9rem !important;
            padding-bottom: 2rem !important;
            padding-left: 1.6rem !important;
            padding-right: 1.6rem !important;
            max-width: 100% !important;
        }}

        /* Barra de pestañas blanca compatible con React Aria (Streamlit 1.69+) */
        [role="tablist"] {{
            background: #FFFFFF !important;
            border: 1px solid #DCE6EE !important;
            border-radius: 12px !important;
            padding: 0 22px !important;
            gap: 26px !important;
            box-shadow: 0 2px 8px rgba(12, 40, 59, 0.05) !important;
            margin-top: 0.45rem !important;
            margin-bottom: 1rem !important;
            align-items: stretch !important;
            border-bottom: 1px solid #DCE6EE !important;
        }}
        [data-testid="stTab"] {{
            position: relative !important;
            color: #1F3748 !important;
            font-weight: 500 !important;
            font-size: 14.5px !important;
            padding: 13px 6px 14px 6px !important;
            display: inline-flex !important;
            align-items: center !important;
            gap: 7px !important;
            background: transparent !important;
            cursor: pointer !important;
            border: none !important;
            outline: none !important;
        }}
        [data-testid="stTab"]::before {{
            content: "";
            display: inline-block;
            width: 18px;
            height: 18px;
            background-size: contain;
            background-repeat: no-repeat;
            background-position: center;
            flex-shrink: 0;
        }}
        [data-testid="stTab"][data-key="0"]::before {{ background-image: {ico_home}; }}
        [data-testid="stTab"][data-key="0"][aria-selected="true"]::before {{ background-image: {ico_home_on}; }}
        [data-testid="stTab"][data-key="1"]::before {{ background-image: {ico_chart}; }}
        [data-testid="stTab"][data-key="1"][aria-selected="true"]::before {{ background-image: {ico_chart_on}; }}
        [data-testid="stTab"][data-key="2"]::before {{ background-image: {ico_cal}; }}
        [data-testid="stTab"][data-key="2"][aria-selected="true"]::before {{ background-image: {ico_cal_on}; }}
        [data-testid="stTab"][data-key="3"]::before {{ background-image: {ico_layers}; }}
        [data-testid="stTab"][data-key="3"][aria-selected="true"]::before {{ background-image: {ico_layers_on}; }}
        [data-testid="stTab"][data-key="4"]::before {{ background-image: {ico_trend}; }}
        [data-testid="stTab"][data-key="4"][aria-selected="true"]::before {{ background-image: {ico_trend_on}; }}

        [data-testid="stTab"][aria-selected="true"],
        [data-testid="stTab"][data-selected="true"] {{
            color: #0E8F83 !important;
            font-weight: 700 !important;
        }}
        [data-testid="stTab"][aria-selected="true"] p,
        [data-testid="stTab"][data-selected="true"] p {{
            color: #0E8F83 !important;
            font-weight: 700 !important;
        }}
        [data-testid="stTab"]:hover,
        [data-testid="stTab"]:hover p {{
            color: #0E8F83 !important;
        }}
        [data-testid="stTab"] p {{
            margin: 0 !important;
            font-size: 14.5px !important;
            color: inherit !important;
        }}
        [data-testid="stTab"] .react-aria-SelectionIndicator {{
            background-color: #16B0A1 !important;
            background: #16B0A1 !important;
            height: 3.5px !important;
            border-radius: 3px 3px 0 0 !important;
        }}
        /* Ocultar el encabezado simple duplicado creado por el bloque 13.1 dentro de tab2 */
        [role="tabpanel"][id$="-tabpanel-1"] > div > div > [data-testid="stElementContainer"]:has([data-testid="stHeading"]),
        [role="tabpanel"][id$="-tabpanel-1"] > div > [data-testid="stElementContainer"]:has([data-testid="stHeading"]),
        [role="tabpanel"][id$="-tabpanel-1"] [data-testid="stHeading"] {{
            display: none !important;
            margin: 0 !important;
            padding: 0 !important;
            height: 0 !important;
        }}

        /* Tarjeta blanca del panel lateral de filtros */
        .st-key-gp_filter_card {{
            background: #FFFFFF !important;
            border: 1px solid #DCE6EE !important;
            border-radius: 14px !important;
            padding: 16px 15px 14px 15px !important;
            box-shadow: 0 3px 12px rgba(12, 40, 59, 0.05) !important;
        }}
        .st-key-gp_filter_card [data-testid="stWidgetLabel"] p {{
            color: #0C283B !important;
            font-size: 13px !important;
            font-weight: 700 !important;
            margin-bottom: 2px !important;
        }}
        .st-key-gp_filter_card [data-testid="stVerticalBlock"] {{
            gap: 0.55rem !important;
        }}

        /* Tarjeta blanca principal de la tabla */
        .st-key-gp_table_card {{
            background: #FFFFFF !important;
            border: 1px solid #DCE6EE !important;
            border-radius: 14px !important;
            padding: 16px 18px 14px 18px !important;
            box-shadow: 0 3px 12px rgba(12, 40, 59, 0.05) !important;
        }}

        /* Encabezado interno del panel de filtros */
        .gp-panel-title {{
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 15.5px;
            font-weight: 700;
            color: #0C283B;
            padding-top: 3px;
        }}

        /* Enlaces de acción turquesa (Restablecer / Limpiar filtros) */
        [class*="st-key-gp_reset_top_"] button,
        [class*="st-key-gp_clear_bottom_"] button {{
            background: transparent !important;
            border: none !important;
            color: #0E8F83 !important;
            font-weight: 600 !important;
            font-size: 13px !important;
            padding: 2px 4px !important;
            box-shadow: none !important;
        }}
        [class*="st-key-gp_reset_top_"] button:hover,
        [class*="st-key-gp_clear_bottom_"] button:hover {{
            color: #0C283B !important;
            background: #E8F8F6 !important;
            border-radius: 8px !important;
        }}

        /* Botones de selección de años (activo turquesa / inactivo blanco) */
        [class*="st-key-gp_yr_on_"] button {{
            background: #E2F8F5 !important;
            border: 1.5px solid #1CB5A6 !important;
            color: #0C283B !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
            font-size: 13px !important;
            padding: 5px 6px !important;
            min-height: 34px !important;
        }}
        [class*="st-key-gp_yr_on_"] button:hover {{
            background: #CFF3EE !important;
            border-color: #0E8F83 !important;
        }}
        [class*="st-key-gp_yr_off_"] button {{
            background: #FFFFFF !important;
            border: 1px solid #CFDCE5 !important;
            color: #365063 !important;
            border-radius: 8px !important;
            font-weight: 500 !important;
            font-size: 13px !important;
            padding: 5px 6px !important;
            min-height: 34px !important;
        }}
        [class*="st-key-gp_yr_off_"] button:hover {{
            border-color: #23C7B7 !important;
            color: #0C283B !important;
            background: #F4FBFA !important;
        }}

        /* Botón "+ Añadir filtro" y "Exportar CSV" en borde turquesa */
        [class*="st-key-gp_add_pop_"] button,
        [class*="st-key-gp_export_btn_"] button {{
            background: #FFFFFF !important;
            border: 1.5px solid #23C7B7 !important;
            color: #0D7D72 !important;
            font-weight: 700 !important;
            font-size: 13px !important;
            border-radius: 9px !important;
            min-height: 38px !important;
            box-shadow: none !important;
        }}
        [class*="st-key-gp_add_pop_"] button:hover,
        [class*="st-key-gp_export_btn_"] button:hover {{
            background: #E2F8F5 !important;
            border-color: #0E8F83 !important;
            color: #0C283B !important;
        }}

        /* Botón "Columnas" y alternador de orden */
        [class*="st-key-gp_cols_pop_"] button,
        [class*="st-key-gp_sort_dir_"] button {{
            background: #FFFFFF !important;
            border: 1px solid #CFDCE5 !important;
            color: #0C283B !important;
            font-weight: 600 !important;
            font-size: 13px !important;
            border-radius: 9px !important;
            min-height: 38px !important;
        }}
        [class*="st-key-gp_cols_pop_"] button:hover,
        [class*="st-key-gp_sort_dir_"] button:hover {{
            border-color: #23C7B7 !important;
            color: #0E8F83 !important;
        }}

        /* Botón pequeño "×" para eliminar filtros añadidos */
        [class*="st-key-gp_rm_extra_"] button {{
            background: transparent !important;
            border: 1px solid #E1EBF2 !important;
            color: #5C7485 !important;
            border-radius: 6px !important;
            min-height: 24px !important;
            height: 24px !important;
            padding: 0 6px !important;
            font-size: 12px !important;
        }}
        [class*="st-key-gp_rm_extra_"] button:hover {{
            background: #EAF6F5 !important;
            border-color: #23C7B7 !important;
            color: #0C283B !important;
        }}

        /* Eliminación total del color rojo predeterminado en slider React Aria (1.69+) */
        [data-testid="stSlider"] [data-rac][style*="touch-action: none"][style*="position: absolute"] {{
            background-color: #FFFFFF !important;
            background: #FFFFFF !important;
            border: 2.5px solid #16B0A1 !important;
            box-shadow: 0 1px 4px rgba(12, 40, 59, 0.22) !important;
            height: 15px !important;
            width: 15px !important;
        }}
        [data-testid="stSlider"] [role="group"] > div > div:first-child {{
            background: #23C7B7 !important;
            background-color: #23C7B7 !important;
            height: 4px !important;
        }}
        [data-testid="stSlider"] div[style*="rgb(197, 57, 72)"],
        [data-testid="stSlider"] div[style*="rgb(255, 75, 75)"],
        [data-baseweb="slider"] div[style*="rgb(255, 75, 75)"] {{
            background-color: #23C7B7 !important;
            background: #23C7B7 !important;
        }}
        [data-testid="stSliderThumbValue"] {{
            color: #0E8F83 !important;
            font-weight: 700 !important;
        }}
        [data-testid="stSliderTickBar"] {{
            display: none !important;
        }}
        /* Compactar inputs de fecha para mostrar DD/MM/YYYY completo sin recorte */
        [data-testid="stDateInputField"] {{
            padding-left: 7px !important;
            padding-right: 4px !important;
            gap: 2px !important;
            border-radius: 8px !important;
            border-color: #CFDCE5 !important;
            background: #FFFFFF !important;
            min-height: 36px !important;
        }}
        [data-testid="stDateInputField"]:focus-within {{
            border-color: #23C7B7 !important;
            box-shadow: 0 0 0 1px #23C7B7 !important;
        }}
        .react-aria-DateField {{
            font-size: 12.2px !important;
            color: #0C283B !important;
            font-weight: 500 !important;
            letter-spacing: -0.2px !important;
        }}
        .react-aria-DateSegment {{
            padding: 0 1px !important;
        }}
        [data-testid="stDateInputField"] button {{
            padding: 2px !important;
            width: 22px !important;
            min-width: 22px !important;
            color: #4A6578 !important;
        }}
        [data-baseweb="tag"] {{
            background-color: #DCF7F3 !important;
            color: #0C6C63 !important;
            border: 1px solid #9AE6DC !important;
            border-radius: 6px !important;
        }}
        [data-baseweb="tag"] svg {{
            fill: #0E8F83 !important;
        }}
        [data-baseweb="checkbox"] input:checked + div,
        [data-testid="stCheckbox"] label span[aria-checked="true"] {{
            background-color: #16B0A1 !important;
            border-color: #16B0A1 !important;
        }}
        input:focus, select:focus, textarea:focus,
        [data-baseweb="input"]:focus-within,
        [data-baseweb="select"] > div:focus-within {{
            border-color: #23C7B7 !important;
            box-shadow: 0 0 0 1px #23C7B7 !important;
        }}
        [data-baseweb="input"], [data-baseweb="select"] > div,
        [data-testid="stTextInputRootElement"],
        [data-testid="stTextInput"] input,
        [data-testid="stNumberInputContainer"] {{
            border-radius: 8px !important;
            border-color: #CFDCE5 !important;
            background-color: #FFFFFF !important;
            background: #FFFFFF !important;
        }}
        [data-testid="stTextInputRootElement"] input {{
            color: #0C283B !important;
            font-size: 13px !important;
        }}
        [data-testid="stTextInputRootElement"]:focus-within {{
            border-color: #23C7B7 !important;
            box-shadow: 0 0 0 1px #23C7B7 !important;
        }}

        /* Título principal y subtítulo de la vista Exploración */
        .gp-page-title {{
            font-size: 27px;
            font-weight: 800;
            color: #0C283B;
            line-height: 1.15;
            margin: 2px 0 2px 0;
        }}
        .gp-page-sub {{
            font-size: 14px;
            color: #365266;
            font-weight: 500;
            margin-bottom: 12px;
        }}

        /* Tarjetas KPI con iconos circulares en menta suave */
        .gp-kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 14px;
            margin-bottom: 14px;
        }}
        .gp-kpi-card {{
            display: flex;
            align-items: center;
            gap: 14px;
            background: #FFFFFF;
            border: 1px solid #DCE6EE;
            border-radius: 14px;
            padding: 15px 16px;
            box-shadow: 0 3px 10px rgba(12, 40, 59, 0.04);
        }}
        .gp-kpi-circle {{
            width: 50px;
            height: 50px;
            border-radius: 999px;
            background: #E2F7F4;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
        .gp-kpi-label {{
            font-size: 12.5px;
            font-weight: 500;
            color: #3F596C;
            margin-bottom: 2px;
        }}
        .gp-kpi-value {{
            font-size: 26px;
            font-weight: 800;
            color: #0C283B;
            line-height: 1.1;
            letter-spacing: -0.3px;
        }}

        /* Encabezado interno de la tarjeta de tabla */
        .gp-tbl-heading {{
            display: flex;
            align-items: center;
            gap: 10px;
            flex-wrap: wrap;
            padding-top: 5px;
        }}
        .gp-tbl-name {{
            font-size: 20px;
            font-weight: 800;
            color: #0C283B;
        }}
        .gp-tbl-pill {{
            background: #D8F5F0;
            color: #0C6F66;
            font-size: 12.5px;
            font-weight: 700;
            padding: 4px 12px;
            border-radius: 999px;
        }}

        /* Etiquetas mini de controles numéricos / fechas */
        .gp-mini-lbl {{
            font-size: 12px;
            font-weight: 600;
            color: #3F596C;
            margin-bottom: -4px;
        }}
        .gp-sep-dash {{
            text-align: center;
            color: #4A6578;
            font-weight: 700;
            padding-top: 8px;
        }}
        .gp-extra-hdr {{
            font-size: 12.5px;
            font-weight: 700;
            color: #0C283B;
            padding-top: 4px;
        }}
        .gp-divider {{
            border: 0;
            border-top: 1px solid #E2EBF1;
            margin: 8px 0 4px 0;
        }}

        /* Tabla HTML limpia fiel a Diseno_Exploracion.png */
        .gp-table-wrap {{
            width: 100%;
            overflow-x: auto;
            border: 1px solid #E2EBF1;
            border-radius: 10px;
            margin-top: 6px;
        }}
        table.gp-data-table {{
            width: 100%;
            border-collapse: collapse;
            table-layout: auto;
            font-size: 13.5px;
            color: #1A3345;
        }}
        table.gp-data-table thead tr {{
            background: #E9F1F6;
            border-bottom: 1.5px solid #D3E1EB;
        }}
        table.gp-data-table th {{
            text-align: left;
            padding: 11px 14px;
            font-weight: 700;
            color: #0C283B;
            white-space: nowrap;
            font-size: 13px;
        }}
        table.gp-data-table th.num,
        table.gp-data-table td.num {{
            text-align: right;
        }}
        table.gp-data-table th .gp-th-inner {{
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }}
        table.gp-data-table th.num .gp-th-inner {{
            justify-content: flex-end;
            width: 100%;
        }}
        table.gp-data-table tbody tr {{
            background: #FFFFFF;
            border-bottom: 1px solid #E7EFF4;
            transition: background 0.12s ease;
        }}
        table.gp-data-table tbody tr:nth-child(even) {{
            background: #F6FAFC;
        }}
        table.gp-data-table tbody tr:last-child {{
            border-bottom: none;
        }}
        table.gp-data-table tbody tr:hover {{
            background: #EAF8F6;
        }}
        table.gp-data-table td {{
            padding: 10px 14px;
            white-space: nowrap;
            vertical-align: middle;
        }}
        table.gp-data-table td.bold-num {{
            font-weight: 700;
            color: #0C283B;
        }}

        /* Estado vacío */
        .gp-empty-box {{
            background: #F4F9FB;
            border: 1.5px dashed #23C7B7;
            border-radius: 12px;
            padding: 32px 20px;
            text-align: center;
            color: #0C283B;
            margin: 10px 0;
        }}
        .gp-empty-title {{
            font-size: 16.5px;
            font-weight: 700;
            margin-bottom: 6px;
        }}
        .gp-empty-sub {{
            font-size: 13.5px;
            color: #496476;
        }}

        /* Pie de paginación */
        .gp-page-summary {{
            font-size: 13px;
            color: #365266;
            font-weight: 500;
            padding-top: 8px;
        }}
        .gp-ellipsis {{
            text-align: center;
            color: #6B8292;
            font-weight: 700;
            padding-top: 7px;
            font-size: 14px;
        }}
        [class*="st-key-gp_pg_active_"] button {{
            background: #10A99B !important;
            border: 1px solid #10A99B !important;
            color: #FFFFFF !important;
            font-weight: 700 !important;
            border-radius: 8px !important;
            min-height: 34px !important;
            height: 34px !important;
            padding: 0 4px !important;
            font-size: 13px !important;
        }}
        [class*="st-key-gp_pg_btn_"] button,
        [class*="st-key-gp_pg_nav_"] button {{
            background: #FFFFFF !important;
            border: 1px solid #CFDCE5 !important;
            color: #0C283B !important;
            font-weight: 600 !important;
            border-radius: 8px !important;
            min-height: 34px !important;
            height: 34px !important;
            padding: 0 4px !important;
            font-size: 13px !important;
        }}
        [class*="st-key-gp_pg_btn_"] button:hover,
        [class*="st-key-gp_pg_nav_"] button:hover {{
            border-color: #23C7B7 !important;
            color: #0E8F83 !important;
            background: #F2FBF9 !important;
        }}
        [class*="st-key-gp_pg_nav_"] button:disabled {{
            opacity: 0.4 !important;
        }}

        /* Adaptación responsiva */
        @media (max-width: 1050px) {{
            .gp-kpi-grid {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
            }}
        }}
        @media (max-width: 600px) {{
            .gp-kpi-grid {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
    """)


def _render_kpis(total_reg, filtrados_reg, total_cols, filtros_activos):
    """Renderiza las 4 tarjetas KPI con iconos SVG reales vía <img> data-URI."""
    ico_db = _img_svg(
        '<ellipse cx="12" cy="5" rx="8" ry="3"></ellipse>'
        '<path d="M20 12c0 1.66-3.58 3-8 3s-8-1.34-8-3"></path>'
        '<path d="M4 5v14c0 1.66 3.58 3 8 3s8-1.34 8-3V5"></path>',
        size=24, color="#0C283B", alt="Base de datos",
    )
    ico_funnel = _img_svg(
        '<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"></polygon>',
        size=22, color="#0C283B", alt="Filtrados",
    )
    ico_bars = _img_svg(
        '<rect x="4" y="12" width="3.5" height="8" rx="0.8"></rect>'
        '<rect x="10.25" y="8" width="3.5" height="12" rx="0.8"></rect>'
        '<rect x="16.5" y="4" width="3.5" height="16" rx="0.8"></rect>',
        size=24, color="#0C283B", alt="Columnas",
    )
    ico_sliders = _img_svg(
        '<line x1="4" y1="6" x2="20" y2="6"></line>'
        '<line x1="4" y1="12" x2="20" y2="12"></line>'
        '<line x1="4" y1="18" x2="20" y2="18"></line>'
        '<circle cx="9" cy="6" r="2" fill="#E2F7F4"></circle>'
        '<circle cx="15" cy="12" r="2" fill="#E2F7F4"></circle>'
        '<circle cx="10" cy="18" r="2" fill="#E2F7F4"></circle>',
        size=24, color="#0C283B", alt="Filtros",
    )

    def _card(icono, etiqueta, valor):
        return (
            f'<div class="gp-kpi-card">'
            f'<div class="gp-kpi-circle">{icono}</div>'
            f'<div><div class="gp-kpi-label">{escape(etiqueta)}</div>'
            f'<div class="gp-kpi-value">{escape(valor)}</div></div></div>'
        )

    st.html(
        '<div class="gp-kpi-grid">'
        + _card(ico_db, "Registros totales", _fmt_entero(total_reg))
        + _card(ico_funnel, "Registros filtrados", _fmt_entero(filtrados_reg))
        + _card(ico_bars, "Columnas", _fmt_entero(total_cols))
        + _card(ico_sliders, "Filtros activos", _fmt_entero(filtros_activos))
        + "</div>"
    )


def _icono_orden(col, col_orden, ascendente):
    """Genera el icono vectorial de ordenamiento vía <img> data-URI."""
    if col == col_orden:
        path = '<path d="m18 15-6-6-6 6"/>' if ascendente else '<path d="m6 9 6 6 6-6"/>'
        return _img_svg(path, size=14, color="#0E8F83", alt="orden")
    return _img_svg(
        '<path d="m8 9 4-4 4 4"/><path d="m16 15-4 4-4-4"/>',
        size=13, color="#7C93A4", alt="ordenar",
    )


def _render_tabla_html(df_pagina, cols_visibles, tipos_col, col_orden, ascendente):
    """Renderiza una tabla HTML limpia con anchos ajustados al contenido."""
    ths = []
    for col in cols_visibles:
        es_num = tipos_col.get(col) == "numerico" and col != "Año archivo"
        cls_th = ' class="num"' if es_num else ""
        etq = escape(_etiqueta_col(col))
        ico = _icono_orden(col, col_orden, ascendente)
        ths.append(f'<th{cls_th}><span class="gp-th-inner">{etq}{ico}</span></th>')

    filas_html = []
    for _, fila in df_pagina.iterrows():
        tds = []
        for col in cols_visibles:
            tipo = tipos_col.get(col, "texto")
            es_num = tipo == "numerico" and col != "Año archivo"
            clases = []
            if es_num:
                clases.append("num")
            if col in COLUMNAS_DESTACADAS:
                clases.append("bold-num")
            cls_td = f' class="{" ".join(clases)}"' if clases else ""
            texto = escape(_formatear_valor_celda(col, fila[col], tipo))
            tds.append(f"<td{cls_td}>{texto}</td>")
        filas_html.append(f"<tr>{''.join(tds)}</tr>")

    st.html(
        '<div class="gp-table-wrap"><table class="gp-data-table">'
        f'<thead><tr>{"".join(ths)}</tr></thead>'
        f'<tbody>{"".join(filas_html)}</tbody>'
        "</table></div>"
    )


def _aplicar_widget_filtro(col, tipo, df, fechas_cache, prefijo):
    """Renderiza un control compacto de filtro y devuelve (activo, mascara)."""
    slug = _slug_clave(col)
    etq = _etiqueta_filtro(col)
    mask_local = pd.Series(True, index=df.index)
    activo = False

    if tipo == "fecha":
        serie_dt = fechas_cache[col]
        f_min = serie_dt.min().date()
        f_max = serie_dt.max().date()
        st.html(f'<div class="gp-mini-lbl">{escape(etq)}</div>')
        c_ini, c_sep, c_fin = st.columns([1.0, 0.09, 1.0], gap="small", vertical_alignment="center")
        with c_ini:
            inicio_f = st.date_input(
                f"{etq} desde",
                value=f_min,
                min_value=f_min,
                max_value=f_max,
                format="DD/MM/YYYY",
                label_visibility="collapsed",
                key=f"{prefijo}_f_ini_{slug}",
            )
        with c_sep:
            st.html('<div class="gp-sep-dash">–</div>')
        with c_fin:
            fin_f = st.date_input(
                f"{etq} hasta",
                value=f_max,
                min_value=f_min,
                max_value=f_max,
                format="DD/MM/YYYY",
                label_visibility="collapsed",
                key=f"{prefijo}_f_fin_{slug}",
            )
        if inicio_f > fin_f:
            inicio_f, fin_f = fin_f, inicio_f
        if inicio_f != f_min or fin_f != f_max:
            activo = True
            dt_ini = pd.Timestamp(inicio_f)
            dt_fin = pd.Timestamp(fin_f) + pd.Timedelta(days=1) - pd.Timedelta(microseconds=1)
            mask_local = serie_dt.between(dt_ini, dt_fin)
        return activo, mask_local

    if tipo == "numerico":
        serie_num = pd.to_numeric(df[col], errors="coerce")
        no_nulos = serie_num.dropna()
        if no_nulos.empty:
            st.caption(f"{etq}: sin valores numéricos")
            return False, mask_local
        es_entero = pd.api.types.is_integer_dtype(df[col]) or no_nulos.mod(1).eq(0).all()
        v_min = int(no_nulos.min()) if es_entero else float(no_nulos.min())
        v_max = int(no_nulos.max()) if es_entero else float(no_nulos.max())
        step = 1 if es_entero else round((v_max - v_min) / 100.0, 2) or 0.1

        k_min = f"{prefijo}_min_{slug}"
        k_max = f"{prefijo}_max_{slug}"
        k_sld = f"{prefijo}_slider_{slug}"
        if k_min not in st.session_state:
            st.session_state[k_min] = v_min
        if k_max not in st.session_state:
            st.session_state[k_max] = v_max
        if k_sld not in st.session_state:
            st.session_state[k_sld] = (st.session_state[k_min], st.session_state[k_max])

        st.html(f'<div class="gp-mini-lbl">{escape(etq)}</div>')
        cm1, cm2 = st.columns(2)
        with cm1:
            st.number_input(
                "Mín",
                min_value=v_min,
                max_value=v_max,
                step=step,
                key=k_min,
                on_change=_sync_num_a_slider,
                args=(k_sld, k_min, k_max, v_min, v_max),
            )
        with cm2:
            st.number_input(
                "Máx",
                min_value=v_min,
                max_value=v_max,
                step=step,
                key=k_max,
                on_change=_sync_num_a_slider,
                args=(k_sld, k_min, k_max, v_min, v_max),
            )
        rango_n = st.slider(
            etq,
            min_value=v_min,
            max_value=v_max,
            step=step,
            label_visibility="collapsed",
            key=k_sld,
            on_change=_sync_slider_a_num,
            args=(k_sld, k_min, k_max),
        )
        if rango_n[0] != v_min or rango_n[1] != v_max:
            activo = True
            mask_local = serie_num.between(rango_n[0], rango_n[1])
        return activo, mask_local

    if tipo == "categorico":
        valores_unicos = df[col].dropna().unique()
        if pd.api.types.is_numeric_dtype(df[col]):
            opciones = sorted(valores_unicos.tolist())
        else:
            opciones = sorted({str(v) for v in valores_unicos}, key=lambda s: s.lower())
        sel_cat = st.multiselect(
            etq,
            options=opciones,
            placeholder="Todos",
            key=f"{prefijo}_filtro_{slug}",
        )
        if sel_cat:
            activo = True
            if pd.api.types.is_numeric_dtype(df[col]):
                mask_local = df[col].isin(sel_cat)
            else:
                mask_local = df[col].astype(str).isin(sel_cat)
        return activo, mask_local

    # Búsqueda por texto literal (insensible a mayúsculas, sin regex)
    placeholder_txt = f"Buscar por {_etiqueta_col(col)}..."
    texto = st.text_input(
        etq,
        placeholder=placeholder_txt,
        icon=":material/search:",
        key=f"{prefijo}_filtro_{slug}",
    )
    texto_limpio = texto.strip()
    if texto_limpio:
        activo = True
        mask_local = df[col].astype(str).str.contains(
            texto_limpio, case=False, regex=False, na=False
        )
    return activo, mask_local


# ==============================================================================
# CONSTRUCCIÓN DE LA PESTAÑA 2 — EXPLORACIÓN DE DATOS
# ==============================================================================
with tab2:
    _render_css_global_exploracion()

    # 1. Descubrimiento y agrupación portable de CSVs
    directorio_datos = _resolver_directorio_datos()
    archivos_csv = sorted(directorio_datos.rglob("*.csv")) if directorio_datos.exists() else []
    grupos = {}
    for archivo in archivos_csv:
        clave_grupo = re.sub(r"(?<!\d)(19|20)\d{2}(?!\d)", "", archivo.stem).strip("_- ")
        grupos.setdefault(clave_grupo, []).append(archivo)

    if not grupos:
        st.warning(
            f"No se encontraron archivos CSV en el directorio de datos ({directorio_datos}). "
            "Verifique la carga de archivos antes de consultar."
        )
    else:
        orden_grupos = list(grupos.keys())
        etiquetas = {g: _nombre_amigable(g) for g in orden_grupos}
        # Seleccionar "Reservas" inicialmente si está disponible (como en la maqueta)
        idx_inicial = orden_grupos.index("Reservas") if "Reservas" in orden_grupos else 0

        # Leer conjunto activo antes de pintar el resto para preparar el estado
        conjunto_activo = st.session_state.get("gp_exp_conjunto_activo", orden_grupos[idx_inicial])
        if conjunto_activo not in grupos:
            conjunto_activo = orden_grupos[idx_inicial]

        prefijo = f"gp_exp_{_slug_clave(conjunto_activo)}"
        rutas_grupo = grupos[conjunto_activo]
        firmas = tuple((str(a), a.stat().st_size, a.stat().st_mtime_ns) for a in rutas_grupo)
        df, fechas_cache = cargar_datos_exploracion(firmas)
        tipos_col = _clasificar_columnas(df, fechas_cache.keys())
        tiene_anio = "Año archivo" in df.columns
        anios_todos = sorted(int(a) for a in df["Año archivo"].dropna().unique()) if tiene_anio else []

        # Layout principal de 2 columnas fiel a Diseno_Exploracion.png
        col_izq, col_der = st.columns([1.22, 3.18], gap="medium", vertical_alignment="top")

        # ------------------------------------------------------------------
        # PANEL LATERAL IZQUIERDO COMPACTO DE FILTROS
        # ------------------------------------------------------------------
        with col_izq:
            with st.container(key="gp_filter_card"):
                hdr_l, hdr_r = st.columns([1.75, 1.0], vertical_alignment="center")
                with hdr_l:
                    ico_hdr = _img_svg(
                        '<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"></polygon>',
                        size=18, color="#0C283B", alt="Filtros",
                    )
                    st.html(
                        f'<div class="gp-panel-title">{ico_hdr}'
                        '<span>Filtros de consulta</span></div>'
                    )
                with hdr_r:
                    st.button(
                        "Restablecer",
                        key=f"gp_reset_top_{prefijo}",
                        width="stretch",
                        on_click=_limpiar_todo,
                        args=(prefijo, anios_todos),
                    )

                # Selector de conjunto con nombres amigables
                st.selectbox(
                    "Conjunto de datos",
                    options=orden_grupos,
                    index=orden_grupos.index(conjunto_activo),
                    format_func=lambda g: etiquetas[g],
                    key="gp_exp_conjunto_activo",
                )

                # Si el usuario acaba de cambiar el conjunto, recargar el rerun con sus datos
                if st.session_state["gp_exp_conjunto_activo"] != conjunto_activo:
                    st.rerun()

                mascara = pd.Series(True, index=df.index)
                filtros_activos = 0
                firma_filtros = []

                # Botones de selección de años (para conjuntos multi-anuales como Reservas)
                if anios_todos:
                    clave_anios = f"{prefijo}_anios_activos"
                    if clave_anios not in st.session_state:
                        st.session_state[clave_anios] = list(anios_todos)
                    anios_sel = [a for a in st.session_state[clave_anios] if a in anios_todos]
                    st.html('<div class="gp-mini-lbl">Año de salida</div>')
                    for i_yr in range(0, len(anios_todos), 2):
                        fila_yrs = st.columns(2)
                        for col_yr, yr in zip(fila_yrs, anios_todos[i_yr:i_yr + 2]):
                            activo_yr = yr in anios_sel
                            clave_btn_yr = f"gp_yr_{'on' if activo_yr else 'off'}_{prefijo}_{yr}"
                            etq_yr = f"✓  {yr}" if activo_yr else f"{yr}"
                            with col_yr:
                                st.button(
                                    etq_yr,
                                    key=clave_btn_yr,
                                    width="stretch",
                                    on_click=_toggle_anio,
                                    args=(prefijo, yr, anios_todos),
                                )
                    firma_filtros.append(("anios", tuple(anios_sel)))
                    if len(anios_sel) != len(anios_todos):
                        filtros_activos += 1
                        mascara &= df["Año archivo"].isin(anios_sel)

                # Filtros principales dinámicos para el conjunto actual
                principales = _filtros_principales(df, tipos_col)
                for col in principales:
                    es_act, m_loc = _aplicar_widget_filtro(col, tipos_col[col], df, fechas_cache, prefijo)
                    if es_act:
                        filtros_activos += 1
                        mascara &= m_loc
                    slug_f = _slug_clave(col)
                    firma_filtros.append((
                        col,
                        str(st.session_state.get(f"{prefijo}_filtro_{slug_f}", "")),
                        str(st.session_state.get(f"{prefijo}_min_{slug_f}", "")),
                        str(st.session_state.get(f"{prefijo}_max_{slug_f}", "")),
                        str(st.session_state.get(f"{prefijo}_f_ini_{slug_f}", "")),
                        str(st.session_state.get(f"{prefijo}_f_fin_{slug_f}", "")),
                    ))

                # Filtros adicionales añadidos por el usuario (con opción × para eliminar)
                clave_extras = f"{prefijo}_filtros_extra"
                extras = [c for c in st.session_state.get(clave_extras, []) if c in df.columns and c not in principales]
                for col in extras:
                    st.html('<hr class="gp-divider">')
                    ex_l, ex_r = st.columns([4.0, 1.0], vertical_alignment="center")
                    with ex_l:
                        st.html(f'<div class="gp-extra-hdr">{escape(_etiqueta_col(col))}</div>')
                    with ex_r:
                        st.button(
                            "×",
                            key=f"gp_rm_extra_{prefijo}_{_slug_clave(col)}",
                            help=f"Eliminar filtro {_etiqueta_col(col)}",
                            on_click=_quitar_filtro_extra,
                            args=(prefijo, col),
                        )
                    es_act, m_loc = _aplicar_widget_filtro(col, tipos_col[col], df, fechas_cache, prefijo)
                    if es_act:
                        filtros_activos += 1
                        mascara &= m_loc
                    slug_e = _slug_clave(col)
                    firma_filtros.append((
                        col,
                        str(st.session_state.get(f"{prefijo}_filtro_{slug_e}", "")),
                        str(st.session_state.get(f"{prefijo}_min_{slug_e}", "")),
                        str(st.session_state.get(f"{prefijo}_max_{slug_e}", "")),
                        str(st.session_state.get(f"{prefijo}_f_ini_{slug_e}", "")),
                        str(st.session_state.get(f"{prefijo}_f_fin_{slug_e}", "")),
                    ))

                # Botón "+ Añadir filtro" con popover dinámico
                disponibles_extra = [
                    c for c in df.columns
                    if c != "Año archivo" and c not in principales and c not in extras
                ]
                with st.popover(
                    "+ Añadir filtro",
                    width="stretch",
                    key=f"gp_add_pop_{prefijo}",
                    disabled=(len(disponibles_extra) == 0),
                ):
                    st.caption("Seleccione una columna para agregarla al panel:")
                    for col_disp in disponibles_extra:
                        st.button(
                            _etiqueta_col(col_disp),
                            key=f"{prefijo}_opt_add_{_slug_clave(col_disp)}",
                            width="stretch",
                            on_click=_agregar_filtro_extra,
                            args=(prefijo, col_disp),
                        )

                # Botón inferior "Limpiar filtros"
                st.html('<hr class="gp-divider">')
                st.button(
                    "Limpiar filtros",
                    icon=":material/refresh:",
                    key=f"gp_clear_bottom_{prefijo}",
                    on_click=_limpiar_todo,
                    args=(prefijo, anios_todos),
                )

        # ------------------------------------------------------------------
        # ÁREA PRINCIPAL DERECHA (TÍTULO, KPIs, TABLA Y PAGINACIÓN)
        # ------------------------------------------------------------------
        with col_der:
            nombre_visible = etiquetas[conjunto_activo]
            subtitulo = _subtitulo_conjunto(conjunto_activo, df)
            st.html(
                f'<div class="gp-page-title">Exploración de datos</div>'
                f'<div class="gp-page-sub">{escape(subtitulo)}</div>'
            )

            # Marcador para actualizar KPIs luego de aplicar también la búsqueda global
            contenedor_kpis = st.empty()

            with st.container(key="gp_table_card"):
                # Barra superior de la tabla: título + pill | búsqueda | columnas | exportar CSV
                tb_title, tb_search, tb_cols, tb_exp = st.columns(
                    [2.05, 1.95, 0.95, 1.15],
                    gap="small",
                    vertical_alignment="center",
                )
                badge_placeholder = tb_title.empty()

                with tb_search:
                    busqueda_global = st.text_input(
                        "Buscar en la tabla",
                        placeholder="Buscar en la tabla...",
                        icon=":material/search:",
                        label_visibility="collapsed",
                        key=f"{prefijo}_buscar_global",
                    ).strip()

                # Estado de columnas visibles (por defecto vista compacta tipo maqueta)
                clave_cols_vis = f"{prefijo}_cols_visibles"
                if clave_cols_vis not in st.session_state:
                    base_comp = COLUMNAS_COMPACTAS.get(conjunto_activo)
                    st.session_state[clave_cols_vis] = (
                        [c for c in base_comp if c in df.columns] if base_comp else list(df.columns)
                    )
                cols_vis_actuales = [c for c in st.session_state[clave_cols_vis] if c in df.columns]
                if not cols_vis_actuales:
                    cols_vis_actuales = list(df.columns)

                with tb_cols:
                    with st.popover(
                        "Columnas",
                        icon=":material/view_column:",
                        width="stretch",
                        key=f"gp_cols_pop_{prefijo}",
                    ):
                        st.caption("Seleccione las columnas visibles en la tabla:")
                        q1, q2 = st.columns(2)
                        clave_ms_vis = f"{prefijo}_ms_cols_vis"
                        with q1:
                            st.button(
                                "Todas",
                                key=f"{prefijo}_cols_all",
                                width="stretch",
                                on_click=_set_columnas_visibles,
                                args=(clave_cols_vis, clave_ms_vis, list(df.columns)),
                            )
                        with q2:
                            comp = COLUMNAS_COMPACTAS.get(conjunto_activo, list(df.columns))
                            st.button(
                                "Compacta",
                                key=f"{prefijo}_cols_comp",
                                width="stretch",
                                on_click=_set_columnas_visibles,
                                args=(clave_cols_vis, clave_ms_vis, [c for c in comp if c in df.columns]),
                            )
                        if clave_ms_vis not in st.session_state:
                            st.session_state[clave_ms_vis] = list(cols_vis_actuales)
                        sel_cols_vis = st.multiselect(
                            "Columnas",
                            options=list(df.columns),
                            format_func=_etiqueta_col,
                            label_visibility="collapsed",
                            key=clave_ms_vis,
                        )
                        if sel_cols_vis:
                            st.session_state[clave_cols_vis] = sel_cols_vis
                            cols_vis_actuales = sel_cols_vis

                # Aplicar búsqueda global sobre columnas de texto/ID/categoría
                if busqueda_global:
                    filtros_activos += 1
                    cols_busq = [c for c in df.columns if c != "Año archivo"]
                    m_global = pd.Series(False, index=df.index)
                    for c_b in cols_busq:
                        m_global |= df[c_b].astype(str).str.contains(
                            busqueda_global, case=False, regex=False, na=False
                        )
                    mascara &= m_global
                    firma_filtros.append(("global", busqueda_global.lower()))
                else:
                    firma_filtros.append(("global", ""))

                df_filtrado = df.loc[mascara] if filtros_activos > 0 else df
                total_filtrados = len(df_filtrado)

                # Actualizar pill de registros y KPIs con los totales reales calculados
                badge_placeholder.html(
                    f'<div class="gp-tbl-heading">'
                    f'<span class="gp-tbl-name">{escape(nombre_visible)}</span>'
                    f'<span class="gp-tbl-pill">{_fmt_entero(total_filtrados)} '
                    f'registro{"s" if total_filtrados != 1 else ""}</span></div>'
                )
                with contenedor_kpis.container():
                    _render_kpis(
                        total_reg=len(df),
                        filtrados_reg=total_filtrados,
                        total_cols=len(df.columns),
                        filtros_activos=filtros_activos,
                    )

                # Botón Exportar CSV diferido (todos los registros filtrados, todas las columnas)
                with tb_exp:
                    nombre_csv = f"guatape_{_slug_clave(nombre_visible)}_filtrado.csv"
                    df_para_exportar = df_filtrado
                    st.download_button(
                        label="Exportar CSV",
                        data=lambda d=df_para_exportar: _serializar_csv(d),
                        file_name=nombre_csv,
                        mime="text/csv",
                        icon=":material/download:",
                        width="stretch",
                        disabled=(total_filtrados == 0),
                        on_click="ignore",
                        key=f"gp_export_btn_{prefijo}",
                        help=f"Exporta los {_fmt_entero(total_filtrados)} registros filtrados completos.",
                    )

                # Barra compacta de ordenamiento real sobre todo el conjunto filtrado
                clave_ord_col = f"{prefijo}_ord_col"
                clave_ord_asc = f"{prefijo}_ord_asc"
                if clave_ord_col not in st.session_state or st.session_state[clave_ord_col] not in df.columns:
                    st.session_state[clave_ord_col] = cols_vis_actuales[0]
                if clave_ord_asc not in st.session_state:
                    st.session_state[clave_ord_asc] = True

                ord_sp, ord_col_box, ord_dir_box = st.columns([2.9, 1.5, 0.8], vertical_alignment="center")
                with ord_sp:
                    col_actual_ord = st.session_state[clave_ord_col]
                    dir_lbl = "ascendente" if st.session_state[clave_ord_asc] else "descendente"
                    st.html(
                        f'<div style="font-size:12.5px;color:#526C7E;padding-top:2px;">'
                        f'Ordenado por <b style="color:#0C283B;">{escape(_etiqueta_col(col_actual_ord))}</b> ({dir_lbl})</div>'
                    )
                with ord_col_box:
                    col_orden = st.selectbox(
                        "Ordenar por",
                        options=list(df.columns),
                        format_func=_etiqueta_col,
                        label_visibility="collapsed",
                        key=clave_ord_col,
                    )
                with ord_dir_box:
                    ascendente = st.session_state[clave_ord_asc]
                    st.button(
                        "↑ Asc" if ascendente else "↓ Desc",
                        key=f"gp_sort_dir_{prefijo}",
                        width="stretch",
                        on_click=_toggle_direccion_orden,
                        args=(clave_ord_asc,),
                    )

                # Ordenar antes de paginar para mantener ordenamiento consistente global
                if total_filtrados > 0:
                    if col_orden in fechas_cache:
                        idx_ord = fechas_cache[col_orden].loc[df_filtrado.index].sort_values(
                            ascending=ascendente, na_position="last"
                        ).index
                        df_ordenado = df_filtrado.loc[idx_ord]
                    else:
                        df_ordenado = df_filtrado.sort_values(
                            by=col_orden, ascending=ascendente, kind="mergesort", na_position="last"
                        )
                else:
                    df_ordenado = df_filtrado

                # Control de paginación y reinicio automático al cambiar filtros/tamaño
                clave_pagina = f"{prefijo}_pagina"
                clave_tam = f"{prefijo}_tam_pagina"
                clave_firma = f"{prefijo}_firma_estado"
                tam_actual = st.session_state.get(clave_tam, 25)
                if tam_actual not in OPCIONES_PAGINA:
                    tam_actual = 25
                firma_estado = (tuple(firma_filtros), int(tam_actual), col_orden, bool(ascendente))
                if st.session_state.get(clave_firma) != firma_estado:
                    st.session_state[clave_pagina] = 1
                    st.session_state[clave_firma] = firma_estado

                total_paginas = max(1, (total_filtrados + tam_actual - 1) // tam_actual)
                pagina_actual = min(max(int(st.session_state.get(clave_pagina, 1)), 1), total_paginas)
                st.session_state[clave_pagina] = pagina_actual
                idx_ini = (pagina_actual - 1) * tam_actual
                idx_fin = min(idx_ini + tam_actual, total_filtrados)

                # Renderizado de la tabla o del estado vacío
                if total_filtrados == 0:
                    st.html(
                        '<div class="gp-empty-box">'
                        '<div class="gp-empty-title">No se encontraron registros con los filtros aplicados</div>'
                        '<div class="gp-empty-sub">Modifique los criterios o pulse <b>Limpiar filtros</b> para ver todos los datos.</div>'
                        "</div>"
                    )
                else:
                    df_pagina = df_ordenado.iloc[idx_ini:idx_fin]
                    _render_tabla_html(df_pagina, cols_vis_actuales, tipos_col, col_orden, ascendente)

                # Pie de paginación fiel a la maqueta
                st.html('<div style="height: 8px;"></div>')
                pg_info, pg_tam, pg_btns = st.columns([2.2, 1.35, 3.0], vertical_alignment="center")
                with pg_info:
                    if total_filtrados > 0:
                        txt_pg = (
                            f"Mostrando {_fmt_entero(idx_ini + 1)}–{_fmt_entero(idx_fin)} "
                            f"de {_fmt_entero(total_filtrados)} registros"
                        )
                    else:
                        txt_pg = "Mostrando 0 de 0 registros"
                    st.html(f'<div class="gp-page-summary">{escape(txt_pg)}</div>')

                with pg_tam:
                    st.selectbox(
                        "Por página",
                        options=OPCIONES_PAGINA,
                        index=OPCIONES_PAGINA.index(tam_actual),
                        format_func=lambda n: f"{n} por página",
                        label_visibility="collapsed",
                        key=clave_tam,
                    )

                with pg_btns:
                    items = _calcular_items_paginacion(pagina_actual, total_paginas)
                    anchos = [0.65] + [0.45 if it == "..." else (0.95 if isinstance(it, int) and it >= 1000 else 0.72) for it in items] + [0.65]
                    fila_pg = st.columns(anchos, gap="small", vertical_alignment="center")
                    with fila_pg[0]:
                        st.button(
                            "‹",
                            key=f"gp_pg_nav_prev_{prefijo}",
                            disabled=(pagina_actual <= 1),
                            width="stretch",
                            on_click=_ir_a_pagina,
                            args=(clave_pagina, max(1, pagina_actual - 1)),
                        )
                    for i_it, it in enumerate(items, start=1):
                        with fila_pg[i_it]:
                            if it == "...":
                                st.html('<div class="gp-ellipsis">…</div>')
                            elif it == pagina_actual:
                                st.button(
                                    _fmt_entero(it),
                                    key=f"gp_pg_active_{prefijo}_{it}",
                                    width="stretch",
                                    on_click=_ir_a_pagina,
                                    args=(clave_pagina, it),
                                )
                            else:
                                st.button(
                                    _fmt_entero(it),
                                    key=f"gp_pg_btn_{prefijo}_{it}",
                                    width="stretch",
                                    on_click=_ir_a_pagina,
                                    args=(clave_pagina, it),
                                )
                    with fila_pg[-1]:
                        st.button(
                            "›",
                            key=f"gp_pg_nav_next_{prefijo}",
                            disabled=(pagina_actual >= total_paginas),
                            width="stretch",
                            on_click=_ir_a_pagina,
                            args=(clave_pagina, min(total_paginas, pagina_actual + 1)),
                        )
# ==============================================================================
# 13.3. Demanda histórica — Análisis interactivo (2022–2026)
# ==============================================================================
import plotly.graph_objects as go

# Verificar disponibilidad de la librería holidays para festivos de Colombia
try:
    import holidays as _holidays_lib
    _HOLIDAYS_DISPONIBLE = True
except ImportError:
    _holidays_lib = None
    _HOLIDAYS_DISPONIBLE = False

# Paleta visual consistente con Exploración de datos (13.2) + dorado para 2026
DH_NAVY = "#0C283B"
DH_TEAL = "#23C7B7"
DH_TEAL_MID = "#13B0A1"
DH_TEAL_DARK = "#0E8F83"
DH_TEAL_SOFT = "#8FE3DA"
DH_GOLD = "#E2B544"
DH_GOLD_FILL = "rgba(226, 181, 68, 0.20)"
DH_TEAL_FILL = "rgba(35, 199, 183, 0.18)"
DH_GRID = "#E6EEF3"

# Etiquetas cortas y completas para días de la semana (lunes=0 .. domingo=6)
DH_DIAS_CORTOS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]
DH_DIAS_COMPLETOS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
DH_MESES_CORTOS = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]

# Nombres amigables para tipos de embarcación
DH_NOMBRES_TIPO = {
    "LANCHA TAXI": "Lancha taxi",
    "DEPORTIVA": "Deportiva",
    "PLANCHÓN": "Planchón",
    "CARGUERO": "Carguero",
    "BARCO": "Barco",
    "YATE": "Yate",
}


def _dh_nombre_tipo(valor):
    """Convierte el tipo de embarcación a etiqueta amigable en español."""
    return DH_NOMBRES_TIPO.get(str(valor), str(valor).capitalize())


def _dh_formatear_fecha_es(fecha_ts, granularidad):
    """Formatea una fecha según la granularidad seleccionada en español."""
    if granularidad == "Anual":
        return str(fecha_ts.year)
    if granularidad == "Mensual":
        return f"{DH_MESES_CORTOS[fecha_ts.month - 1]} {fecha_ts.year}"
    return fecha_ts.strftime("%d/%m/%Y")


@st.cache_data(show_spinner="Cargando datos de demanda histórica...")
def cargar_datos_demanda_historica(firmas_archivos):
    """Carga y prepara las reservas 2022–2026 con calendario de festivos de Colombia.

    La caché se invalida automáticamente si cambian ruta, tamaño o mtime_ns.
    """
    columnas_necesarias = [
        "fecha_salida",
        "hora_salida",
        "numero_pasajeros",
        "empresa_embarcacion",
        "tipo_embarcacion",
    ]
    tablas = []
    for ruta_str, _tam, _mtime in firmas_archivos:
        # Leer únicamente las columnas necesarias con motor C para máximo rendimiento
        tabla = pd.read_csv(
            ruta_str,
            usecols=lambda c: c in columnas_necesarias,
            encoding="utf-8-sig",
        )
        tablas.append(tabla)

    df_dh = pd.concat(tablas, ignore_index=True)

    # Conversión temporal basada en fecha_salida (referencia oficial de demanda)
    df_dh["fecha_dt"] = pd.to_datetime(df_dh["fecha_salida"], errors="coerce")
    df_dh = df_dh.dropna(subset=["fecha_dt"]).copy()
    df_dh["numero_pasajeros"] = pd.to_numeric(df_dh["numero_pasajeros"], errors="coerce").fillna(0)
    df_dh["anio"] = df_dh["fecha_dt"].dt.year.astype(int)
    df_dh["fecha_solo"] = df_dh["fecha_dt"].dt.normalize()
    df_dh["mes_inicio"] = df_dh["fecha_dt"].dt.to_period("M").dt.to_timestamp()
    df_dh["dia_sem_idx"] = df_dh["fecha_dt"].dt.dayofweek.astype(int)
    df_dh["hora_num"] = pd.to_numeric(
        df_dh["hora_salida"].astype(str).str.slice(0, 2), errors="coerce"
    ).fillna(-1).astype(int)

    # Clasificación de tipo de día con festivos oficiales de Colombia (holidays)
    anios_presentes = sorted(df_dh["anio"].unique().tolist())
    festivos_set = set()
    festivos_nombres = {}
    if _HOLIDAYS_DISPONIBLE and anios_presentes:
        cal_co = _holidays_lib.country_holidays("CO", years=anios_presentes)
        for f_dt, f_nombre in cal_co.items():
            festivos_set.add(f_dt)
            festivos_nombres[f_dt] = f_nombre

    fechas_date = df_dh["fecha_dt"].dt.date
    es_festivo = fechas_date.isin(festivos_set)
    es_fds = df_dh["dia_sem_idx"] >= 5

    df_dh["tipo_dia"] = "Día hábil"
    df_dh.loc[es_fds & ~es_festivo, "tipo_dia"] = "Fin de semana"
    df_dh.loc[es_festivo, "tipo_dia"] = "Festivo"
    df_dh["nombre_festivo"] = fechas_date.map(festivos_nombres).fillna("")

    return df_dh, len(festivos_set)


def _dh_limpiar_filtros(anios_todos, f_min, f_max):
    """Callback que restablece todos los filtros de la pestaña Demanda histórica."""
    st.session_state["dh_anios_activos"] = list(anios_todos)
    st.session_state["dh_fecha_ini"] = f_min
    st.session_state["dh_fecha_fin"] = f_max
    st.session_state["dh_empresas"] = []
    st.session_state["dh_tipos"] = []
    st.session_state["dh_tipos_dia"] = []


def _dh_toggle_anio(anio, anios_todos):
    """Callback que activa o desactiva un año en el filtro lateral."""
    actuales = list(st.session_state.get("dh_anios_activos", anios_todos))
    if anio in actuales:
        actuales.remove(anio)
    else:
        actuales.append(anio)
    st.session_state["dh_anios_activos"] = sorted(actuales)


def _dh_set_granularidad(valor):
    """Callback que actualiza la granularidad temporal de la evolución de pasajeros."""
    st.session_state["dh_granularidad"] = valor


def _dh_render_css():
    """Estilos CSS propios de Demanda histórica (prefijo dh-), sin alterar otras pestañas."""
    st.html("""
    <style>
        /* Ocultar el encabezado simple duplicado creado por el bloque 13.1 dentro de tab3 */
        [role="tabpanel"][id$="-tabpanel-2"] > div > div > [data-testid="stElementContainer"]:has([data-testid="stHeading"]),
        [role="tabpanel"][id$="-tabpanel-2"] > div > [data-testid="stElementContainer"]:has([data-testid="stHeading"]),
        [role="tabpanel"][id$="-tabpanel-2"] [data-testid="stHeading"] {
            display: none !important;
            margin: 0 !important;
            padding: 0 !important;
            height: 0 !important;
        }

        /* Tarjeta blanca del panel lateral de filtros */
        .st-key-dh_filter_card {
            background: #FFFFFF !important;
            border: 1px solid #DCE6EE !important;
            border-radius: 14px !important;
            padding: 16px 15px 14px 15px !important;
            box-shadow: 0 3px 12px rgba(12, 40, 59, 0.05) !important;
        }
        .st-key-dh_filter_card [data-testid="stWidgetLabel"] p {
            color: #0C283B !important;
            font-size: 13px !important;
            font-weight: 700 !important;
            margin-bottom: 2px !important;
        }
        .st-key-dh_filter_card [data-testid="stVerticalBlock"] {
            gap: 0.55rem !important;
        }

        /* Tarjetas blancas para los 5 gráficos interactivos */
        .st-key-dh_card_evolucion,
        .st-key-dh_card_anual,
        .st-key-dh_card_semana,
        .st-key-dh_card_mapa,
        .st-key-dh_card_tipo {
            background: #FFFFFF !important;
            border: 1px solid #DCE6EE !important;
            border-radius: 14px !important;
            padding: 14px 16px 8px 16px !important;
            box-shadow: 0 3px 12px rgba(12, 40, 59, 0.05) !important;
        }

        .dh-chart-title {
            font-size: 16.5px;
            font-weight: 800;
            color: #0C283B;
            margin: 0 0 2px 0;
            line-height: 1.25;
        }
        .dh-chart-sub {
            font-size: 12px;
            color: #536D80;
            margin-bottom: 4px;
        }

        /* Botones de años en Demanda histórica (2022–2025 turquesa, 2026 dorado) */
        [class*="st-key-dh_yr_on_"] button {
            background: #E2F8F5 !important;
            border: 1.5px solid #1CB5A6 !important;
            color: #0C283B !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
            font-size: 13px !important;
            min-height: 34px !important;
            padding: 4px 6px !important;
        }
        [class*="st-key-dh_yr_on_"] button:hover {
            background: #CFF3EE !important;
            border-color: #0E8F83 !important;
        }
        .st-key-dh_yr_on_2026 button {
            background: #FCF5E1 !important;
            border: 1.5px solid #E2B544 !important;
            color: #0C283B !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
            font-size: 13px !important;
            min-height: 34px !important;
            padding: 4px 6px !important;
        }
        .st-key-dh_yr_on_2026 button:hover {
            background: #F8EBC6 !important;
            border-color: #C79928 !important;
        }
        [class*="st-key-dh_yr_off_"] button {
            background: #FFFFFF !important;
            border: 1px solid #CFDCE5 !important;
            color: #425B6E !important;
            border-radius: 8px !important;
            font-weight: 500 !important;
            font-size: 13px !important;
            min-height: 34px !important;
            padding: 4px 6px !important;
        }
        [class*="st-key-dh_yr_off_"] button:hover {
            border-color: #23C7B7 !important;
            color: #0C283B !important;
        }

        /* Botón Limpiar filtros en borde turquesa */
        .st-key-dh_btn_limpiar button {
            background: #FFFFFF !important;
            border: 1.5px solid #23C7B7 !important;
            color: #0D7D72 !important;
            font-weight: 700 !important;
            font-size: 13px !important;
            border-radius: 9px !important;
            min-height: 38px !important;
        }
        .st-key-dh_btn_limpiar button:hover {
            background: #E2F8F5 !important;
            border-color: #0E8F83 !important;
            color: #0C283B !important;
        }

        /* Selector segmentado Diario / Mensual / Anual */
        [class*="st-key-dh_gran_on_"] button {
            background: #10A99B !important;
            border: 1px solid #10A99B !important;
            color: #FFFFFF !important;
            font-weight: 700 !important;
            font-size: 12.5px !important;
            border-radius: 7px !important;
            min-height: 30px !important;
            height: 30px !important;
            padding: 0 8px !important;
        }
        [class*="st-key-dh_gran_off_"] button {
            background: #FFFFFF !important;
            border: 1px solid #CFDCE5 !important;
            color: #274254 !important;
            font-weight: 600 !important;
            font-size: 12.5px !important;
            border-radius: 7px !important;
            min-height: 30px !important;
            height: 30px !important;
            padding: 0 8px !important;
        }
        [class*="st-key-dh_gran_off_"] button:hover {
            border-color: #23C7B7 !important;
            color: #0E8F83 !important;
        }

        /* Etiqueta sutil inferior de metodología y festivos */
        .dh-footnote {
            font-size: 12px;
            color: #526C7E;
            font-style: italic;
            margin-top: 8px;
        }
        .dh-gold-note {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: #FCF5E1;
            border: 1px solid #EBD08A;
            color: #6B500D;
            font-size: 12px;
            font-weight: 600;
            padding: 3px 10px;
            border-radius: 999px;
            margin-bottom: 10px;
        }
        .dh-hol-note {
            font-size: 11.5px;
            color: #4F6A7C;
            background: #F4F9FB;
            border-radius: 7px;
            padding: 6px 8px;
            border: 1px solid #E2ECF2;
            line-height: 1.35;
        }
        .dh-kpi-sub {
            font-size: 11.5px;
            color: #0E8F83;
            font-weight: 600;
            margin-top: 2px;
        }
    </style>
    """)


def _dh_render_kpis(total_pasajeros, total_registros, prom_diario, max_diario, fecha_max_str):
    """Renderiza las 4 tarjetas KPI con iconos SVG reales vía <img> data-URI."""
    ico_users = _img_svg(
        '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"></path>'
        '<circle cx="9" cy="7" r="4"></circle>'
        '<path d="M22 21v-2a4 4 0 0 0-3-3.87"></path>'
        '<path d="M16 3.13a4 4 0 0 1 0 7.75"></path>',
        size=24, color=DH_NAVY, alt="Pasajeros",
    )
    ico_doc = _img_svg(
        '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>'
        '<polyline points="14 2 14 8 20 8"></polyline>'
        '<line x1="8" y1="13" x2="16" y2="13"></line>'
        '<line x1="8" y1="17" x2="13" y2="17"></line>',
        size=23, color=DH_NAVY, alt="Registros",
    )
    ico_cal = _img_svg(
        '<rect x="3" y="4" width="18" height="18" rx="2"></rect>'
        '<line x1="16" y1="2" x2="16" y2="6"></line>'
        '<line x1="8" y1="2" x2="8" y2="6"></line>'
        '<line x1="3" y1="10" x2="21" y2="10"></line>',
        size=23, color=DH_NAVY, alt="Promedio diario",
    )
    ico_peak = _img_svg(
        '<rect x="4" y="13" width="3.5" height="7" rx="0.8"></rect>'
        '<rect x="10.25" y="9" width="3.5" height="11" rx="0.8"></rect>'
        '<rect x="16.5" y="4" width="3.5" height="16" rx="0.8"></rect>',
        size=24, color=DH_NAVY, alt="Máxima demanda",
    )

    if total_registros > 0:
        v_pas = _fmt_entero(total_pasajeros)
        v_reg = _fmt_entero(total_registros)
        v_prom = f"{prom_diario:,.1f}".replace(",", "X").replace(".", ",").replace("X", ".")
        v_max = _fmt_entero(max_diario)
        sub_max = f'<div class="dh-kpi-sub">Pico: {escape(fecha_max_str)}</div>'
    else:
        v_pas = "—"
        v_reg = "0"
        v_prom = "—"
        v_max = "—"
        sub_max = '<div class="dh-kpi-sub">Sin datos</div>'

    def _card(icono, etiqueta, valor, extra=""):
        return (
            f'<div class="gp-kpi-card">'
            f'<div class="gp-kpi-circle">{icono}</div>'
            f'<div><div class="gp-kpi-label">{escape(etiqueta)}</div>'
            f'<div class="gp-kpi-value">{escape(valor)}</div>{extra}</div></div>'
        )

    st.html(
        '<div class="gp-kpi-grid">'
        + _card(ico_users, "Total de pasajeros", v_pas)
        + _card(ico_doc, "Registros", v_reg)
        + _card(ico_cal, "Promedio diario", v_prom)
        + _card(ico_peak, "Demanda máxima diaria", v_max, sub_max)
        + "</div>"
    )


def _dh_fig_evolucion(df_f, granularidad):
    """Construye el gráfico interactivo de evolución separando 2022–2025 y 2026 (dorado)."""
    if granularidad == "Diario":
        grp = df_f.groupby(["fecha_solo", "anio"], as_index=False).agg(
            pasajeros=("numero_pasajeros", "sum"),
            registros=("numero_pasajeros", "count"),
        )
        grp = grp.rename(columns={"fecha_solo": "periodo"}).sort_values("periodo")
    elif granularidad == "Mensual":
        grp = df_f.groupby(["mes_inicio", "anio"], as_index=False).agg(
            pasajeros=("numero_pasajeros", "sum"),
            registros=("numero_pasajeros", "count"),
        )
        grp = grp.rename(columns={"mes_inicio": "periodo"}).sort_values("periodo")
    else:
        grp = df_f.groupby("anio", as_index=False).agg(
            pasajeros=("numero_pasajeros", "sum"),
            registros=("numero_pasajeros", "count"),
        )
        grp["periodo"] = pd.to_datetime(grp["anio"].astype(str) + "-01-01")
        grp = grp.sort_values("periodo")

    hist = grp[grp["anio"] <= 2025].copy()
    est26 = grp[grp["anio"] >= 2026].copy()

    fig = go.Figure()

    if not hist.empty:
        etq_h = [_dh_formatear_fecha_es(f, granularidad) for f in hist["periodo"]]
        fig.add_trace(
            go.Scatter(
                x=hist["periodo"],
                y=hist["pasajeros"],
                mode="lines+markers" if granularidad == "Anual" else "lines",
                name="Sintético ref. histórica (2022–2025)",
                line=dict(color=DH_TEAL_MID, width=2.4 if granularidad != "Diario" else 1.4),
                marker=dict(size=7, color=DH_TEAL_MID),
                fill="tozeroy",
                fillcolor=DH_TEAL_FILL,
                customdata=list(zip(etq_h, hist["registros"].tolist())),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Pasajeros: <b>%{y:,.0f}</b><br>"
                    "Registros: %{customdata[1]:,.0f}<br>"
                    "<i>Sintético (ref. histórica)</i><extra></extra>"
                ),
            )
        )

    if not est26.empty:
        # Unir visualmente con el último punto de 2025 cuando ambas series están presentes
        if not hist.empty and granularidad != "Anual":
            puente = pd.concat([hist.tail(1), est26], ignore_index=True)
            tipos_pt = ["Cierre ref. histórica 2025"] + ["Sintético estimado (no pronóstico ML)"] * len(est26)
        else:
            puente = est26
            tipos_pt = ["Sintético estimado (no pronóstico ML)"] * len(est26)
        etq_e = [_dh_formatear_fecha_es(f, granularidad) for f in puente["periodo"]]
        fig.add_trace(
            go.Scatter(
                x=puente["periodo"],
                y=puente["pasajeros"],
                mode="lines+markers" if granularidad == "Anual" else "lines",
                name="2026 sintético estimado (no ML)",
                line=dict(color=DH_GOLD, width=2.6 if granularidad != "Diario" else 1.6, dash="dash"),
                marker=dict(size=8, color=DH_GOLD),
                fill="tozeroy",
                fillcolor=DH_GOLD_FILL,
                customdata=list(zip(etq_e, puente["registros"].tolist(), tipos_pt)),
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Pasajeros: <b>%{y:,.0f}</b><br>"
                    "Registros: %{customdata[1]:,.0f}<br>"
                    "<i>%{customdata[2]}</i><extra></extra>"
                ),
            )
        )

    # Etiqueta discreta de transición al periodo 2026 estimado (sin modelos ML)
    if not hist.empty and not est26.empty:
        corte = pd.Timestamp("2026-01-01")
        fig.add_vline(
            x=corte.to_pydatetime().timestamp() * 1000,
            line_width=1.4,
            line_dash="dot",
            line_color="#94AAB9",
        )
        # Añadir tick personalizado para eje Mensual/Anual si no es diario
        fig.update_layout(
            annotations=[
                dict(
                    x=corte,
                    y=1.06,
                    yref="paper",
                    text="2026 estimado",
                    showarrow=False,
                    font=dict(size=10.5, color="#9C7516"),
                    xanchor="left",
                )
            ]
        )

    fig.update_layout(
        height=275,
        margin=dict(l=12, r=14, t=22, b=46),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="sans-serif", color=DH_NAVY, size=12),
        hovermode="x unified",
        separators=",.",
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.20,
            xanchor="center",
            x=0.5,
            font=dict(size=12, color=DH_NAVY),
        ),
        xaxis=dict(
            showgrid=True,
            gridcolor=DH_GRID,
            linecolor="#CFDCE5",
            tickformat="%Y" if granularidad != "Diario" else "%b %Y",
            title=None,
        ),
        yaxis=dict(
            title="Pasajeros",
            showgrid=True,
            gridcolor=DH_GRID,
            zeroline=True,
            zerolinecolor="#DCE6EE",
            tickformat=",.0f",
        ),
    )
    return fig


def _dh_fig_anual(df_f):
    """Construye el gráfico de barras comparativo por año destacando 2026 en dorado."""
    grp = df_f.groupby("anio", as_index=False).agg(
        pasajeros=("numero_pasajeros", "sum"),
        registros=("numero_pasajeros", "count"),
    ).sort_values("anio")

    colores = [DH_GOLD if int(a) == 2026 else DH_TEAL_MID for a in grp["anio"]]
    tipos = [
        "Sintético estimado (no ML)" if int(a) == 2026 else "Sintético (ref. histórica)"
        for a in grp["anio"]
    ]
    etiquetas_txt = [_fmt_entero(v) for v in grp["pasajeros"]]

    fig = go.Figure(
        go.Bar(
            x=grp["anio"].astype(str),
            y=grp["pasajeros"],
            marker=dict(color=colores, cornerradius=5),
            text=etiquetas_txt,
            textposition="outside",
            textfont=dict(size=10.5, color=DH_NAVY),
            customdata=list(zip(grp["registros"].tolist(), tipos)),
            hovertemplate=(
                "<b>Año %{x}</b><br>"
                "Pasajeros: <b>%{y:,.0f}</b><br>"
                "Registros: %{customdata[0]:,.0f}<br>"
                "<i>%{customdata[1]}</i><extra></extra>"
            ),
        )
    )
    y_max = float(grp["pasajeros"].max()) if not grp.empty else 1
    fig.update_layout(
        height=311,
        margin=dict(l=8, r=8, t=26, b=36),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="sans-serif", color=DH_NAVY, size=12),
        separators=",.",
        xaxis=dict(type="category", linecolor="#CFDCE5", showgrid=False, title=None),
        yaxis=dict(
            showgrid=True,
            gridcolor=DH_GRID,
            range=[0, y_max * 1.18],
            showticklabels=False,
            title=None,
        ),
        showlegend=False,
    )
    return fig


def _dh_fig_semana(df_f):
    """Construye la demanda por día de la semana resaltando Sáb y Dom."""
    grp = df_f.groupby("dia_sem_idx", as_index=False).agg(
        pasajeros=("numero_pasajeros", "sum"),
        registros=("numero_pasajeros", "count"),
        dias=("fecha_solo", "nunique"),
    )
    # Asegurar orden completo Lun..Dom aunque falten registros en algún día
    base = pd.DataFrame({"dia_sem_idx": list(range(7))})
    grp = base.merge(grp, on="dia_sem_idx", how="left").fillna(0)
    grp["dia_corto"] = [DH_DIAS_CORTOS[i] for i in grp["dia_sem_idx"]]
    grp["dia_largo"] = [DH_DIAS_COMPLETOS[i] for i in grp["dia_sem_idx"]]
    grp["prom_dia"] = grp.apply(lambda r: (r["pasajeros"] / r["dias"]) if r["dias"] > 0 else 0, axis=1)

    colores = [DH_TEAL_MID if i >= 5 else DH_TEAL_SOFT for i in grp["dia_sem_idx"]]
    fig = go.Figure(
        go.Bar(
            x=grp["dia_corto"],
            y=grp["pasajeros"],
            marker=dict(color=colores, cornerradius=4),
            customdata=list(zip(grp["dia_largo"].tolist(), grp["registros"].tolist(), grp["prom_dia"].tolist())),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Total pasajeros: <b>%{y:,.0f}</b><br>"
                "Promedio por fecha: %{customdata[2]:,.1f}<br>"
                "Registros: %{customdata[1]:,.0f}<extra></extra>"
            ),
        )
    )
    fig.update_layout(
        height=230,
        margin=dict(l=8, r=8, t=12, b=32),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="sans-serif", color=DH_NAVY, size=12),
        separators=",.",
        xaxis=dict(categoryorder="array", categoryarray=DH_DIAS_CORTOS, linecolor="#CFDCE5", showgrid=False),
        yaxis=dict(showgrid=True, gridcolor=DH_GRID, showticklabels=False, title=None),
        showlegend=False,
    )
    return fig


def _dh_fig_mapa_calor(df_f):
    """Construye el mapa de calor de pasajeros por día de la semana y hora de salida."""
    sub = df_f[df_f["hora_num"] >= 0]
    if sub.empty:
        return go.Figure()

    horas = sorted(sub["hora_num"].unique().tolist())
    etq_horas = [f"{h:02d}:00" for h in horas]

    piv_pas = (
        sub.pivot_table(
            index="dia_sem_idx",
            columns="hora_num",
            values="numero_pasajeros",
            aggfunc="sum",
            fill_value=0,
        )
        .reindex(index=list(range(7)), columns=horas, fill_value=0)
    )
    piv_reg = (
        sub.pivot_table(
            index="dia_sem_idx",
            columns="hora_num",
            values="numero_pasajeros",
            aggfunc="count",
            fill_value=0,
        )
        .reindex(index=list(range(7)), columns=horas, fill_value=0)
    )

    # Invertir eje Y para mostrar Lun arriba y Dom abajo (igual que la maqueta)
    z_vals = piv_pas.values[::-1]
    reg_vals = piv_reg.values[::-1]
    y_labels = DH_DIAS_CORTOS[::-1]

    escala = [
        [0.0, "#EDF8F6"],
        [0.35, "#A8EAE2"],
        [0.7, "#3CCDC0"],
        [1.0, "#0E8F83"],
    ]

    fig = go.Figure(
        go.Heatmap(
            z=z_vals,
            x=etq_horas,
            y=y_labels,
            colorscale=escala,
            xgap=2,
            ygap=2,
            showscale=False,
            customdata=reg_vals,
            hovertemplate=(
                "<b>%{y} · %{x}</b><br>"
                "Pasajeros: <b>%{z:,.0f}</b><br>"
                "Registros: %{customdata:,.0f}<extra></extra>"
            ),
        )
    )
    # Mostrar etiquetas cada 2 horas (09:00, 11:00, 13:00, 15:00, 17:00) para evitar solapamiento
    ticks_visibles = etq_horas[::2] if len(etq_horas) > 6 else etq_horas
    fig.update_layout(
        height=230,
        margin=dict(l=8, r=8, t=12, b=32),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="sans-serif", color=DH_NAVY, size=11.5),
        separators=",.",
        xaxis=dict(
            showgrid=False,
            linecolor="#CFDCE5",
            tickangle=0,
            tickmode="array",
            tickvals=ticks_visibles,
            ticktext=ticks_visibles,
        ),
        yaxis=dict(showgrid=False, autorange=True),
    )
    return fig


def _dh_fig_tipo_embarcacion(df_f):
    """Construye el ranking horizontal de demanda por tipo de embarcación."""
    grp = df_f.groupby("tipo_embarcacion", as_index=False).agg(
        pasajeros=("numero_pasajeros", "sum"),
        registros=("numero_pasajeros", "count"),
    ).sort_values("pasajeros", ascending=True)

    total_p = float(grp["pasajeros"].sum()) or 1.0
    grp["etiqueta"] = [_dh_nombre_tipo(t) for t in grp["tipo_embarcacion"]]
    grp["pct"] = grp["pasajeros"] / total_p * 100.0

    n = len(grp)
    # Degradado turquesa más intenso en la categoría líder
    paleta = ["#8DE2D9", "#6ED9CE", "#50CFC3", "#36C5B7", "#1CB8A9", "#12A89B"]
    if n <= len(paleta):
        colores = paleta[len(paleta) - n:]
    else:
        colores = [DH_TEAL_MID] * n

    fig = go.Figure(
        go.Bar(
            x=grp["pasajeros"],
            y=grp["etiqueta"],
            orientation="h",
            marker=dict(color=colores, cornerradius=4),
            text=[f"{v:.1f}%".replace(".", ",") for v in grp["pct"]],
            textposition="outside",
            textfont=dict(size=10.5, color=DH_NAVY),
            customdata=list(zip(grp["registros"].tolist(), grp["pct"].tolist())),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Pasajeros: <b>%{x:,.0f}</b><br>"
                "Participación: %{customdata[1]:.1f}%<br>"
                "Registros: %{customdata[0]:,.0f}<extra></extra>"
            ),
        )
    )
    x_max = float(grp["pasajeros"].max()) if not grp.empty else 1
    fig.update_layout(
        height=230,
        margin=dict(l=8, r=36, t=12, b=28),
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="sans-serif", color=DH_NAVY, size=11.5),
        separators=",.",
        xaxis=dict(showgrid=False, showticklabels=False, range=[0, x_max * 1.24]),
        yaxis=dict(showgrid=False, linecolor="#CFDCE5"),
        showlegend=False,
    )
    return fig


# ==============================================================================
# CONSTRUCCIÓN DE LA PESTAÑA 3 — DEMANDA HISTÓRICA
# ==============================================================================
with tab3:
    _dh_render_css()

    # Localizar únicamente los archivos de reservas (2022–2026) desde ruta portable
    dir_datos_dh = _resolver_directorio_datos()
    archivos_res_dh = sorted(
        a for a in (dir_datos_dh.rglob("*.csv") if dir_datos_dh.exists() else [])
        if "reserva" in a.stem.lower()
    )

    if not archivos_res_dh:
        st.warning(
            f"No se encontraron archivos de reservas en ({dir_datos_dh}). "
            "Cargue los CSV de reservas 2022–2026 para visualizar la demanda histórica."
        )
    else:
        firmas_dh = tuple((str(a), a.stat().st_size, a.stat().st_mtime_ns) for a in archivos_res_dh)
        df_dh, total_festivos_co = cargar_datos_demanda_historica(firmas_dh)

        anios_todos_dh = sorted(df_dh["anio"].unique().tolist())
        f_min_dh = df_dh["fecha_dt"].min().date()
        f_max_dh = df_dh["fecha_dt"].max().date()
        empresas_opciones = sorted(df_dh["empresa_embarcacion"].dropna().unique().tolist())
        tipos_opciones = sorted(df_dh["tipo_embarcacion"].dropna().unique().tolist())
        tipos_dia_opciones = ["Día hábil", "Fin de semana", "Festivo"]

        # Inicializar estado de años y fechas una sola vez
        if "dh_anios_activos" not in st.session_state:
            st.session_state["dh_anios_activos"] = list(anios_todos_dh)
        if "dh_fecha_ini" not in st.session_state:
            st.session_state["dh_fecha_ini"] = f_min_dh
        if "dh_fecha_fin" not in st.session_state:
            st.session_state["dh_fecha_fin"] = f_max_dh
        if "dh_granularidad" not in st.session_state:
            st.session_state["dh_granularidad"] = "Mensual"

        # Distribución principal de 2 columnas (panel lateral + analítica)
        dh_izq, dh_der = st.columns([1.15, 3.25], gap="medium", vertical_alignment="top")

        # ------------------------------------------------------------------
        # PANEL LATERAL IZQUIERDO — FILTROS DE ANÁLISIS
        # ------------------------------------------------------------------
        with dh_izq:
            with st.container(key="dh_filter_card"):
                ico_f = _img_svg(
                    '<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"></polygon>',
                    size=18, color=DH_NAVY, alt="Filtros",
                )
                st.html(f'<div class="gp-panel-title" style="margin-bottom:4px;">{ico_f}<span>Filtros de análisis</span></div>')

                # Botones de selección de años (2022–2025 turquesa, 2026 dorado)
                anios_sel_dh = [a for a in st.session_state["dh_anios_activos"] if a in anios_todos_dh]
                st.html('<div class="gp-mini-lbl">Año</div>')
                anios_hist = [a for a in anios_todos_dh if a != 2026]
                for i_a in range(0, len(anios_hist), 2):
                    fila_a = st.columns(2)
                    for col_a, yr in zip(fila_a, anios_hist[i_a:i_a + 2]):
                        on_yr = yr in anios_sel_dh
                        with col_a:
                            st.button(
                                f"✓  {yr}" if on_yr else f"{yr}",
                                key=f"dh_yr_{'on' if on_yr else 'off'}_{yr}",
                                width="stretch",
                                on_click=_dh_toggle_anio,
                                args=(yr, anios_todos_dh),
                            )
                # Botón ancho completo para 2026 (estimado sintético en dorado)
                if 2026 in anios_todos_dh:
                    on_26 = 2026 in anios_sel_dh
                    st.button(
                        "✓  2026 (estimado)" if on_26 else "2026 (estimado)",
                        key=f"dh_yr_{'on' if on_26 else 'off'}_2026",
                        width="stretch",
                        on_click=_dh_toggle_anio,
                        args=(2026, anios_todos_dh),
                    )

                # Rango de fechas basado en fecha_salida
                st.html('<div class="gp-mini-lbl">Rango de fechas</div>')
                d_c1, d_sep, d_c2 = st.columns([1.0, 0.09, 1.0], gap="small", vertical_alignment="center")
                with d_c1:
                    f_ini_sel = st.date_input(
                        "Desde",
                        min_value=f_min_dh,
                        max_value=f_max_dh,
                        format="DD/MM/YYYY",
                        label_visibility="collapsed",
                        key="dh_fecha_ini",
                    )
                with d_sep:
                    st.html('<div class="gp-sep-dash">–</div>')
                with d_c2:
                    f_fin_sel = st.date_input(
                        "Hasta",
                        min_value=f_min_dh,
                        max_value=f_max_dh,
                        format="DD/MM/YYYY",
                        label_visibility="collapsed",
                        key="dh_fecha_fin",
                    )

                # Selectores de Empresa, Tipo de embarcación y Tipo de día
                emp_sel = st.multiselect(
                    "Empresa",
                    options=empresas_opciones,
                    placeholder="Todos",
                    key="dh_empresas",
                )
                tipo_sel = st.multiselect(
                    "Tipo de embarcación",
                    options=tipos_opciones,
                    format_func=_dh_nombre_tipo,
                    placeholder="Todos",
                    key="dh_tipos",
                )
                dia_sel = st.multiselect(
                    "Tipo de día",
                    options=tipos_dia_opciones,
                    placeholder="Todos",
                    key="dh_tipos_dia",
                )

                # Nota de estado del calendario de festivos de Colombia
                if _HOLIDAYS_DISPONIBLE:
                    st.html(
                        f'<div class="dh-hol-note">Calendario de Colombia activo '
                        f'(<b>{total_festivos_co} festivos</b> 2022–2026 vía <i>holidays</i>).</div>'
                    )
                else:
                    st.warning("La librería 'holidays' no está disponible; los festivos no se distinguirán.")

                st.html('<hr class="gp-divider">')
                st.button(
                    "Limpiar filtros",
                    icon=":material/refresh:",
                    key="dh_btn_limpiar",
                    width="stretch",
                    on_click=_dh_limpiar_filtros,
                    args=(anios_todos_dh, f_min_dh, f_max_dh),
                )

        # ------------------------------------------------------------------
        # APLICACIÓN SIMULTÁNEA DE TODOS LOS FILTROS
        # ------------------------------------------------------------------
        if f_ini_sel > f_fin_sel:
            f_ini_sel, f_fin_sel = f_fin_sel, f_ini_sel

        mascara_dh = pd.Series(True, index=df_dh.index)
        if len(anios_sel_dh) != len(anios_todos_dh):
            mascara_dh &= df_dh["anio"].isin(anios_sel_dh)
        if f_ini_sel != f_min_dh or f_fin_sel != f_max_dh:
            mascara_dh &= df_dh["fecha_solo"].between(pd.Timestamp(f_ini_sel), pd.Timestamp(f_fin_sel))
        if emp_sel:
            mascara_dh &= df_dh["empresa_embarcacion"].isin(emp_sel)
        if tipo_sel:
            mascara_dh &= df_dh["tipo_embarcacion"].isin(tipo_sel)
        if dia_sel:
            mascara_dh &= df_dh["tipo_dia"].isin(dia_sel)

        df_dh_f = df_dh.loc[mascara_dh]

        # Cálculo de KPIs reales (demanda = suma de numero_pasajeros)
        total_reg_dh = len(df_dh_f)
        if total_reg_dh > 0:
            total_pas_dh = int(df_dh_f["numero_pasajeros"].sum())
            demanda_diaria_dh = df_dh_f.groupby("fecha_solo")["numero_pasajeros"].sum()
            prom_diario_dh = float(demanda_diaria_dh.mean())
            max_diario_dh = int(demanda_diaria_dh.max())
            fecha_max_dh = demanda_diaria_dh.idxmax().strftime("%d/%m/%Y")
        else:
            total_pas_dh = 0
            prom_diario_dh = 0.0
            max_diario_dh = 0
            fecha_max_dh = ""

        # ------------------------------------------------------------------
        # ÁREA PRINCIPAL DERECHA — ENCABEZADO, KPIs Y 5 GRÁFICOS PLOTLY
        # ------------------------------------------------------------------
        with dh_der:
            st.html(
                '<div class="gp-page-title">Demanda histórica</div>'
                '<div class="gp-page-sub" style="margin-bottom:6px;">'
                'Datos sintéticos · 2022–2025 (referencias históricas) · 2026 (estimado sintético)</div>'
                '<div class="dh-gold-note">● 2026 en dorado corresponde a datos sintéticos estimados — no son pronósticos de modelos ML</div>'
            )

            # 4 tarjetas KPI
            _dh_render_kpis(total_pas_dh, total_reg_dh, prom_diario_dh, max_diario_dh, fecha_max_dh)

            if total_reg_dh == 0:
                st.html(
                    '<div class="gp-empty-box">'
                    '<div class="gp-empty-title">No hay datos para los filtros seleccionados</div>'
                    '<div class="gp-empty-sub">Ajuste los años, fechas o categorías, o pulse <b>Limpiar filtros</b>.</div>'
                    "</div>"
                )
            else:
                # Fila 1: Evolución de pasajeros (2/3) + Demanda por año (1/3)
                r1_evol, r1_anio = st.columns([2.15, 1.05], gap="medium")

                with r1_evol:
                    with st.container(key="dh_card_evolucion"):
                        ev_tit, ev_btns = st.columns([1.8, 1.45], vertical_alignment="center")
                        with ev_tit:
                            st.html(
                                '<div class="dh-chart-title">Evolución de pasajeros</div>'
                            )
                        with ev_btns:
                            gran_actual = st.session_state["dh_granularidad"]
                            b1, b2, b3 = st.columns(3, gap="small")
                            for col_g, opcion_g in zip((b1, b2, b3), ("Diario", "Mensual", "Anual")):
                                activo_g = gran_actual == opcion_g
                                with col_g:
                                    st.button(
                                        opcion_g,
                                        key=f"dh_gran_{'on' if activo_g else 'off'}_{opcion_g.lower()}",
                                        width="stretch",
                                        on_click=_dh_set_granularidad,
                                        args=(opcion_g,),
                                    )
                        st.plotly_chart(
                            _dh_fig_evolucion(df_dh_f, gran_actual),
                            width="stretch",
                            config={"displaylogo": False},
                        )

                with r1_anio:
                    with st.container(key="dh_card_anual"):
                        st.html('<div class="dh-chart-title">Demanda por año</div>')
                        st.plotly_chart(
                            _dh_fig_anual(df_dh_f),
                            width="stretch",
                            config={"displaylogo": False},
                        )

                # Fila 2: Día de la semana | Mapa de calor día x hora | Tipo de embarcación
                r2_sem, r2_map, r2_tip = st.columns([1.0, 1.08, 1.04], gap="medium")

                with r2_sem:
                    with st.container(key="dh_card_semana"):
                        st.html('<div class="dh-chart-title">Demanda por día de la semana</div>')
                        st.plotly_chart(
                            _dh_fig_semana(df_dh_f),
                            width="stretch",
                            config={"displaylogo": False},
                        )

                with r2_map:
                    with st.container(key="dh_card_mapa"):
                        st.html('<div class="dh-chart-title">Demanda por día y hora</div>')
                        st.plotly_chart(
                            _dh_fig_mapa_calor(df_dh_f),
                            width="stretch",
                            config={"displaylogo": False},
                        )

                with r2_tip:
                    with st.container(key="dh_card_tipo"):
                        st.html('<div class="dh-chart-title">Demanda por embarcación</div>')
                        st.plotly_chart(
                            _dh_fig_tipo_embarcacion(df_dh_f),
                            width="stretch",
                            config={"displaylogo": False},
                        )

            st.html(
                '<div class="dh-footnote">'
                'Demanda calculada como la suma de <b>numero_pasajeros</b> según <b>fecha_salida</b> '
                'sobre los CSV originales (2022–2026). Las visualizaciones se actualizan dinámicamente con todos los filtros.'
                "</div>"
            )
# ==============================================================================
# 13.4. Evaluación de modelos — Comparativa interactiva (Validación 2024 / Prueba 2025)
# ==============================================================================
import plotly.graph_objects as go
import numpy as np
import pandas as pd
import json
from pathlib import Path

# Intentar ubicar la última carpeta de modelos de manera dinámica
ruta_base_modelos = (Path(__file__).resolve().parent / "modelos")
subcarpetas_modelos = sorted([d for d in ruta_base_modelos.iterdir() if d.is_dir()]) if ruta_base_modelos.exists() else []
ruta_activa_modelos = subcarpetas_modelos[-1] if subcarpetas_modelos else (Path(__file__).resolve().parent / "modelos")

# Paleta de colores única asignada por modelo
COLORES_MODELOS_EV = {
    "Naïve estacional": "#A0AEC0",
    "Regresión Ridge": "#0D293B",
    "Random Forest": "#149D98",
    "Red neuronal MLP": "#D4A72C"
}

def _ev_cargar_metricas_csv(ruta_csv):
    if Path(ruta_csv).exists():
        return pd.read_csv(ruta_csv)
    return pd.DataFrame()

with tab4:
    st.html("""
    <style>
        .ev-title { font-size: 26px; font-weight: 800; color: #0C283B; margin-bottom: 2px; }
        .ev-sub { font-size: 14px; color: #4A6578; margin-bottom: 15px; }
        .ev-chart-card { background: #FFFFFF; border: 1px solid #DCE6EE; border-radius: 14px; padding: 16px; box-shadow: 0 3px 12px rgba(12, 40, 59, 0.05); }
    </style>
    """)
    
    st.html('<div class="ev-title">Evaluación de modelos</div>')
    st.html('<div class="ev-sub">Evaluación detallada del desempeño de los modelos entrenados sobre los conjuntos de validación (2024) y prueba (2025).</div>')

    if not ruta_activa_modelos.exists():
        st.warning(f"Directorio de modelos no encontrado en: {ruta_activa_modelos}. Asegúrese de ejecutar los bloques anteriores de exportación.")
    else:
        # Configurar filtros
        ev_f_col, ev_f_sp = st.columns([1.5, 3.0])
        with ev_f_col:
            conjunto_eval = st.selectbox(
                "Conjunto de evaluación",
                options=["Validación 2024", "Prueba 2025"],
                index=1 # Prueba 2025 por defecto
            )
        
        # Cargar datos correspondientes
        if conjunto_eval == "Validación 2024":
            df_metricas = _ev_cargar_metricas_csv(ruta_activa_modelos / "metricas_validacion.csv")
            # Calcular mejoras manuales sobre validación si no vienen en el CSV original
            if not df_metricas.empty and "Mejora MAE (%)" not in df_metricas.columns:
                ref_row = df_metricas[df_metricas["Modelo"] == "Naïve estacional"]
                if not ref_row.empty:
                    mae_ref = ref_row["MAE"].values[0]
                    rmse_ref = ref_row["RMSE"].values[0]
                    df_metricas["Mejora MAE (%)"] = (1 - df_metricas["MAE"] / mae_ref) * 100
                    df_metricas["Mejora RMSE (%)"] = (1 - df_metricas["RMSE"] / rmse_ref) * 100
        else:
            df_metricas = _ev_cargar_metricas_csv(ruta_activa_modelos / "metricas_prueba.csv")

        if df_metricas.empty:
            st.error("No se pudieron cargar las métricas de evaluación de este conjunto.")
        else:
            # Ordenar por menor MAE de manera consistente
            df_metricas = df_metricas.sort_values("MAE").reset_index(drop=True)
            mejor_fila = df_metricas.iloc[0]
            
            # KPIs
            k_mejor_mod = mejor_fila["Modelo"]
            k_mae = mejor_fila["MAE"]
            k_rmse = mejor_fila["RMSE"]
            k_r2 = mejor_fila["R²"]
            
            ico_trophy = _img_svg('<polygon points="5 3 19 3 19 12 5 12"></polygon><path d="M12 12v8M9 21h6"></path><path d="M19 6a3 3 0 0 1 0 6h-2"></path><path d="M5 6a3 3 0 0 0 0 6h2"></path>', size=24, color="#0D293B")
            ico_target = _img_svg('<circle cx="12" cy="12" r="10"></circle><circle cx="12" cy="12" r="6"></circle><circle cx="12" cy="12" r="2"></circle>', size=23, color="#0D293B")
            ico_square = _img_svg('<rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><line x1="9" y1="9" x2="15" y2="15"></line>', size=23, color="#0D293B")
            ico_r2 = _img_svg('<circle cx="12" cy="12" r="10"></circle><line x1="14.5" y1="9.5" x2="9.5" y2="14.5"></line>', size=24, color="#0D293B")
            
            st.html(f"""
            <div class="gp-kpi-grid">
                <div class="gp-kpi-card">
                    <div class="gp-kpi-circle">{ico_trophy}</div>
                    <div>
                        <div class="gp-kpi-label">Líder del conjunto</div>
                        <div class="gp-kpi-value" style="font-size: 20px; font-weight: 800;">{escape(k_mejor_mod)}</div>
                    </div>
                </div>
                <div class="gp-kpi-card">
                    <div class="gp-kpi-circle">{ico_target}</div>
                    <div>
                        <div class="gp-kpi-label">MAE (Líder)</div>
                        <div class="gp-kpi-value">{k_mae:,.2f}</div>
                    </div>
                </div>
                <div class="gp-kpi-card">
                    <div class="gp-kpi-circle">{ico_square}</div>
                    <div>
                        <div class="gp-kpi-label">RMSE (Líder)</div>
                        <div class="gp-kpi-value">{k_rmse:,.2f}</div>
                    </div>
                </div>
                <div class="gp-kpi-card">
                    <div class="gp-kpi-circle">{ico_r2}</div>
                    <div>
                        <div class="gp-kpi-label">R² (Líder)</div>
                        <div class="gp-kpi-value">{k_r2:,.4f}</div>
                    </div>
                </div>
            </div>
            """)
            
            # Gráficas de barras comparativas lado a lado
            g_mae, g_rmse, g_r2 = st.columns(3, gap="medium")
            
            def _crear_barras_eval(df, metrica_lbl, titulo_lbl, es_r2=False):
                df_sorted = df.sort_values(metrica_lbl, ascending=not es_r2)
                colores_graf = [COLORES_MODELOS_EV.get(m, "#149D98") for m in df_sorted["Modelo"]]
                
                fig = go.Figure(go.Bar(
                    x=df_sorted[metrica_lbl],
                    y=df_sorted["Modelo"],
                    orientation='h',
                    marker=dict(color=colores_graf, cornerradius=4),
                    text=[f"{v:,.4f}" if es_r2 else f"{v:,.2f}" for v in df_sorted[metrica_lbl]],
                    textposition='outside',
                    textfont=dict(size=10, color="#0D293B"),
                    hovertemplate="<b>%{y}</b><br>" + metrica_lbl + ": <b>%{x}</b><extra></extra>"
                ))
                
                m_val = float(df_sorted[metrica_lbl].max()) if not df_sorted.empty else 1
                fig.update_layout(
                    height=190,
                    margin=dict(l=8, r=34, t=25, b=5),
                    plot_bgcolor="#FFFFFF",
                    paper_bgcolor="#FFFFFF",
                    font=dict(family="sans-serif", color="#0D293B", size=11),
                    separators=",.",
                    title=dict(text=titulo_lbl, font=dict(size=13, color="#0D293B", weight="bold"), y=0.98),
                    xaxis=dict(showgrid=False, showticklabels=False, range=[0, m_val * 1.25]),
                    yaxis=dict(showgrid=False, linecolor="#CFDCE5"),
                    showlegend=False
                )
                return fig
            
            with g_mae:
                with st.container(key="dh_card_eval_mae"):
                    st.plotly_chart(_crear_barras_eval(df_metricas, "MAE", "Error absoluto medio (MAE)"), width="stretch", config={"displaylogo": False})
            with g_rmse:
                with st.container(key="dh_card_eval_rmse"):
                    st.plotly_chart(_crear_barras_eval(df_metricas, "RMSE", "Raíz del error cuadrático (RMSE)"), width="stretch", config={"displaylogo": False})
            with g_r2:
                with st.container(key="dh_card_eval_r2"):
                    st.plotly_chart(_crear_barras_eval(df_metricas, "R²", "Coeficiente de determinación (R²)", es_r2=True), width="stretch", config={"displaylogo": False})
                    
            # Tabla comparativa y botón de descarga
            st.html('<div style="height: 10px;"></div>')
            with st.container(key="gp_table_card_eval"):
                st.html('<div class="dh-chart-title">Tabla comparativa de desempeño</div>')
                
                # Renderizar tabla HTML
                ths = ["<th>Modelo</th>", "<th class='num'>MAE</th>", "<th class='num'>RMSE</th>", "<th class='num'>R²</th>", "<th class='num'>Mejora MAE (%)</th>", "<th class='num'>Mejora RMSE (%)</th>"]
                filas_html = []
                for _, r in df_metricas.iterrows():
                    m_lbl = escape(r["Modelo"])
                    bold_cls = " class='bold-num'" if r["Modelo"] == k_mejor_mod else ""
                    filas_html.append(f"""
                    <tr{bold_cls}>
                        <td>{m_lbl}</td>
                        <td class='num'>{r['MAE']:,.2f}</td>
                        <td class='num'>{r['RMSE']:,.2f}</td>
                        <td class='num'>{r['R²']:,.4f}</td>
                        <td class='num'>{r['Mejora MAE (%)']:,.2f}%</td>
                        <td class='num'>{r['Mejora RMSE (%)']:,.2f}%</td>
                    </tr>
                    """)
                    
                st.html("""
                <div class="gp-table-wrap">
                    <table class="gp-data-table">
                        <thead><tr>""".join(ths) + """</tr></thead>
                        <tbody>""".join(filas_html) + """</tbody>
                    </table>
                </div>
                """)
                
                # Descarga
                st.html('<div style="height: 10px;"></div>')
                nom_csv_ev = f"guatape_evaluacion_{_slug_clave(conjunto_eval)}.csv"
                st.download_button(
                    label="Exportar métricas en CSV",
                    data=df_metricas.to_csv(index=False).encode("utf-8-sig"),
                    file_name=nom_csv_ev,
                    mime="text/csv",
                    icon=":material/download:",
                    key=f"gp_eval_download_btn_{_slug_clave(conjunto_eval)}"
                )

# ==============================================================================
# 13.5. Pronóstico de demanda — Interfaz interactiva y estimación futura recursiva
# ==============================================================================
import json
from pathlib import Path
from datetime import timedelta
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import joblib
import holidays
import streamlit as st

_PR_VARIABLES = ["mes", "dia_semana", "fin_de_semana", "es_festivo",
                 "rezago_1", "rezago_7", "rezago_14", "promedio_7", "promedio_30"]
_PR_MODELOS = ["Naïve estacional", "Regresión Ridge", "Random Forest", "Red neuronal MLP"]
_PR_BASE = (Path(__file__).resolve().parent / "modelos")
_PR_CANDIDATOS = sorted(
    [p for p in _PR_BASE.iterdir() if p.is_dir() and (p / "configuracion.json").is_file()],
    reverse=True
) if _PR_BASE.is_dir() else []
_PR_RUTA = _PR_CANDIDATOS[0] if _PR_CANDIDATOS else None

def _pr_configuracion():
    if _PR_RUTA is None:
        return {}
    with (_PR_RUTA / "configuracion.json").open(encoding="utf-8") as f:
        return json.load(f)

def _pr_formato(valor, decimales=0):
    return f"{valor:,.{decimales}f}".replace(",", "@").replace(".", ",").replace("@", ".")

def _pr_icono(nombre, color="#008B8B", tam=30):
    dibujos = {
        "grafico": '<path d="M3 19h18M4 16l5-6 4 4 8-9M16 5h5v5"/>',
        "personas": '<circle cx="12" cy="7" r="3"/><path d="M5 21v-3a7 7 0 0 1 14 0v3M2 19v-2a5 5 0 0 1 3-5M22 19v-2a5 5 0 0 0-3-5"/>',
        "calendario": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4M17 3v4M3 11h18"/>',
        "estrella": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4M17 3v4M3 10h18M12 12l1.2 2.3 2.6.4-1.9 1.8.5 2.6-2.4-1.2-2.3 1.2.4-2.6-1.9-1.8 2.6-.4z"/>',
        "tabla": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18M9 9v11M15 9v11M3 14h18"/>',
        "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7h.01"/>'
    }
    return f'<svg width="{tam}" height="{tam}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{dibujos[nombre]}</svg>'

@st.cache_data(show_spinner=False)
def _pr_cargar_historico(ruta, version_archivo, corte):
    df = pd.read_csv(ruta)
    df["fecha_dt"] = pd.to_datetime(df["fecha_salida"], errors="coerce").dt.normalize()
    df["pasajeros"] = pd.to_numeric(df["pasajeros"], errors="coerce")
    df = df.dropna(subset=["fecha_dt", "pasajeros"])
    df = df.loc[df["fecha_dt"] <= pd.Timestamp(corte)].sort_values("fecha_dt")
    if df["fecha_dt"].duplicated().any():
        raise ValueError("Demanda_Diaria.csv contiene fechas duplicadas.")
    if (df["pasajeros"] < 0).any():
        raise ValueError("El histórico contiene cantidades negativas.")
    return df

@st.cache_resource(show_spinner=False)
def _pr_cargar_modelo(ruta, nombre, version_archivos):
    p = Path(ruta)
    if nombre == "Random Forest":
        return joblib.load(p / "random_forest.joblib")
    if nombre == "Regresión Ridge":
        return joblib.load(p / "ridge.joblib")
    if nombre == "Red neuronal MLP":
        import tensorflow as tf
        return (
            tf.keras.models.load_model(p / "mlp.keras", compile=False),
            joblib.load(p / "escaladores_mlp.joblib")
        )
    return None

def _pr_archivos_modelo(nombre):
    return {
        "Naïve estacional": [],
        "Regresión Ridge": ["ridge.joblib"],
        "Random Forest": ["random_forest.joblib"],
        "Red neuronal MLP": ["mlp.keras", "escaladores_mlp.joblib"]
    }[nombre]

def _pr_features(fecha, historial, variables):
    fecha = pd.Timestamp(fecha)
    ventana = historial.reindex(pd.date_range(
        end=fecha - pd.Timedelta(days=1), periods=30, freq="D"
    ))
    if ventana.isna().any():
        raise ValueError("Se requieren 30 días consecutivos para calcular los rezagos.")
    cal = holidays.Colombia(years=fecha.year)
    features = {
        "mes": fecha.month,
        "dia_semana": fecha.dayofweek,
        "fin_de_semana": int(fecha.dayofweek >= 5),
        "es_festivo": int(fecha.date() in cal),
        "rezago_1": ventana.iloc[-1],
        "rezago_7": ventana.iloc[-7],
        "rezago_14": ventana.iloc[-14],
        "promedio_7": ventana.tail(7).mean(),
        "promedio_30": ventana.mean()
    }
    if not set(variables).issubset(features):
        raise ValueError("Las variables exportadas no coinciden con el bloque 4.")
    return pd.DataFrame([features], columns=variables)

def _pr_recursivo(serie, dias, nombre, modelo, variables):
    historial = serie.copy().astype(float)
    filas = []
    for paso in range(1, dias + 1):
        fecha = historial.index.max() + pd.Timedelta(days=1)
        X = _pr_features(fecha, historial, variables)
        if nombre == "Naïve estacional":
            pred = historial.loc[fecha - pd.Timedelta(days=7)]
        elif nombre == "Regresión Ridge":
            pred = modelo["modelo"].predict(modelo["escalador"].transform(X))[0]
        elif nombre == "Random Forest":
            pred = modelo.predict(X)[0]
        elif nombre == "Red neuronal MLP":
            red, escaladores = modelo
            X_esc = escaladores["escalador_X"].transform(X)
            pred_esc = red.predict(X_esc, verbose=0)
            pred = escaladores["escalador_y"].inverse_transform(pred_esc).ravel()[0]
        else:
            raise ValueError("Modelo no reconocido.")
        pred = float(pred)
        if not np.isfinite(pred):
            raise ValueError("El modelo generó una predicción no finita.")
        pred = max(0.0, pred)
        historial.loc[fecha] = pred
        filas.append({"Fecha": fecha, "Pasajeros estimados": pred, "Horizonte": paso})
    return pd.DataFrame(filas)

def _pr_titulo(icono, titulo):
    st.html(f'<div class="gp-pr-section">{_pr_icono(icono, tam=23)}<span>{titulo}</span></div>')

def _pr_tarjeta(icono, etiqueta, valor, nota="", pico=False):
    color = "#D4A72C" if pico else "#008B8B"
    clase = " gp-pr-pico" if pico else ""
    st.html(f"""
        <div class="gp-pr-kpi{clase}">
            <div class="gp-pr-icono">{_pr_icono(icono, color, 33)}</div>
            <div class="gp-pr-kpi-texto">
                <div class="gp-pr-etiqueta">{etiqueta}</div>
                <div class="gp-pr-valor">{valor}</div>
                <div class="gp-pr-nota">{nota}</div>
            </div>
        </div>
    """)

def _pr_grafica(hist, resultado, corte):
    fig = go.Figure()
    h = hist.tail(5)
    corto = len(resultado) <= 10
    fig.add_trace(go.Scatter(
        x=h["fecha_dt"], y=h["pasajeros"],
        name="Histórico sintético",
        mode="lines+markers+text" if corto else "lines+markers",
        line=dict(color="#0C283B", width=3),
        marker=dict(size=9, color="#0C283B"),
        text=[_pr_formato(v) for v in h["pasajeros"]] if corto else None,
        textposition="top center",
        hovertemplate="Fecha: %{x|%d/%m/%Y}<br>Pasajeros: %{y:,.0f}<extra></extra>"
    ))
    fig.add_trace(go.Scatter(
        x=resultado["Fecha"], y=resultado["Pasajeros estimados"],
        name="Pronóstico",
        mode="lines+markers+text" if corto else "lines+markers",
        line=dict(color="#008B8B", width=3, dash="dash"),
        marker=dict(size=9, symbol="circle-open", color="#008B8B", line=dict(width=2)),
        text=[_pr_formato(v, 2) for v in resultado["Pasajeros estimados"]] if corto else None,
        textposition="top center",
        hovertemplate="Fecha: %{x|%d/%m/%Y}<br>Pasajeros: %{y:,.2f}<extra></extra>"
    ))
    fig.add_vline(x=pd.Timestamp(corte) + pd.Timedelta(hours=12),
                  line_dash="dot", line_color="#64748B", line_width=1.5)
    max_y = max(float(h["pasajeros"].max()), float(resultado["Pasajeros estimados"].max()), 1)
    fig.update_layout(
        height=350, margin=dict(l=12, r=18, t=24, b=16),
        plot_bgcolor="white", paper_bgcolor="white",
        font=dict(color="#0C283B", size=12),
        xaxis=dict(title="Fecha", tickformat="%d/%m/%Y", gridcolor="#E3EAF0",
                   tickangle=0, automargin=True),
        yaxis=dict(title="Pasajeros", range=[0, max_y * 1.16], gridcolor="#E3EAF0",
                   tickformat=",.0f"),
        legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.23),
        separators=",."
    )
    return fig

# Estilos limitados a los componentes del bloque 13.5.
st.html("""
<style>
.gp-pr-header,.gp-pr-section{display:flex;align-items:center;gap:12px;color:#0C283B;font-weight:800}
.gp-pr-header{font-size:29px;margin:1px 0 0}
.gp-pr-subtitle{color:#526473;font-size:15px;margin:0 0 6px 42px}
.gp-pr-section{font-size:19px;margin:0 0 4px}
.st-key-gp_pr_config_card,.st-key-gp_pr_chart_card,.st-key-gp_pr_panel_left_card,.st-key-gp_pr_panel_right_card {
    background:#fff;border:1px solid #DCE6EE;border-radius:12px;padding:14px 18px;
    box-shadow:0 2px 8px rgba(12,40,59,.04);
}
.st-key-gp_pr_config_card [data-testid="stForm"]{padding:0;border:0}
.st-key-gp_pr_config_card [data-testid="stFormSubmitButton"] button,
.st-key-gp_pr_download_btn button{
    background:#008B8B!important;color:white!important;border:0!important;
    font-weight:700!important;border-radius:8px!important;min-height:40px!important;
}
.st-key-gp_pr_config_card [data-testid="stFormSubmitButton"] button:hover,
.st-key-gp_pr_download_btn button:hover{background:#006E70!important;color:white!important}
.gp-pr-kpi{width:100%;box-sizing:border-box;background:white;border:1px solid #DCE6EE;
    border-left:6px solid #149D98;border-radius:12px;padding:16px;min-height:104px;
    display:flex;align-items:center;gap:16px}
.gp-pr-pico{border-left-color:#D4A72C}
.gp-pr-icono{width:62px;height:62px;flex:0 0 62px;border-radius:13px;background:#E0F5F3;
    display:flex;align-items:center;justify-content:center}
.gp-pr-pico .gp-pr-icono{background:#FAF2E1}
.gp-pr-etiqueta{font-weight:650;font-size:15px;color:#0C283B}
.gp-pr-valor{font-size:29px;font-weight:800;color:#008B8B;line-height:1.25;overflow-wrap:anywhere}
.gp-pr-nota{font-size:13px;color:#526473}
.gp-pr-nota:empty{display:none}
.gp-pr-tabla{width:100%;overflow:auto;max-height:238px;border:1px solid #DCE6EE;border-radius:8px}
.gp-pr-tabla table{width:100%;border-collapse:collapse;font-size:13px;white-space:nowrap}
.gp-pr-tabla th{background:#0C283B;color:white;padding:8px 10px;text-align:left;position:sticky;top:0}
.gp-pr-tabla td{padding:7px 10px;border-bottom:1px solid #E3EAF0;color:#0C283B}
.gp-pr-tabla tr:nth-child(even){background:#F5F8FA}
.gp-pr-tabla td:nth-child(2),.gp-pr-tabla td:nth-child(3),.gp-pr-tabla th:nth-child(2),.gp-pr-tabla th:nth-child(3){text-align:right}
@media(max-width:900px){.gp-pr-kpi{padding:12px;gap:10px}.gp-pr-valor{font-size:23px}.gp-pr-icono{width:44px;flex-basis:44px;height:44px}}
</style>
""")

with tab5:
    st.html(f'<div class="gp-pr-header">{_pr_icono("grafico", tam=33)}<span>Pronóstico de demanda</span></div><div class="gp-pr-subtitle">Escenario sintético · Pronóstico recursivo</div>')

    try:
        meta = _pr_configuracion()
        variables = meta.get("variables_predictoras", _PR_VARIABLES)
        # Corte del experimento actual (bloque 12). Puede venir de la configuración exportada.
        corte_config = meta.get("fecha_corte_historico") or "2025-12-31"
        ruta_hist = (Path(__file__).resolve().parent / "datos_procesados" / "Demanda_Diaria.csv")
        if not ruta_hist.is_file():
            raise FileNotFoundError("No se encontró Demanda_Diaria.csv en datos_procesados.")
        hist = _pr_cargar_historico(str(ruta_hist), ruta_hist.stat().st_mtime_ns, str(corte_config))
        if hist.empty:
            raise ValueError("No existen datos válidos hasta el corte de referencia.")
        corte = hist["fecha_dt"].max().date()
        fecha_min = corte + timedelta(days=1)
        fecha_max = corte + timedelta(days=365)
        disponibles = [m for m in _PR_MODELOS if m == "Naïve estacional" or (
            _PR_RUTA is not None and all((_PR_RUTA / a).is_file() for a in _pr_archivos_modelo(m))
        )]
        preferido = meta.get("modelo_seleccionado", "Random Forest")
        if preferido not in disponibles:
            preferido = "Random Forest" if "Random Forest" in disponibles else disponibles[0]
    except Exception as error:
        st.error(f"No fue posible preparar el pronóstico: {error}")
    else:
        # Las claves incluyen el corte: los calendarios no conservan fechas inválidas al cambiar el histórico.
        clave_corte = corte.isoformat()
        firma = (str(_PR_RUTA), clave_corte, ruta_hist.stat().st_mtime_ns,
                 (_PR_RUTA / "configuracion.json").stat().st_mtime_ns if _PR_RUTA else 0)
        if st.session_state.get("gp_pr_firma") != firma:
            st.session_state.pop("gp_pr_resultado", None)
            st.session_state["gp_pr_firma"] = firma

        with st.container(key="gp_pr_config_card"):
            with st.form("gp_pr_form"):
                a,b,c,d = st.columns([1.25,1,1,1.12], vertical_alignment="bottom")
                with a:
                    modelo_sel = st.selectbox("Modelo", disponibles, index=disponibles.index(preferido),
                                             key=f"gp_pr_modelo_{clave_corte}")
                with b:
                    desde = st.date_input("Desde", value=fecha_min, min_value=fecha_min, max_value=fecha_max,
                                          format="DD/MM/YYYY", key=f"gp_pr_desde_{clave_corte}")
                with c:
                    hasta = st.date_input("Hasta", value=min(fecha_min + timedelta(days=2), fecha_max),
                                          min_value=fecha_min, max_value=fecha_max,
                                          format="DD/MM/YYYY", key=f"gp_pr_hasta_{clave_corte}")
                with d:
                    generar = st.form_submit_button("Generar pronóstico", icon=":material/play_arrow:",
                                                    type="primary", use_container_width=True)

        if generar:
            st.session_state.pop("gp_pr_resultado", None)
            if desde > hasta:
                st.error("La fecha Desde no puede ser posterior a Hasta.")
            else:
                try:
                    archivos = _pr_archivos_modelo(modelo_sel)
                    version = tuple((_PR_RUTA / a).stat().st_mtime_ns for a in archivos)
                    with st.spinner("Generando pronóstico recursivo..."):
                        modelo = _pr_cargar_modelo(str(_PR_RUTA), modelo_sel, version)
                        serie = hist.set_index("fecha_dt")["pasajeros"]
                        df_pr = _pr_recursivo(serie, (hasta-corte).days, modelo_sel, modelo, variables)
                        df_pr = df_pr.loc[df_pr["Fecha"] >= pd.Timestamp(desde)].copy()
                        st.session_state["gp_pr_resultado"] = {"df": df_pr, "modelo": modelo_sel}
                except Exception as error:
                    st.error(f"No se pudo generar el pronóstico: {error}")

        resultado = st.session_state.get("gp_pr_resultado")
        if resultado is None:
            st.caption("Selecciona el modelo y el intervalo, y genera el pronóstico.")
        else:
            df_pr = resultado["df"]
            if not df_pr.empty:
                pred = df_pr["Pasajeros estimados"]
                pico = df_pr.loc[pred.idxmax()]
                k1,k2,k3 = st.columns(3)
                with k1:
                    _pr_tarjeta("personas", "Pasajeros estimados", _pr_formato(pred.sum()))
                with k2:
                    _pr_tarjeta("calendario", "Promedio diario", _pr_formato(pred.mean()))
                with k3:
                    _pr_tarjeta("estrella", "Día de mayor demanda", pico["Fecha"].strftime("%d/%m/%Y"),
                                _pr_formato(pico["Pasajeros estimados"])+" pasajeros", pico=True)
                with st.container(key="gp_pr_chart_card"):
                    _pr_titulo("grafico", "Evolución de la demanda")
                    st.plotly_chart(_pr_grafica(hist, df_pr, corte), use_container_width=True,
                                    config={"displaylogo": False}, key="gp_pr_chart")
                izquierda,derecha = st.columns([1.08,1])
                with izquierda:
                    with st.container(key="gp_pr_panel_left_card"):
                        _pr_titulo("tabla", "Detalle del pronóstico")
                        tabla = df_pr.copy()
                        tabla["Fecha"] = tabla["Fecha"].dt.strftime("%d/%m/%Y")
                        tabla["Pasajeros estimados"] = tabla["Pasajeros estimados"].map(lambda v:_pr_formato(v,2))
                        st.html('<div class="gp-pr-tabla">'+tabla.to_html(index=False, border=0)+'</div>')
                with derecha:
                    with st.container(key="gp_pr_panel_right_card"):
                        _pr_titulo("info", "Alcance del pronóstico")
                        info, descarga = st.columns([1.4,1], vertical_alignment="center")
                        with info:
                            st.markdown(f"**Último dato histórico:** {corte:%d/%m/%Y}")
                            st.caption("El error puede aumentar con el horizonte.")
                        with descarga:
                            exportar = df_pr.copy()
                            exportar["Fecha"] = exportar["Fecha"].dt.strftime("%Y-%m-%d")
                            exportar["Modelo"] = resultado["modelo"]
                            st.download_button(
                                "Descargar CSV", exportar.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig"),
                                file_name="GuatapePredict_Pronostico.csv", mime="text/csv",
                                icon=":material/download:", type="primary",
                                key="gp_pr_download_btn", use_container_width=True
                            )

# ==============================================================================
# 14. Resumen operativo — Indicadores ejecutivos y apoyo a la planificación
# ==============================================================================
import pandas as pd
import plotly.graph_objects as go
import unicodedata
from pathlib import Path
from html import escape
import streamlit as st

def _ro_texto(valor):
    return escape(str(valor))

def _ro_columna(df, nombre):
    def normalizar(s):
        return "".join(c for c in unicodedata.normalize("NFKD", str(s).lower())
                       if not unicodedata.combining(c)).strip()
    objetivo = normalizar(nombre)
    return next((c for c in df.columns if normalizar(c) == objetivo), None)

def _ro_metricas(ruta, preferido):
    if ruta is None or not (ruta / "metricas_prueba.csv").is_file():
        return None
    df = pd.read_csv(ruta / "metricas_prueba.csv")
    if len(df.columns) == 1:
        df = pd.read_csv(ruta / "metricas_prueba.csv", sep=";")
    col_modelo = _ro_columna(df, "Modelo")
    col_mae = _ro_columna(df, "MAE")
    if col_modelo is None or col_mae is None:
        return None
    df[col_mae] = pd.to_numeric(df[col_mae], errors="coerce")
    df = df.dropna(subset=[col_mae])
    if df.empty:
        return None
    elegidos = df[df[col_modelo].astype(str).str.strip().str.casefold() == str(preferido).strip().casefold()]
    if elegidos.empty:
        return None
    fila = elegidos.iloc[0]
    def numero(nombre):
        col = _ro_columna(df, nombre)
        return pd.to_numeric(fila[col], errors="coerce") if col else None
    return {
        "modelo": str(fila[col_modelo]),
        "mae": float(fila[col_mae]),
        "rmse": numero("RMSE"),
        "r2": numero("R²") if _ro_columna(df, "R²") else numero("R2"),
        "mejora": numero("Mejora MAE (%)")
    }

def _ro_tarjeta(icono, etiqueta, valor, nota="", dorado=False):
    color = "#D4A72C" if dorado else "#008B8B"
    clase = " ro-dorado" if dorado else ""
    st.html(f"""
      <div class="ro-kpi{clase}">
        <div class="ro-icon">{_pr_icono(icono, color, 29)}</div>
        <div class="ro-content">
          <div class="ro-label">{_ro_texto(etiqueta)}</div>
          <div class="ro-value">{_ro_texto(valor)}</div>
          <div class="ro-note">{_ro_texto(nota)}</div>
        </div>
      </div>
    """)

def _ro_titulo(icono, titulo):
    st.html(f'<div class="ro-title">{_pr_icono(icono, tam=23)}<span>{_ro_texto(titulo)}</span></div>')

def _ro_layout(fig, altura=300):
    fig.update_layout(
        height=altura, paper_bgcolor="white", plot_bgcolor="white",
        font=dict(color="#0C283B", size=12), showlegend=False,
        margin=dict(l=12,r=16,t=18,b=12), separators=",.",
        xaxis=dict(automargin=True, gridcolor="#E8EFF4"),
        yaxis=dict(automargin=True, gridcolor="#E8EFF4", rangemode="tozero", tickformat=",.0f")
    )
    return fig

st.html("""
<style>
.ro-sub{color:#526473;font-size:15px;margin:0 0 8px}
.ro-kpi{box-sizing:border-box;width:100%;min-height:112px;display:flex;align-items:center;gap:12px;
background:white;border:1px solid #DCE6EE;border-left:5px solid #149D98;border-radius:12px;padding:13px}
.ro-dorado{border-left-color:#D4A72C}
.ro-icon{width:49px;height:49px;flex:0 0 49px;border-radius:11px;background:#E0F5F3;display:flex;align-items:center;justify-content:center}
.ro-dorado .ro-icon{background:#FAF2E1}
.ro-content{min-width:0}
.ro-label{font-size:13px;font-weight:650;color:#0C283B}
.ro-value{font-size:24px;font-weight:800;color:#008B8B;line-height:1.25;overflow-wrap:anywhere}
.ro-note{font-size:12px;color:#526473;line-height:1.35}
.ro-note:empty{display:none}
.ro-title{display:flex;align-items:center;gap:9px;font-weight:800;color:#0C283B;font-size:19px}
.st-key-ro_mes,.st-key-ro_semana,.st-key-ro_modelo,.st-key-ro_pronostico{
background:white;border:1px solid #DCE6EE;border-radius:12px;padding:15px 17px;box-shadow:0 2px 8px rgba(12,40,59,.04)}
.ro-model-name{color:#008B8B;font-weight:800;font-size:24px;margin:4px 0}
.ro-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:9px;margin:8px 0}
.ro-small{background:#F1F6F8;border-radius:8px;padding:10px}
.ro-small span{display:block;font-size:12px;color:#526473}
.ro-small strong{display:block;color:#0C283B;font-size:21px}
.ro-context{font-size:13px;color:#526473}
.ro-forecast-row{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:8px 0;border-bottom:1px solid #E3EAF0}
.ro-forecast-row:last-child{border-bottom:0}
.ro-forecast-row strong{color:#008B8B}
@media(max-width:1000px){.ro-kpi{padding:10px;gap:7px}.ro-value{font-size:20px}.ro-icon{width:36px;height:36px;flex-basis:36px}.ro-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
</style>
""")

# La pestaña Resumen y su título se crean en el bloque 13.1.
# Reutilizamos ese título para evitar encabezados duplicados.
with tab1:
    try:
        _ro_meta = _pr_configuracion()
        _ro_archivo = (Path(__file__).resolve().parent / "datos_procesados" / "Demanda_Diaria.csv")
        if not _ro_archivo.is_file():
            raise FileNotFoundError("No está disponible Demanda_Diaria.csv.")
        _ro_corte = _ro_meta.get("fecha_corte_historico") or "2025-12-31"
        _ro_hist = _pr_cargar_historico(str(_ro_archivo), _ro_archivo.stat().st_mtime_ns, str(_ro_corte))
        if _ro_hist.empty:
            raise ValueError("No hay datos históricos de referencia.")
        _ro_ini = _ro_hist["fecha_dt"].min()
        _ro_fin = _ro_hist["fecha_dt"].max()
        _ro_max = _ro_hist.loc[_ro_hist["pasajeros"].idxmax()]
        _ro_preferido = _ro_meta.get("modelo_seleccionado", "Random Forest")
        try:
            _ro_eval = _ro_metricas(_PR_RUTA, _ro_preferido)
        except Exception:
            _ro_eval = None
    except Exception as error:
        st.warning(f"El resumen operativo no está disponible: {error}")
    else:
        st.html(f'<div class="ro-sub">Embarcadero Único Guatapé · Histórico sintético del {_ro_ini:%d/%m/%Y} al {_ro_fin:%d/%m/%Y}</div>')
        # Cuatro indicadores calculados sobre el mismo histórico del bloque 12.
        r1,r2,r3,r4 = st.columns(4)
        with r1:
            _ro_tarjeta("personas", "Pasajeros históricos", _pr_formato(_ro_hist["pasajeros"].sum()), "Total del periodo")
        with r2:
            _ro_tarjeta("calendario", "Promedio diario", _pr_formato(_ro_hist["pasajeros"].mean()), f'{len(_ro_hist):,} días con datos'.replace(",", "."))
        with r3:
            _ro_tarjeta("estrella", "Mayor demanda diaria", _pr_formato(_ro_max["pasajeros"]), _ro_max["fecha_dt"].strftime("%d/%m/%Y"), True)
        with r4:
            _ro_tarjeta("grafico", "Modelo seleccionado", _ro_eval["modelo"] if _ro_eval else "No disponible",
                        "MAE: "+_pr_formato(_ro_eval["mae"],2)+" pasajeros" if _ro_eval else "Consultar evaluación")

        # Dos vistas ejecutivas del comportamiento de la demanda.
        g1,g2 = st.columns([1.55,1])
        with g1:
            with st.container(key="ro_mes"):
                _ro_titulo("grafico", "Demanda mensual")
                mensual = _ro_hist.set_index("fecha_dt")["pasajeros"].resample("MS").sum(min_count=1).tail(12)
                # No convertir meses sin datos en cero.
                graf = go.Figure(go.Bar(
                    x=mensual.index, y=mensual.values,
                    marker_color=["#149D98" if i==len(mensual)-1 else "#0C283B" for i in range(len(mensual))],
                    hovertemplate="Mes: %{x|%m/%Y}<br>Pasajeros: %{y:,.0f}<extra></extra>"
                ))
                _ro_layout(graf)
                graf.update_xaxes(tickformat="%m/%Y", dtick="M1")
                graf.update_yaxes(title="Pasajeros")
                st.plotly_chart(graf, use_container_width=True, config={"displaylogo":False}, key="ro_graf_mes")
                st.caption("Últimos 12 meses del histórico de referencia.")
        with g2:
            with st.container(key="ro_semana"):
                _ro_titulo("calendario", "Demanda por día de semana")
                semanal = _ro_hist.groupby(_ro_hist["fecha_dt"].dt.dayofweek)["pasajeros"].mean().reindex(range(7))
                dias = ["Lun","Mar","Mié","Jue","Vie","Sáb","Dom"]
                graf = go.Figure(go.Bar(
                    x=dias,y=semanal.values,
                    marker_color=["#0C283B"]*5+["#149D98"]*2,
                    hovertemplate="%{x}<br>Promedio: %{y:,.0f} pasajeros<extra></extra>"
                ))
                _ro_layout(graf)
                graf.update_yaxes(title="Promedio de pasajeros")
                st.plotly_chart(graf, use_container_width=True, config={"displaylogo":False}, key="ro_graf_semana")
                st.caption("Promedio diario según el día de la semana.")

        # Estado del modelo y última simulación generada, sin entrenar ni ejecutar otro pronóstico.
        a,b = st.columns([1,1])
        with a:
            with st.container(key="ro_modelo"):
                _ro_titulo("info", "Desempeño del modelo")
                if _ro_eval:
                    def met(v, dec=2, sufijo=""):
                        return _pr_formato(v,dec)+sufijo if v is not None and pd.notna(v) else "—"
                    st.html(f"""
                    <div class="ro-model-name">{_ro_texto(_ro_eval["modelo"])}</div>
                    <div class="ro-grid">
                      <div class="ro-small"><span>MAE · pasajeros</span><strong>{met(_ro_eval["mae"])}</strong></div>
                      <div class="ro-small"><span>RMSE · pasajeros</span><strong>{met(_ro_eval["rmse"])}</strong></div>
                      <div class="ro-small"><span>R²</span><strong>{met(_ro_eval["r2"],4)}</strong></div>
                    </div>
                    <div class="ro-context">Reducción MAE frente al modelo base: <strong>{met(_ro_eval["mejora"],2,"%")}</strong></div>
                    """)
                    st.caption("Resultados exportados del conjunto de prueba; no representan la precisión de todos los horizontes futuros.")
                else:
                    st.info("No se encontraron métricas exportadas del modelo seleccionado.")
        with b:
            with st.container(key="ro_pronostico"):
                _ro_titulo("grafico", "Último pronóstico generado")
                _ro_res = st.session_state.get("gp_pr_resultado")
                _ro_df = _ro_res.get("df") if isinstance(_ro_res, dict) else None
                if isinstance(_ro_df, pd.DataFrame) and not _ro_df.empty:
                    _ro_fut = _ro_df.sort_values("Fecha")
                    _ro_peak = _ro_fut.loc[_ro_fut["Pasajeros estimados"].idxmax()]
                    st.html(f"""
                    <div class="ro-model-name">{_ro_texto(_ro_res.get("modelo","Modelo"))}</div>
                    <div class="ro-context">{pd.Timestamp(_ro_fut["Fecha"].iloc[0]):%d/%m/%Y} — {pd.Timestamp(_ro_fut["Fecha"].iloc[-1]):%d/%m/%Y}</div>
                    <div class="ro-forecast-row"><span>Total estimado</span><strong>{_pr_formato(_ro_fut["Pasajeros estimados"].sum())} pasajeros</strong></div>
                    <div class="ro-forecast-row"><span>Promedio diario</span><strong>{_pr_formato(_ro_fut["Pasajeros estimados"].mean())} pasajeros</strong></div>
                    <div class="ro-forecast-row"><span>Pico · {pd.Timestamp(_ro_peak["Fecha"]):%d/%m/%Y}</span><strong>{_pr_formato(_ro_peak["Pasajeros estimados"])} pasajeros</strong></div>
                    """)
                    st.caption("Estimación recursiva sobre datos sintéticos; el error puede aumentar con el horizonte.")
                else:
                    st.info("Genera una proyección en la pestaña Pronóstico para consultar aquí sus indicadores operativos.")
