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
    df = pd.read_csv(archivo_cargado, thousands=',')

    for col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='ignore')

    columnas_numericas = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if columnas_numericas:
        columna = st.selectbox("Selecciona la variable cuantitativa:", columnas_numericas)
        
        datos = pd.to_numeric(df[columna], errors='coerce').dropna()
        
        st.divider()
        
        st.subheader("1. Planteamiento de Hipótesis")
        
        media_real = float(datos.mean())
        mu_0 = st.number_input("Valor de la Hipótesis Nula (μ₀):", 
                               value=media_real, 
                               format="%.4f") 
        
        tipo_test = st.radio("Selecciona la Hipótesis Alternativa (H1):", 
                             ["Bilateral (≠)", "Superior (>)", "Inferior (<)"])
        
        st.latex(rf"H_0: \mu = {mu_0:.4f}")
        if tipo_test == "Bilateral (≠)":
            st.latex(rf"H_1: \mu \neq {mu_0:.4f}")
        elif tipo_test == "Superior (>)":
            st.latex(rf"H_1: \mu > {mu_0:.4f}")
        else:
            st.latex(rf"H_1: \mu < {mu_0:.4f}")

        alpha = st.select_slider("Nivel de significancia (α):", options=[0.01, 0.05, 0.10], value=0.05)
        
        n = len(datos)
        x_barra = datos.mean()
        sigma = datos.std()
        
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