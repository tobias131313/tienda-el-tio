# Súper El Tío a Domicilio

Tienda de pedidos online del Súper El Tío (Moreno). El cliente arma el carrito y el pedido se envía por WhatsApp al 11 2865-6389.

- `index.html`: la tienda. Las páginas de prueba y diseños anteriores (`ios.html`, `tienda-vieja.html`, `verde.html`, etc.) ahora solo redirigen a la tienda; las versiones viejas quedan en el historial de git.
- Link de prueba para amigos: agregar `?prueba` a la dirección; el pedido de WhatsApp llega marcado como PEDIDO DE PRUEBA.
- `productos.json`: productos y precios. Formato `{"r": [rubros], "p": [[EAN, nombre, índice de rubro, precio final con IVA]]}`.

Reglas del pedido (en `index.html`): mínimo $35.000, envío $5.000, envío gratis desde $50.000.

Para actualizar precios se regenera `productos.json` desde la última lista de precios del súper.

## Ofertas y días sin reparto

`ofertas.json` es `{"EAN": precio}`. Si el precio es menor al de `productos.json`, es el precio de oferta; si es mayor, es el precio anterior que se muestra tachado (el actual ya es el rebajado). Los días sin reparto están en `CERRADO` dentro de `fillTurnos` (`index.html`).

`promos.json` son las promos por cantidad (ej. 3 x $2.500 mezclando sabores): `[{"n": nombre, "e": [EAN], "c": cantidad, "p": precio}]`. Sale de los combos activos de Vendita con `herramientas/promos_desde_vendita.py`; el carrito descuenta la diferencia igual que la caja.

## Fotos

1. Fotos guardadas: archivo `fotos/<EAN>.jpg` y el EAN agregado a la lista `"f"` de `productos.json`. Tienen prioridad.
   La mayoría salen de las tiendas online de Carrefour, Jumbo y Día buscando por código de barras. Los links quedan en `herramientas/fotos_urls.json` y el workflow "Bajar fotos" (`herramientas/bajar_fotos.py`) las baja cuando ese archivo cambia: cuadradas de 400 px, fondo blanco, sin la franja de color de e-commerce y salteando los carteles de "imagen no disponible". Nunca pisa una foto que ya está.
   Para lo que no está en esas tres tiendas, `herramientas/maxi_listar.py` lista el catálogo de Maxiconsumo (nombre y foto). Maxiconsumo no publica códigos de barras, así que esas fotos se emparejan por nombre y tamaño y se revisan a ojo antes de cargarlas.
2. Si no hay foto propia, la página busca la foto por código de barras en Open Food Facts (base libre).
3. Si no hay ninguna, se muestra la inicial del producto.

`fotos.html` es la herramienta del personal: busca o escanea el producto, saca la foto, la deja cuadrada en 800 px y la guarda como `<EAN>.jpg`. Las fotos se suben a la carpeta `fotos/` desde GitHub y la tienda las detecta sola.

## Nombres y precios

`herramientas/armar_productos.py` arma `productos.json` cruzando por EAN la lista de precios del súper (privada, no va en este repositorio) con la lista maestra de nombres y subcategorías. El precio siempre sale de la lista de precios; el nombre de la tienda, de la lista maestra. Un EAN nuevo sale con el nombre de SAG hasta que se le asigne uno.

## Venta cruzada ("Va bien con")

Todavía no está en `index.html` (la prueba quedó en el historial de git). Al sumar un producto aparece abajo una fila con lo que suele ir con él, y el carrito muestra "Va bien con tu pedido".

Las sugerencias salen de `sugerencias.json`:
- `a`: aprendido de pedidos reales (`herramientas/aprender_sugerencias.py pedidos.json`). Tiene prioridad.
- `x`: por palabra en el nombre (salchichas, carne picada, cortes para milanesa, chorizo).
- `r`: por subcategoría (hamburguesas, carne, fideos, yerba, etc.).

Para cambiar las reglas a mano: editar `REGLAS`, `ESPECIALES` y `T` en `herramientas/armar_sugerencias.py` y correrlo (opcional: pasarle el Excel de ventas de Vendita para elegir los más vendidos; ese Excel no se sube). Lo aprendido no se pisa.
La tienda guarda en el navegador qué productos se sumaron desde una sugerencia (`eltio-sug`), para medir cuánto se usan cuando los pedidos se guarden en Firebase.
