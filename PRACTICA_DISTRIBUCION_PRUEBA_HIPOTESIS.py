<<<<<<< HEAD
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Analizador Estadístico General", page_icon="📊")

st.title("Analizador Estadístico de Datos")
st.write("Sube tu archivo CSV para realizar una Prueba Z y analizar la distribución.")

archivo_cargado = st.file_uploader("Selecciona tu archivo CSV (ej. Sanrio o cualquier otro)", type="csv")

if archivo_cargado is not None:
    df = pd.read_csv(archivo_cargado)
    
    st.success("Archivo cargado correctamente")
    
    st.subheader("Configuración del Análisis")
    columnas_numericas = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if len(columnas_numericas) > 0:
        columna_objetivo = st.selectbox("Selecciona la columna numérica a analizar:", columnas_numericas)
        
        datos_limpios = pd.to_numeric(df[columna_objetivo], errors='coerce').dropna()
        datos_omitidos = len(df[columna_objetivo]) - len(datos_limpios)
        
        if datos_omitidos > 0:
            st.warning(f"Se omitieron {datos_omitidos} filas con errores o valores vacíos.")

        st.subheader("Resumen Estadístico")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Media (Promedio)", f"{datos_limpios.mean():.2f}")
        with col2:
            st.metric("Muestra (n)", len(datos_limpios))
        with col3:
            st.metric("Desv. Estándar", f"{datos_limpios.std():.2f}")

        if len(datos_limpios) < 30:
            st.error("Tamaño de muestra insuficiente para Prueba Z (n < 30). Se recomienda usar Prueba T.")
        else:
            st.success("Tamaño de muestra adecuado para Prueba Z (n >= 30).")
            
    else:
        st.error("El archivo no contiene columnas numéricas para analizar.")

else:
    st.info("💡 Sube un archivo CSV para comenzar el análisis.")
=======
import streamlit as st
import pandas as pd
import numpy as np
from scipy import stats

st.set_page_config(page_title="Sanrio Stats Pro", page_icon="🎀")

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
    df = pd.read_csv(archivo_cargado)
    columnas_numericas = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if columnas_numericas:
        columna = st.selectbox("Selecciona la variable cuantitativa:", columnas_numericas)
        
        datos = pd.to_numeric(df[columna], errors='coerce').dropna()
        
        st.divider()
        
        st.subheader("1. Planteamiento de Hipótesis")
        mu_0 = st.number_input("Valor de la Hipótesis Nula (μ₀):", value=float(round(datos.mean())))
        tipo_test = st.radio("Selecciona la Hipótesis Alternativa (H1):", 
                             ["Bilateral (≠)", "Superior (>)", "Inferior (<)"])
        
        st.latex(rf"H_0: \mu = {mu_0}")
        if tipo_test == "Bilateral (≠)":
            st.latex(rf"H_1: \mu \neq {mu_0}")
        elif tipo_test == "Superior (>)":
            st.latex(rf"H_1: \mu > {mu_0}")
        else:
            st.latex(rf"H_1: \mu < {mu_0}")

        alpha = st.select_slider("Nivel de significancia (α):", options=[0.01, 0.05, 0.10], value=0.05)
        n = len(datos)
        x_barra = datos.mean()
        sigma = datos.std()

        st.subheader("2. Hallar Z Crítica")
        z_crit = obtener_z_critica(1 - alpha, tipo_test)
        st.info(f"Valor crítico Z según tabla: {z_crit:.4f}")

        st.subheader("3. Hallar Z Calculada")
        error_est = sigma / np.sqrt(n)
        z_calc = (x_barra - mu_0) / error_est
        st.latex(rf"Z_{{calc}} = \frac{{{x_barra:.2f} - {mu_0}}}{{{sigma:.2f} / \sqrt{{{n}}}}} = {z_calc:.4f}")

        st.subheader("4. Comparación y Decisión")
        
        rechazar = False
        if tipo_test == "Bilateral (≠)":
            rechazar = abs(z_calc) > abs(z_crit)
            condicion = f"|{z_calc:.4f}| > {abs(z_crit):.4f}"
        elif tipo_test == "Superior (>)":
            rechazar = z_calc > z_crit
            condicion = f"{z_calc:.4f} > {z_crit:.4f}"
        else:
            rechazar = z_calc < z_crit
            condicion = f"{z_calc:.4f} < {z_crit:.4f}"

        if rechazar:
            st.error(f"Se RECHAZA H₀ porque se cumple la condición: {condicion}")
        else:
            st.success(f"NO SE RECHAZA H₀ porque no se cumple la condición: {condicion}")

        if n < 30:
            st.warning("AVISO: El tamaño de la muestra es menor a 30. Se recomienda usar T-Student.")

    else:
        st.error("No se encontraron columnas numéricas en el archivo.")
else:
    st.info("Esperando archivo CSV para iniciar el análisis...")
>>>>>>> principal
