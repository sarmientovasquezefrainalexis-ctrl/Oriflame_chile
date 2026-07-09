import streamlit as st
import pandas as pd
from io import BytesIO
import os

# Configuración de la página
st.set_page_config(page_title="Gestor Oriflame Chile", page_icon="🛍️", layout="wide")

# Función inteligente para conectar y cargar imágenes de tu carpeta local
def cargar_imagen_local(nombre_archivo):
    ruta_completa = os.path.join("imagenes", nombre_archivo)
    if os.path.exists(ruta_completa):
        return ruta_completa
    # Cuadro gris seguro si la imagen no existe en la carpeta
    return "data:image/svg+xml;utf8,<svg xmlns='http://w3.org' width='400' height='300' viewBox='0 0 400 300'><rect width='100%' height='100%' fill='%23eeeeee'/><text x='50%' y='50%' font-family='sans-serif' font-size='16' fill='%23888888' text-anchor='middle'>Imagen de Catálogo</text></svg>"

# BASE DE DATOS MAESTRA CHILE CON PRECIOS REALES Y RUTAS CORREGIDAS
PRODUCTOS_MAESTROS = {
    "30123": {
        "nombre": "Crema de Día NovAge Ultimate Lift",
        "resena": "Crema reafirmante de alto rendimiento con tecnología AspartoLift. Restaura la elasticidad de la piel de forma prolongada.",
        "precio_comercio": 45990,
        "imagen": cargar_imagen_local("crema.jpg")  # Conectado a tu carpeta local
    },
    "31542": {
        "nombre": "Máscara de Pestañas Giordani Gold",
        "resena": "Máscara alargadora premium enriquecida con microfibras que extienden las pestañas visiblemente dando volumen.",
        "precio_comercio": 14990,
        "imagen": cargar_imagen_local("rimel.jpg")   # Conectado a tu carpeta local
    },
    "32630": {
        "nombre": "Fragancia Eclat Homme Eau de Toilette",
        "resena": "Una fragancia sofisticada con notas de cedrat y cuero. Elegancia francesa clásica diseñada para el hombre moderno.",
        "precio_comercio": 32990,
        "imagen": cargar_imagen_local("perfume.jpg") # Conectado a tu carpeta local
    }
}

# Inicializar el inventario en la memoria de la sesión si no existe
if "inventario" not in st.session_state:
    datos_iniciales = []
    for cod, p in PRODUCTOS_MAESTROS.items():
        datos_iniciales.append({
            "Código": cod,
            "Producto": p["nombre"],
            "Precio Comercio (CLP)": p["precio_comercio"],
            "Precio Socio (CLP)": int(p["precio_comercio"] * 0.70),
            "Cantidad en Stock": 0
        })
    st.session_state.inventario = pd.DataFrame(datos_iniciales)

# Encabezado de la aplicación
st.title("🌿 Sistema de Gestión Oriflame - Chile")
st.markdown("---")

# Crear pestañas para navegar
tab1, tab2 = st.tabs(["🛍️ Catálogo Público", "📊 Control de Inventario"])

# ==================== PESTAÑA 1: CATÁLOGO ====================
with tab1:
    buscador = st.text_input("🔍 Buscar producto en Chile por nombre o código:", "", key="search_cat")
    
    productos_filtrados = [
        {"id": cod, **p} for cod, p in PRODUCTOS_MAESTROS.items()
        if buscador.lower() in p["nombre"].lower() or buscador in cod
    ]

    if productos_filtrados:
        for producto in productos_filtrados:
            with st.container(border=True):
                col_img, col_txt, col_prc = st.columns([1, 2, 1])
                
                with col_img:
                    st.image(producto["imagen"], use_container_width=True)
                        
                with col_txt:
                    st.caption(f"**Código de Barra / Catálogo:** {producto['id']}")
                    st.subheader(producto["nombre"])
                    st.write(producto["resena"])
                    
                with col_prc:
                    p_comercio = producto["precio_comercio"]
                    p_socio = int(p_comercio * 0.70)
                    st.metric(label="Precio Socio", value=f"${p_socio:,.0f}".replace(",", "."))
                    st.metric(label="Precio Comercio", value=f"${p_comercio:,.0f}".replace(",", "."))
    else:
        st.warning("No se encontraron productos en el catálogo.")

# ==================== PESTAÑA 2: INVENTARIO ====================
with tab2:
    st.subheader("📝 Modificar Cantidades disponibles")
    st.info("💡 Haz doble clic sobre cualquier casilla de la columna **'Cantidad en Stock'** para cambiar tus existencias actuales.")

    with st.expander("➕ Registrar nuevo producto en stock"):
        if "input_nom" not in st.session_state: st.session_state.input_nom = ""
        if "input_precio" not in st.session_state: st.session_state.input_precio = 0

        col_add1, col_add2, col_add3 = st.columns(3)
        
        with col_add1:
            nuevo_cod = st.text_input("Código o Barra del Producto:")
            if st.button("🔍 Autocompletar"):
                if nuevo_cod in PRODUCTOS_MAESTROS:
                    st.session_state.input_nom = PRODUCTOS_MAESTROS[nuevo_cod]["nombre"]
                    st.session_state.input_precio = PRODUCTOS_MAESTROS[nuevo_cod]["precio_comercio"]
                    st.toast("¡Datos encontrados y cargados!")
                    st.rerun()
                else:
                    st.error("Código no registrado en el catálogo maestro.")

        with col_add2:
            nuevo_nom = st.text_input("Nombre del Producto:", value=st.session_state.input_nom)
        with col_add3:
            nuevo_precio = st.number_input("Precio Comercio (CLP):", min_value=0, value=st.session_state.input_precio, step=500)
            
        if st.button("Añadir Definitivo al Inventario"):
            if nuevo_cod and nuevo_nom:
                if nuevo_cod in st.session_state.inventario["Código"].values:
                    st.error("Este código de producto ya está en tu lista.")
                else:
                    nueva_fila = {
                        "Código": nuevo_cod,
                        "Producto": nuevo_nom,
                        "Precio Comercio (CLP)": nuevo_precio,
                        "Precio Socio (CLP)": int(nuevo_precio * 0.70),
                        "Cantidad en Stock": 1
                    }
                    st.session_state.inventario = pd.concat([st.session_state.inventario, pd.DataFrame([nueva_fila])], ignore_index=True)
                    st.success("¡Producto agregado al inventario!")
                    st.session_state.input_nom = ""
                    st.session_state.input_precio = 0
                    st.rerun()
            else:
                st.warning("Por favor ingresa al menos el Código y el Nombre.")

    df_editado = st.data_editor(
        st.session_state.inventario,
        disabled=["Código", "Producto", "Precio Comercio (CLP)", "Precio Socio (CLP)"],
        hide_index=True,
        use_container_width=True
    )
    st.session_state.inventario = df_editado

    st.markdown("---")
    st.subheader("📥 Descargar reporte en Excel")

    def convertir_a_excel(df):
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Inventario Oriflame Chile')
        return output.getvalue()

    excel_data = convertir_a_excel(st.session_state.inventario)

    st.download_button(
        label="📥 Descargar archivo Excel (.xlsx)",
        data=excel_data,
        file_name="inventario_oriflame_chile.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )




