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