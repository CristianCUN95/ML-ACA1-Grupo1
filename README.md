# ML-ACA1-Grupo1
# **Machine Learning**
---
# **Proyecto ACA1**
## **Analítica Exploratoria de Datos con Python**
## Aplicación de Machine Learning con Python
---

### **Grupo 1**

**KAREN JIMENA RODRÍGUEZ OROZCO**- 1001185803

**NILSAN MARIA ROJAS CUBI**- 52973155

**CRISTIAN DARIO PINEDA RODRIGUEZ**- 1014266731

**OSCAR DAVID CRUZ BUSTOS**- 1024530013

---
# Contexto y el objetivo del análisis
---

## Brazilian E-Commerce Public Dataset by Olist

Este es un conjunto de datos público brasileño de pedidos realizados en la tienda Olist. El conjunto de datos contiene información sobre 100.000 pedidos realizados entre 2016 y 2018 en varios mercados de Brasil. Sus características permiten visualizar un pedido desde múltiples dimensiones: desde el estado del pedido, precio, rendimiento de pago y de transporte hasta la ubicación del cliente, atributos del producto y, finalmente, las opiniones escritas por los clientes. También publicamos un conjunto de datos de geolocalización que relaciona los códigos postales brasileños con coordenadas lat/LNG.

Se trata de datos comerciales reales, han sido anonimizados, y las referencias a las empresas y socios en el texto de la reseña han sido sustituidas por los nombres de las grandes casas de Juego de Tronos. Este archivo se encuentra en formato CSV separado por comas y sera procesado usando las librerias de Pandas con Python.

## Objetivos

1.  Analizar los tiempos de entrega, experiencia y productos.
2.  Entender cual es la composición y la estructura de los datos.
3.  Unificar las tablas de: Ordenes, clientes y productos vendidos.
3.  Entender las carecteristicas de la operación.
4.  Buscar relaciones revantes entre los datos disponibles.
5.  Aplicar tres modelos de Machine Learnig.

## Datos procesados

Los archivos de `data/processed/` se guardan en CSV para poder abrirlos en Excel. El CSV no guarda los tipos de dato, así que al cargarlo se recuperan así:

```python
fechas = ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
          "order_delivered_customer_date", "order_estimated_delivery_date"]
orders_fe = pd.read_csv("data/processed/orders_fe.csv", parse_dates=fechas, dtype={"order_status": "category"})
```

Los archivos con fechas que crean los notebooks 02 y 04 se guardan con `date_format="%Y-%m-%d %H:%M:%S"`, para que todas las fechas queden con el mismo formato:

| Archivo | Lo crea | Lo usa |
|---------|---------|--------|
| `orders_fe.csv` | 01 | 02 |
| `orders_customers_reviews.csv` | 02 | 04 |
| `order_products_sellers.csv` | 03 | 04 |
| `master_table.csv` | 04 | 05 |
| `dataset_modelo.csv` | 04 | 06 |
