import streamlit as st
import urllib.parse
import database as db
from pdf_generator import generar_pdf_cotizacion

# Inicializar Base de Datos al arrancar la app
db.init_db()

st.set_page_config(
    page_title="Cotizador Express GAM",
    page_icon="📄",
    layout="centered"
)

st.title("📄 Cotizador Express")
st.caption("Genera cotizaciones profesionales en segundos desde tu celular.")

# Usamos 'lista_items' para evitar conflictos de nombres
if "lista_items" not in st.session_state:
    st.session_state.lista_items = []

# Tabs principales
tab1, tab2 = st.tabs(["📝 Nueva Cotización", "📜 Historial"])

with tab1:
    # Captura de datos del cliente
    st.subheader("Datos del Cliente")
    cliente = st.text_input("Nombre del Cliente *", placeholder="Ej. Abarrotes La Unión")
    telefono = st.text_input("WhatsApp del Cliente (10 dígitos)", placeholder="5512345678")

    st.divider()
    st.subheader("Agregar Conceptos")

    # Formulario dinámico para partidas
    with st.form("form_item", clear_on_submit=True):
        desc = st.text_input("Descripción del producto/servicio")
        col1, col2 = st.columns(2)
        cant = col1.number_input("Cantidad", min_value=1, value=1, step=1)
        precio = col2.number_input("Precio Unitario ($)", min_value=0.0, value=100.0, step=10.0)
        
        submitted = st.form_submit_button("➕ Agregar a la Cotización", use_container_width=True)
        if submitted:
            if desc.strip():
                st.session_state.lista_items.append({
                    "descripcion": desc.strip(),
                    "cantidad": cant,
                    "precio": precio
                })
                if 'ultimo_folio' in st.session_state:
                    del st.session_state['ultimo_folio']
                st.rerun()
            else:
                st.warning("Escribe una descripción para el producto.")

    # Desglose de productos agregados
    total = 0.0
    if st.session_state.lista_items:
        st.write("### Desglose:")
        for idx, item in enumerate(st.session_state.lista_items):
            subt = item['cantidad'] * item['precio']
            total += subt
            st.text(f"• {item['cantidad']}x {item['descripcion']} - ${subt:,.2f}")
        
        st.markdown(f"### **Total: ${total:,.2f} MXN**")
        
        if st.button("🗑️ Limpiar Todo", use_container_width=True):
            st.session_state.lista_items = []
            if 'ultimo_folio' in st.session_state:
                del st.session_state['ultimo_folio']
            st.rerun()

    # Generación, Guardado y Envío
    st.divider()
    if st.session_state.lista_items and cliente.strip():
        if st.button("💾 Guardar y Generar Cotización", type="primary", use_container_width=True):
            folio = db.obtener_siguiente_folio()
            db.guardar_cotizacion(folio, cliente.strip(), telefono.strip(), st.session_state.lista_items, total)
            st.session_state['ultimo_folio'] = folio
            st.success(f"Cotización {folio} guardada con éxito.")

        if 'ultimo_folio' in st.session_state:
            folio_actual = st.session_state['ultimo_folio']
            pdf_bytes = generar_pdf_cotizacion(folio_actual, cliente.strip(), telefono.strip(), st.session_state.lista_items, total)
            
            st.download_button(
                label="📥 Descargar Cotización (PDF)",
                data=pdf_bytes,
                file_name=f"{folio_actual}_{cliente.strip()}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
            
            if telefono.strip():
                mensaje_wa = f"Hola {cliente.strip()}, te comparto el resumen de tu cotización {folio_actual} por un total de ${total:,.2f} MXN."
                url_wa = f"https://wa.me/52{telefono.strip()}?text={urllib.parse.quote(mensaje_wa)}"
                st.link_button("💬 Enviar Resumen por WhatsApp", url_wa, use_container_width=True)

with tab2:
    st.subheader("Historial de Cotizaciones Emitidas")
    historial = db.obtener_historial()
    if historial:
        for reg in historial:
            st.write(f"**Folio:** {reg[0]} | **Fecha:** {reg[1]}")
            st.write(f"**Cliente:** {reg[2]} | **Total:** ${reg[3]:,.2f}")
            st.divider()
    else:
        st.info("No hay cotizaciones registradas aún.")