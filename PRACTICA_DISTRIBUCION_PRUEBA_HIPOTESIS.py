import streamlit as st
import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
from scipy.stats import norm
import plotly.graph_objects as go
import plotly.express as px  
import plotly.figure_factory as ff
import requests

st.set_page_config(page_title="PROYECTO_PyE", page_icon="🎀")

st.markdown("""
    <style>
    .stApp {
        background-color: #FFB7C5; 
    }
    
    h1, h2, h3, [data-testid="stSubheader"] {
        color: #C71585 !important; 
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        font-weight: bold;
    }

    .stMarkdown, p, label, .stText {
        color: #1A1A1A !important;
        font-weight: 500;
    }

    div[data-testid="stFileUploader"] section {
        background-color: #E1F5FE !important;
        border: 2px dashed #C71585 !important;
    }
    
    div[data-testid="stFileUploader"] [data-testid="stMarkdownContainer"] p,
    div[data-testid="stFileUploader"] span {
        color: #01579B !important; /* Azul fuerte para que se vea */
        font-weight: bold;
    }

    .stTextInput input, .stNumberInput input, .stSelectbox div[data-baseweb="select"] {
        background-color: #FFFFFF !important;
        color: #1A1A1A !important; /* Texto negro/gris oscuro */
        border: 2px solid #C71585 !important;
    }

    .stButton>button {
        background-color: #B3E5FC !important;
        color: #01579B !important;
        border-radius: 15px;
        border: 2px solid #C71585 !important;
        font-weight: bold;
    }

    .stAlert {
        background-color: #E1F5FE !important;
        color: #01579B !important;
        border: 1px solid #B3E5FC !important;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("Prueba de Hipótesis")
st.write("Análisis basado en la distribución de probabilidad y prueba de hipótesis.")

def obtener_z_critica(confianza, tipo_cola):
    alpha = 1 - confianza
    if tipo_cola == "Bilateral (≠)":
        return abs(stats.norm.ppf(alpha / 2))
    elif tipo_cola == "Superior (>)":
        return stats.norm.ppf(1 - alpha)
    else:
        return stats.norm.ppf(alpha)

archivo_cargado = st.file_uploader("Sube tu archivo CSV:", type="csv")

if archivo_cargado is not None:
    df = pd.read_csv(archivo_cargado, thousands=',')

    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='ignore')

    columnas_numericas = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if columnas_numericas:
        columna = st.selectbox("Selecciona la variable cuantitativa:", columnas_numericas)
        
        datos = pd.to_numeric(df[columna], errors='coerce').dropna()
        
        st.divider()
        
        st.subheader("Análisis Visual de los Datos")
        
        hist_data = [datos.tolist()]
        group_labels = [columna]
        
        fig_dist = ff.create_distplot(
            hist_data, group_labels, 
            bin_size=5, 
            colors=['#FFB6C1'], 
            show_rug=True 
        )
        
        fig_dist.update_layout(
            title=f"Histograma y Curva KDE: {columna}",
            template="plotly_white",
            height=400
        )
        st.plotly_chart(fig_dist, use_container_width=True)

        fig_box = px.box(
            datos, 
            y=datos.values, 
            points="all", 
            title=f"Boxplot de {columna}",
            color_discrete_sequence=['#FF69B4']
        )
        
        fig_box.update_layout(template="plotly_white", height=400)
        st.plotly_chart(fig_box, use_container_width=True)
        st.divider()

        media_real = float(datos.mean())
        
        col_input1, col_input2 = st.columns(2)
        with col_input1:
            mu_0 = st.number_input("Valor numérico para la prueba (μ₀):", value=media_real, format="%.4f")
        with col_input2:
            tipo_test = st.radio("Dirección de la prueba:", ["Bilateral (≠)", "Superior (>)", "Inferior (<)"])

        st.subheader("1. Planteamiento de Hipótesis")
        
        sugerencia_h0 = f"La media de {columna} es igual a {mu_0:.4f}"
        if tipo_test == "Bilateral (≠)":
            sugerencia_h1 = f"La media de {columna} es diferente a {mu_0:.4f}"
            simbolo_h1 = r"\neq"
        elif tipo_test == "Superior (>)":
            sugerencia_h1 = f"La media de {columna} es mayor a {mu_0:.4f}"
            simbolo_h1 = ">"
        else:
            sugerencia_h1 = f"La media de {columna} es menor a {mu_0:.4f}"
            simbolo_h1 = "<"

        h0_definida = st.text_input("Define tu Hipótesis Nula (H₀):", value=sugerencia_h0)
        h1_definida = st.text_input("Define tu Hipótesis Alternativa (H₁):", value=sugerencia_h1)

        st.write(f"**Planteamiento Final:**")
        st.write(f"H₀: {h0_definida}")
        st.write(f"H₁: {h1_definida}")
        
        st.latex(rf"H_0: \mu = {mu_0:.4f}")
        st.latex(rf"H_1: \mu {simbolo_h1} {mu_0:.4f}")

        alpha = st.select_slider("Nivel de significancia (α):", options=[0.01, 0.05, 0.10], value=0.05)
        
        n = len(datos)
        x_barra = datos.mean()
        sigma = datos.std(ddof=0)
        
        st.subheader("2. Hallar Z Crítica")
        z_crit = obtener_z_critica(1 - alpha, tipo_test)
        st.info(f"Valor crítico Z según tabla: {z_crit:.4f}")
        
        alpha_val = alpha
        
        if tipo_test == "Bilateral (≠)":
            area_busqueda = 1 - (alpha_val / 2)
            st.write(f"Como la hipótesis es **Bilateral**, el nivel de significancia se distribuye en **dos colas** (α/2): **{alpha_val/2:.4f}**")
            st.latex(rf"Z_{{critico}} = \pm Z_{{1 - \alpha/2}} = \pm Z_{{{area_busqueda:.4f}}}")
        
        else:
            area_busqueda = 1 - alpha_val if tipo_test == "Superior (>)" else alpha_val
            st.write(f"Como la hipótesis es **Unilateral ({tipo_test})**, el error se concentra en **una sola cola** (α): **{alpha_val:.4f}**")
            
            if tipo_test == "Superior (>)":
                st.latex(rf"Z_{{critico}} = Z_{{1 - \alpha}} = Z_{{{area_busqueda:.4f}}}")
            else:
                st.latex(rf"Z_{{critico}} = Z_{{\alpha}} = Z_{{{area_busqueda:.4f}}}")

        z_crit = obtener_z_critica(1 - alpha, tipo_test)
        
        if tipo_test == "Bilateral (≠)":
            st.info(f"Valores críticos Z según tabla: ±{z_crit:.4f}")
        else:
            st.info(f"Valor crítico Z según tabla: {z_crit:.4f}")

        st.subheader("3. Hallar Z Calculada")
        error_est = sigma / np.sqrt(n)
        z_calc = (x_barra - mu_0) / error_est
        
        st.latex(rf"Z_{{calc}} = \frac{{{x_barra:.4f} - {mu_0:.4f}}}{{{sigma:.4f} / \sqrt{{{n}}}}} = {z_calc:.6f}")

        st.subheader("4. Comparación y Decisión")
        
        rechazar = False
        if tipo_test == "Bilateral (≠)":
            rechazar = abs(z_calc) > abs(z_crit)
            condicion = f"|{z_calc:.6f}| > {abs(z_crit):.4f}"
        elif tipo_test == "Superior (>)":
            rechazar = z_calc > z_crit
            condicion = f"{z_calc:.6f} > {z_crit:.4f}"
        else:
            rechazar = z_calc < z_crit
            condicion = f"{z_calc:.6f} < {z_crit:.4f}"

        st.subheader("Visualización de la Decisión (Distribución Z)")

        z_axis = np.linspace(-4, 4, 1000)
        y_axis = norm.pdf(z_axis, 0, 1)

        fig_z = go.Figure()

        fig_z.add_trace(go.Scatter(x=z_axis, y=y_axis, mode='lines', name='Normal Estándar', line=dict(color='black', width=2)))

        if tipo_test == "Bilateral (≠)":
           
            z_fill_izq = np.linspace(-4, -abs(z_crit), 100)
            fig_z.add_trace(go.Scatter(x=z_fill_izq, y=norm.pdf(z_fill_izq, 0, 1), fill='tozeroy', name='Zona Rechazo', line=dict(color='red'), fillcolor='rgba(255, 0, 0, 0.3)'))

            z_fill_der = np.linspace(abs(z_crit), 4, 100)
            fig_z.add_trace(go.Scatter(x=z_fill_der, y=norm.pdf(z_fill_der, 0, 1), fill='tozeroy', showlegend=False, line=dict(color='red'), fillcolor='rgba(255, 0, 0, 0.3)'))
        elif tipo_test == "Superior (>)":
            z_fill = np.linspace(z_crit, 4, 100)
            fig_z.add_trace(go.Scatter(x=z_fill, y=norm.pdf(z_fill, 0, 1), fill='tozeroy', name='Zona Rechazo', line=dict(color='red'), fillcolor='rgba(255, 0, 0, 0.3)'))
        else: 
            z_fill = np.linspace(-4, z_crit, 100)
            fig_z.add_trace(go.Scatter(x=z_fill, y=norm.pdf(z_fill, 0, 1), fill='tozeroy', name='Zona Rechazo', line=dict(color='red'), fillcolor='rgba(255, 0, 0, 0.3)'))

        fig_z.add_trace(go.Scatter(x=[z_calc], y=[0], mode='markers+text', name='Mi Z Calc', text=[f"Z={z_calc:.2f}"], textposition="top center", marker=dict(color='blue', size=15, symbol='x')))

        fig_z.update_layout(
            title="Campana de Gauss: Zona de Aceptación vs Rechazo",
            xaxis_title="Desviaciones Estándar (Z)",
            yaxis_title="Densidad de Probabilidad",
            showlegend=True,
            template="plotly_white"
        )

        st.plotly_chart(fig_z, use_container_width=True)

        if rechazar:
            st.error(f"Se RECHAZA H₀ porque se cumple la condición: {condicion}")
        else:
            st.success(f"NO SE RECHAZA H₀ porque no se cumple la condición: {condicion}")

        if n < 30:
            st.warning("AVISO: El tamaño de la muestra es menor a 30. Se recomienda usar T-Student.")

    st.divider()
    st.header("Diagnóstico Inteligente con IA")

    GEMINI_FLASH_MODEL = "gemini-flash-latest" 
    GEMINI_GENERATE_URL = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_FLASH_MODEL}:generateContent"
    )

    def _gemini_generate_via_requests(api_key: str, user_text: str) -> str:
        key = str(api_key).strip()
        if not key:
            raise ValueError("API Key vacía.")
        
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": user_text}],
                }
            ],
        }
        
        response = requests.post(f"{GEMINI_GENERATE_URL}?key={key}", json=payload)
        response.raise_for_status()
        
        data = response.json()
        return data['candidates'][0]['content']['parts'][0]['text']

    user_api_key = st.text_input("Ingresa tu Gemini API Key 🔑", type="password", help="Obtenla en Google AI Studio")

    resumen_ia = f"""
    Resultados de la Prueba:
    - Variable analizada: {columna}
    - Tipo de prueba elegida por el usuario: {tipo_test}
    - Media muestral (x_barra): {x_barra:.4f}
    - Media hipotética (mu_0): {mu_0:.4f}
    - Tamaño de muestra (n): {n}
    - Nivel de significancia (alpha): {alpha}
    - Z calculado: {z_calc:.4f}
    - Decisión automática del sistema: {'Rechazar H0' if rechazar else 'No rechazar H0'}
    """

    st.write("### Comparación de resultados")
    decision_estudiante = st.radio("¿Cuál es TU decisión basada en los cálculos?", 
                                  ["Rechazo H0", "No rechazo H0"])

    if st.button("Consultar Veredicto de la IA 🪄"):
        if not user_api_key:
            st.error("Por favor, ingresa una API Key para continuar.")
        else:
            with st.spinner("Gemini está analizando los datos..."):
                try:
                    prompt_final = f"""
                    Actúa como un profesor estricto de Probabilidad y Estadística. 
                    
                    DATOS DEL ANÁLISIS:
                    {resumen_ia}
                    
                    DECISIÓN DEL ESTUDIANTE: 
                    "{decision_estudiante}"

                    TAREA:
                    1. Valida si la decisión es correcta basándote EXCLUSIVAMENTE en una prueba de tipo "{tipo_test}".
                    2. Ignora cualquier otro tipo de cola (si es bilateral, no menciones las unilaterales y viceversa).
                    3. Explica brevemente la relación entre el Z calculado ({z_calc:.4f}) y la zona de rechazo para este caso específico.
                    4. Sé muy conciso y directo.
                    """
                    
                    resultado_texto = _gemini_generate_via_requests(user_api_key, prompt_final)
                    
                    st.success("Análisis de la IA:")
                    st.write(resultado_texto)
                except Exception as e:
                    st.error(f"Hubo un error con la API: {e}")

    else:
        st.error("No se encontraron columnas numéricas en el archivo.")
else:
    st.info("Esperando archivo CSV para iniciar el análisis...")