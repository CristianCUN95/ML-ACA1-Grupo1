import math
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

CARPETA = Path(__file__).parent
ARCHIVO_PREDICCIONES = CARPETA / "predicciones_prueba.csv"

# Cada modelo conserva su color en todas las gráficas
COLORES = {
    "Regresión logística": "#257de0",
    "Random Forest": "#f47230",
    "Red neuronal MLP": "#00b894",
    "Al azar": "#8c8c8c",
}

NOMBRES_VARIABLES = {
    "delivery_days": "Días de entrega",
    "promised_days": "Días prometidos",
    "days_vs_promise": "Días vs. promesa",
    "approval_hours": "Horas aprobación",
    "warehouse_days": "Días en bodega",
    "transit_days": "Días en transporte",
    "n_items": "Cantidad de ítems",
    "n_vendedores": "Vendedores",
    "precio": "Precio",
    "flete": "Flete",
    "peso_g": "Peso total",
    "fotos": "Fotos del producto",
    "valor_pago": "Valor pagado",
    "cuotas": "Cuotas",
    "mismo_estado": "Mismo estado",
    "mes": "Mes de la compra",
}

MEDIOS_PAGO = {
    "credit_card": "Tarjeta de crédito",
    "debit_card": "Tarjeta débito",
    "boleto": "Boleto bancario",
    "voucher": "Cupón (voucher)",
}

st.set_page_config(page_title="Alerta de mala reseña", layout="wide")


# ---------- Carga de datos (la caché evita leer los archivos en cada clic) ----------
@st.cache_resource
def cargar_modelos():
    return joblib.load(CARPETA / "modelos.joblib")


@st.cache_data
def cargar_predicciones():
    return pd.read_csv(ARCHIVO_PREDICCIONES)


<<<<<<< HEAD
paquete = cargar_modelos()
modelos = paquete["modelos"]
umbrales = paquete["umbrales"]
metricas = paquete["metricas"]
mejor = paquete["mejor"]
nombres = list(modelos)
hay_predicciones = ARCHIVO_PREDICCIONES.exists()

# Valores que el modelo conoce para cada variable categórica
codificador = modelos[mejor].named_steps["pre"].named_transformers_["cat"].named_steps["onehotencoder"]
opciones = dict(zip(paquete["cat"], codificador.categories_))


# ---------- Funciones de apoyo ----------
def porcentaje(valor):
    return f"{valor * 100:.1f} %"


def miles(valor):
    return f"{valor:,}".replace(",", " ")


def lista(titulo, columna, defecto, formato=str):
    valores = list(opciones[columna])
    return st.selectbox(titulo, valores, index=valores.index(defecto), format_func=formato)


def contar_aciertos(real, alerta):
    """Cuenta los cuatro casos posibles al comparar la alerta con la reseña real."""
    return {
        "detectadas": int((alerta & (real == 1)).sum()),
        "falsas_alarmas": int((alerta & (real == 0)).sum()),
        "no_detectadas": int((~alerta & (real == 1)).sum()),
        "sin_alerta_ok": int((~alerta & (real == 0)).sum()),
    }


@st.cache_data
def curva_de_deteccion(datos):
    """Malas reseñas detectadas al contactar del 0 % al 100 % de los pedidos, por riesgo."""
    total_malas = datos["mala_resena"].sum()
    curva = pd.DataFrame({"contactados": range(0, 101)})
    for nombre in nombres:
        ordenados = datos.sort_values(nombre, ascending=False)["mala_resena"]
        curva[nombre] = [
            ordenados.head(round(len(datos) * p / 100)).sum() / total_malas * 100
            for p in curva["contactados"]
        ]
    curva["Al azar"] = curva["contactados"]
    return curva


# ---------- Encabezado ----------
st.title("Alerta temprana de mala reseña")
st.write(
    "Estima si un pedido de Olist que ya se entregó recibirá una reseña de 1 o 2 estrellas, "
    "para contactar al cliente antes de que la escriba."
)

pestana_pedido, pestana_comparar, pestana_modelo = st.tabs(
    ["Evaluar un pedido", "Comparar los modelos", "Analizar un modelo"]
)


# ---------- Pestaña 1: evaluar un pedido ----------
with pestana_pedido:
    st.write("Cambie los datos del pedido. El resultado se actualiza al instante.")
    zona_datos, zona_resultado = st.columns([3, 2], gap="large")

    with zona_datos:
        c1, c2, c3 = st.columns(3)
        with c1:
            st.subheader("Entrega")
            horas = st.number_input("Horas para aprobar el pago", 0.0, 320.0, 1.0)
            bodega = st.number_input("Días en bodega", 0, 54, 2)
            transito = st.number_input("Días en transporte", 0, 46, 7)
            prometidos = st.number_input("Días prometidos al cliente", 2, 155, 23)
            mes = st.slider("Mes de la compra", 1, 12, 6)
        with c2:
            st.subheader("Pedido")
            n_items = st.number_input("Cantidad de ítems", 1, 20, 1)
            n_vendedores = st.number_input("Cantidad de vendedores", 1, 5, 1)
            precio = st.number_input("Precio de los productos (R$)", 0.0, 13500.0, 90.0)
            flete = st.number_input("Flete (R$)", 0.0, 1800.0, 17.0)
            peso = st.number_input("Peso total (g)", 0, 185000, 750)
            fotos = st.number_input("Fotos del producto", 1, 20, 1)
        with c3:
            st.subheader("Cliente y pago")
            estado_cliente = lista("Estado del cliente", "customer_state", "SP")
            estado_vendedor = lista("Estado del vendedor", "seller_state", "SP")
            categoria = lista(
                "Categoría", "product_category_name", "cama_mesa_banho",
                lambda c: c.replace("_", " ").capitalize(),
            )
            medio_pago = lista(
                "Medio de pago", "payment_type", "credit_card", lambda m: MEDIOS_PAGO.get(m, m)
            )
            cuotas = st.number_input("Cuotas", 1, 24, 1)

    # Aproximación: aprobación + bodega + transporte, redondeado al día siguiente
    dias_entrega = math.ceil(horas / 24 + bodega + transito)
    dias_vs_promesa = dias_entrega - prometidos

    pedido = pd.DataFrame([{
        "delivery_days": dias_entrega,
        "promised_days": prometidos,
        "days_vs_promise": dias_vs_promesa,
        "approval_hours": horas,
        "warehouse_days": bodega,
        "transit_days": transito,
        "n_items": n_items,
        "n_vendedores": n_vendedores,
        "precio": precio,
        "flete": flete,
        "peso_g": peso,
        "fotos": fotos,
        "valor_pago": precio + flete,
        "cuotas": cuotas,
        "mismo_estado": int(estado_cliente == estado_vendedor),
        "mes": mes,
        "customer_state": estado_cliente,
        "seller_state": estado_vendedor,
        "product_category_name": categoria,
        "payment_type": medio_pago,
    }])[paquete["num"] + paquete["cat"]]

    # Los tres modelos evalúan el mismo pedido
    puntajes = {n: modelos[n].predict_proba(pedido)[0, 1] for n in nombres}
    alertas = {n: puntajes[n] >= umbrales[n] for n in nombres}

    with zona_resultado:
        st.subheader("Resultado")
        elegido = st.selectbox(
            "Modelo", nombres, index=nombres.index(mejor), key="modelo_pedido",
            format_func=lambda n: f"{n} (recomendado)" if n == mejor else n,
        )
        if alertas[elegido]:
            st.error("**Riesgo alto.** Conviene contactar al cliente.")
        else:
            st.success("**Riesgo bajo.** No requiere contacto.")

        m1, m2 = st.columns(2)
        m1.metric("Puntaje de riesgo", f"{puntajes[elegido]:.2f}")
        m2.metric("Alerta desde", f"{umbrales[elegido]:.2f}")

        if dias_vs_promesa > 0:
            st.write(f"Entrega: {dias_entrega} días, {dias_vs_promesa} después de lo prometido.")
        else:
            st.write(f"Entrega: {dias_entrega} días, {-dias_vs_promesa} antes de lo prometido.")
        if dias_vs_promesa > 8:
            st.warning(
                "Los modelos no se entrenaron con retrasos de más de 8 días. "
                "Este resultado es poco confiable."
            )

        st.write(f"**Alertan {sum(alertas.values())} de los 3 modelos**")
        st.dataframe(
            pd.DataFrame({
                "Modelo": nombres,
                "Puntaje": [puntajes[n] for n in nombres],
                "Alerta desde": [umbrales[n] for n in nombres],
                "Resultado": ["Riesgo alto" if alertas[n] else "Riesgo bajo" for n in nombres],
            }),
            hide_index=True,
            column_config={
                "Puntaje": st.column_config.NumberColumn(format="%.2f"),
                "Alerta desde": st.column_config.NumberColumn(format="%.2f"),
            },
        )
        st.caption(
            "Cada modelo tiene su propia escala, así que compare el resultado y no el puntaje. "
            "El puntaje ordena los pedidos por riesgo; no es una probabilidad."
        )


# ---------- Pestaña 2: comparar los modelos ----------
with pestana_comparar:
    st.subheader("Métricas en los datos de prueba")
    st.write(f"Modelo recomendado: **{mejor}**, por tener el mejor PR AUC en validación.")

    st.dataframe(
        metricas[["PR_AUC", "ROC_AUC", "precision", "recall", "F1"]],
        column_config={
            "modelo": "Modelo",
            "PR_AUC": st.column_config.NumberColumn(
                "PR AUC", format="%.3f", help="Calidad del orden por riesgo cuando hay pocas malas reseñas."),
            "ROC_AUC": st.column_config.NumberColumn(
                "ROC AUC", format="%.3f", help="0.5 equivale al azar y 1 es perfecto."),
            "precision": st.column_config.NumberColumn(
                "Precisión", format="%.3f", help="De cada 100 alertas, cuántas eran malas reseñas (en proporción)."),
            "recall": st.column_config.NumberColumn(
                "Recall", format="%.3f", help="De todas las malas reseñas, qué proporción se detectó."),
            "F1": st.column_config.NumberColumn(
                "F1", format="%.3f", help="Equilibrio entre precisión y recall."),
        },
    )

    por_metrica = metricas[["PR_AUC", "precision", "recall", "F1"]].T
    por_metrica.index = ["PR AUC", "Precisión", "Recall", "F1"]
    st.bar_chart(
        por_metrica[nombres], horizontal=True, stack=False, height=400, sort=False,
        color=[COLORES[n] for n in nombres], x_label="", y_label="Valor en prueba",
    )
    diferencia = metricas["PR_AUC"].max() - metricas["PR_AUC"].min()
    st.write(f"Entre el PR AUC más alto y el más bajo hay {diferencia:.3f} de diferencia.")

    if hay_predicciones:
        datos = cargar_predicciones()
        total = len(datos)
        malas = int(datos["mala_resena"].sum())

        st.subheader("¿Cuántas malas reseñas detecta cada modelo?")
        st.write(
            f"De los {miles(total)} pedidos de prueba, {miles(malas)} "
            f"({porcentaje(malas / total)}) recibieron una mala reseña. "
            f"Un modelo al azar tendría un PR AUC cercano a {malas / total:.3f}."
        )
        capacidad = st.slider("Porcentaje de pedidos que el equipo puede contactar", 1, 50, 10, format="%d %%")

        contactados = round(total * capacidad / 100)
        filas = []
        for nombre in nombres:
            detectadas = int(datos.sort_values(nombre, ascending=False)["mala_resena"].head(contactados).sum())
            filas.append({
                "Modelo": nombre,
                "Malas reseñas detectadas": detectadas,
                "Del total de malas reseñas": porcentaje(detectadas / malas),
                "Aciertos por cada 100 contactos": round(detectadas / contactados * 100, 1),
            })
        st.dataframe(pd.DataFrame(filas), hide_index=True)
        st.write(
            f"Contactando {miles(contactados)} pedidos al azar se encontrarían cerca de "
            f"{miles(round(malas * capacidad / 100))} malas reseñas."
        )

        columnas = nombres + ["Al azar"]
        st.line_chart(
            curva_de_deteccion(datos), x="contactados", y=columnas, height=360,
            color=[COLORES[c] for c in columnas],
            x_label="Pedidos contactados, del más al menos riesgoso (%)",
            y_label="Malas reseñas detectadas (%)",
        )
        st.caption("Mientras más se separa una línea de la línea gris, más aporta el modelo frente al azar.")


# ---------- Pestaña 3: analizar un modelo ----------
with pestana_modelo:
    nombre = st.selectbox("Modelo", nombres, index=nombres.index(mejor), key="modelo_analisis")

    if hay_predicciones:
        datos = cargar_predicciones()
        st.subheader("Efecto del umbral")
        st.write("Un umbral bajo genera más alertas y detecta más casos, pero con más falsas alarmas.")
        umbral = st.slider(
            "Umbral de alerta", 0.0, 1.0, float(umbrales[nombre]), 0.001,
            format="%.3f", key=f"umbral_{nombre}",
        )

        casos = contar_aciertos(datos["mala_resena"], datos[nombre] >= umbral)
        n_alertas = casos["detectadas"] + casos["falsas_alarmas"]
        n_malas = casos["detectadas"] + casos["no_detectadas"]

        k1, k2, k3 = st.columns(3)
        k1.metric("Alertas generadas", miles(n_alertas))
        k2.metric("Precisión", porcentaje(casos["detectadas"] / n_alertas) if n_alertas else "Sin alertas")
        k3.metric("Recall", porcentaje(casos["detectadas"] / n_malas))

        st.write("**Matriz de confusión**")
        st.table(pd.DataFrame(
            {
                "Con alerta": [
                    f"{miles(casos['detectadas'])} detectadas",
                    f"{miles(casos['falsas_alarmas'])} falsas alarmas",
                ],
                "Sin alerta": [
                    f"{miles(casos['no_detectadas'])} no detectadas",
                    f"{miles(casos['sin_alerta_ok'])} correctas",
                ],
            },
            index=["Mala reseña", "Reseña de 3 a 5 estrellas"],
        ))
        st.caption(
            f"El umbral del modelo es {umbrales[nombre]:.3f} y se eligió con los datos de validación. "
            "Moverlo aquí sirve para explorar, no cambia el modelo."
        )
    else:
        st.info("Falta el archivo predicciones_prueba.csv para analizar el umbral y las detecciones.")

    st.subheader("Variables que más pesan")
    clasificador = modelos[nombre].named_steps["clf"]
    n_numericas = len(paquete["num"])  # las numéricas van primero en el preprocesamiento
    if hasattr(clasificador, "feature_importances_"):
        pesos = clasificador.feature_importances_[:n_numericas]
        nota = "Importancia de cada variable numérica en las divisiones de los árboles."
    elif hasattr(clasificador, "coef_"):
        pesos = abs(clasificador.coef_[0][:n_numericas])
        nota = (
            "Tamaño del coeficiente, sin signo. Los tiempos de entrega están relacionados entre sí "
            "y se reparten el peso, por eso conviene leerlos en conjunto."
        )
    else:
        pesos = None

    if pesos is None:
        st.write("La red neuronal combina las variables en capas ocultas y no entrega un peso directo por variable.")
    else:
        importancia = pd.DataFrame({
            "Variable": [NOMBRES_VARIABLES[v] for v in paquete["num"]],
            "Peso": pesos,
        }).nlargest(10, "Peso")
        st.bar_chart(
            importancia, x="Variable", y="Peso", horizontal=True, sort="-Peso",
            color=COLORES[nombre], height=360, x_label="", y_label="Peso",
        )
        st.caption(nota)
=======
st.subheader("Comparación de modelos (datos de prueba)")
tabla = paquete["metricas"][["PR_AUC", "ROC_AUC", "precision", "recall", "F1"]]
st.dataframe(tabla.round(3))
ax = tabla[["precision", "recall", "F1"]].plot.bar(rot=0, figsize=(9, 3.5))
ax.set_ylim(0, 0.35)
ax.set_xlabel("")
st.pyplot(ax.figure)
>>>>>>> c5196e67becc6aa3c6eac5c2fcfa60d9f7189f63
