import joblib
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Alerta de mala reseña", layout="wide")
paquete = st.cache_resource(joblib.load)("modelos.joblib")
pre = paquete["modelos"][paquete["mejor"]].named_steps["pre"]
opciones = dict(zip(paquete["cat"], pre.named_transformers_["cat"].named_steps["onehotencoder"].categories_))

st.title("Alerta temprana de mala reseña (Olist)")
st.write("Estima si un pedido ya entregado recibirá 1 o 2 estrellas.")
nombres = list(paquete["modelos"])
nombre = st.selectbox("Modelo", nombres, index=nombres.index(paquete["mejor"]))

def lista(titulo, col, defecto):
    valores = list(opciones[col])
    return st.selectbox(titulo, valores, index=valores.index(defecto) if defecto in valores else 0)

c1, c2, c3 = st.columns(3)
with c1:
    st.subheader("Entrega")
    horas = st.number_input("Horas para aprobar el pago", 0.0, 500.0, 1.0)
    bodega = st.number_input("Días en bodega", 0, 100, 2)
    transito = st.number_input("Días en transporte", 0, 150, 7)
    prometidos = st.number_input("Días prometidos al cliente", 1, 150, 23)
    mes = st.slider("Mes de la compra", 1, 12, 6)
with c2:
    st.subheader("Pedido")
    n_items = st.number_input("Cantidad de ítems", 1, 25, 1)
    n_vend = st.number_input("Cantidad de vendedores", 1, 5, 1)
    precio = st.number_input("Precio de los productos (R$)", 0.0, 20000.0, 90.0)
    flete = st.number_input("Flete (R$)", 0.0, 2000.0, 17.0)
    peso = st.number_input("Peso total (g)", 0, 200000, 750)
    fotos = st.number_input("Fotos del producto", 1, 20, 1)
with c3:
    st.subheader("Cliente y pago")
    estado_c = lista("Estado del cliente", "customer_state", "SP")
    estado_v = lista("Estado del vendedor", "seller_state", "SP")
    categoria = lista("Categoría", "product_category_name", "cama_mesa_banho")
    tipo = lista("Medio de pago", "payment_type", "credit_card")
    cuotas = st.number_input("Cuotas", 1, 24, 1)

# Aproximación: la entrega total es aprobación + bodega + transporte
entrega = int(horas / 24 + bodega + transito)
fila = pd.DataFrame([{
    "delivery_days": entrega, "promised_days": prometidos, "days_vs_promise": entrega - prometidos,
    "approval_hours": horas, "warehouse_days": bodega, "transit_days": transito,
    "n_items": n_items, "n_vendedores": n_vend, "precio": precio, "flete": flete, "peso_g": peso,
    "fotos": fotos, "valor_pago": precio + flete, "cuotas": cuotas,
    "mismo_estado": int(estado_c == estado_v), "mes": mes,
    "customer_state": estado_c, "seller_state": estado_v,
    "product_category_name": categoria, "payment_type": tipo,
}])[paquete["num"] + paquete["cat"]]

puntaje = paquete["modelos"][nombre].predict_proba(fila)[0, 1]
umbral = paquete["umbrales"][nombre]
st.divider()
st.metric("Puntaje de riesgo (0 a 1)", f"{puntaje:.2f}", help=f"Umbral de alerta: {umbral:.2f}")
if puntaje >= umbral:
    st.error("Riesgo alto: conviene contactar al cliente.")
else:
    st.success("Riesgo bajo.")
st.caption("El puntaje sirve para ordenar pedidos por riesgo; no es una probabilidad calibrada.")

st.subheader("Comparación de modelos (datos de prueba)")
tabla = paquete["metricas"][["PR_AUC", "ROC_AUC", "precision", "recall", "F1"]]
st.dataframe(tabla.round(3))
ax = tabla[["precision", "recall", "F1"]].plot.bar(rot=0, figsize=(9, 3.5))
ax.set_ylim(0, 0.35)
ax.set_xlabel("")
st.pyplot(ax.figure)
