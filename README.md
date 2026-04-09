# Drive Test Backend

Backend API para gestionar preguntas y respuestas del examen teórico de licencia de conducir **Clase A - Categoría I** (Perú).

## Descripción

Esta aplicación extrae **200 preguntas** de un PDF oficial con sus opciones de respuesta e imágenes asociadas. Expone todos los datos a través de una API REST con FastAPI, permitiendo acceder a las preguntas de forma individual, aleatoria o en lotes.

**Características:**
- ✅ 200 preguntas del examen teórico
- ✅ 55 preguntas con imágenes (señales de tránsito, etc.)
- ✅ Extracción automática de imágenes desde PDF
- ✅ Endpoints para consultas individuales, aleatorias y en lotes
- ✅ Documentación interactiva (Swagger UI)
- ✅ Respuestas en formato JSON

---

## Requisitos

- **Python 3.9+**
- **Virtualenv** (recomendado)

## Instalación

### 1. Clonar o descargar el proyecto

```bash
cd drive_test_backend
```

### 2. Crear y activar entorno virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Ejecutar el servidor

```bash
uvicorn main:app --reload
```

El servidor se iniciará en: **http://localhost:8000**

---

## API Endpoints

### 📋 Base URL
```
http://localhost:8000
```

### 🔍 Endpoints Disponibles

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| `GET` | `/` | Información general de la API |
| `GET` | `/questions` | Todas las 200 preguntas |
| `GET` | `/questions/{number}` | Pregunta específica por número (1-200) |
| `GET` | `/questions/random` | 1 pregunta aleatoria |
| `GET` | `/questions/random?count=N` | N preguntas aleatorias (sin repetir) |
| `GET` | `/stats` | Estadísticas de preguntas |
| `GET` | `/docs` | Documentación interactiva (Swagger UI) |

---

## Ejemplos de Uso

### 1️⃣ Información General

```bash
curl http://localhost:8000/
```

**Respuesta:**
```json
{
  "mensaje": "Bienvenido a Drive Test Backend",
  "endpoints": {
    "todas_preguntas": "/questions",
    "pregunta_aleatoria": "/questions/random",
    "pregunta_por_numero": "/questions/{number}",
    "estadisticas": "/stats",
    "documentacion": "/docs"
  }
}
```

---

### 2️⃣ Obtener Pregunta Específica

```bash
curl http://localhost:8000/questions/15
```

**Respuesta:**
```json
{
  "numero": 15,
  "tipo_materia": "Materias generales",
  "clase_categoria": "AI",
  "tema": "Reglamento de Tránsito y Manual de Dispositivos de Control de Tránsito",
  "pregunta": "Respecto a los cruces a nivel con vías férreas, señale la afirmación correcta:",
  "alternativa_a": "a) Los vehículos que transitan por la vía férrea tienen preferencia de paso...",
  "alternativa_b": "b) Los vehículos que transitan por la vía que cruza la línea férrea...",
  "alternativa_c": "c) El vehículo que llegue primero tiene preferencia.",
  "alternativa_d": "d) Tiene preferencia el conductor que viene por la derecha del otro.",
  "respuesta": "a",
  "imagen": ""
}
```

---

### 3️⃣ Pregunta con Imagen

```bash
curl http://localhost:8000/questions/101
```

**Respuesta:**
```json
{
  "numero": 101,
  "pregunta": "Si usted se encuentra conduciendo su vehículo por una vía...",
  "alternativa_a": "a) Que la calle está clausurada.",
  "alternativa_b": "b) Que está por ingresar a una vía de sentido contrario y no debe entrar.",
  "alternativa_c": "c) Que debe parar totalmente antes de poder ingresar.",
  "alternativa_d": "d) Ninguna de las alternativas es correcta",
  "respuesta": "b",
  "imagen": "/img/examen_a1/pregunta_101.png"
}
```

Para descargar o ver la imagen:
```
http://localhost:8000/img/examen_a1/pregunta_101.png
```

---

### 4️⃣ Una Pregunta Aleatoria

```bash
curl http://localhost:8000/questions/random
```

**Respuesta:** Un objeto `Question` aleatorio

---

### 5️⃣ 40 Preguntas Aleatorias

```bash
curl 'http://localhost:8000/questions/random?count=40'
```

**Respuesta:** Array con 40 preguntas diferentes al azar

```json
[
  {
    "numero": 73,
    "pregunta": "...",
    "alternativa_a": "...",
    "alternativa_b": "...",
    "alternativa_c": "...",
    "alternativa_d": "...",
    "respuesta": "c",
    "imagen": ""
  },
  ...
]
```

---

### 6️⃣ Todas las Preguntas

```bash
curl http://localhost:8000/questions
```

**Respuesta:** Array con las 200 preguntas

---

### 7️⃣ Estadísticas

```bash
curl http://localhost:8000/stats
```

**Respuesta:**
```json
{
  "total_preguntas": 200,
  "temas": {
    "Reglamento de Tránsito y Manual de Dispositivos de Control de Tránsito": 200
  }
}
```

---

## Estructura de Datos

### Modelo Question

Cada pregunta tiene la siguiente estructura:

```json
{
  "numero": 1,
  "tipo_materia": "Materias generales",
  "clase_categoria": "AI",
  "tema": "Reglamento de Tránsito y Manual de Dispositivos de Control de Tránsito",
  "pregunta": "Está permitido en la vía:",
  "alternativa_a": "a) Recoger o dejar pasajeros o carga en cualquier lugar",
  "alternativa_b": "b) Dejar animales sueltos o situarlos de forma tal que obstaculicen solo un poco el tránsito",
  "alternativa_c": "c) Recoger o dejar pasajeros en lugares autorizados.",
  "alternativa_d": "d) Ejercer el comercio ambulatorio o estacionario",
  "respuesta": "c",
  "imagen": ""
}
```

**Campos:**
- `numero` (int): Número de pregunta (1-200)
- `tipo_materia` (str): Tipo de materia (siempre "Materias generales")
- `clase_categoria` (str): Categoría de licencia (AI)
- `tema` (str): Tema de la pregunta
- `pregunta` (str): Texto de la pregunta
- `alternativa_a` a `alternativa_d` (str): Opciones de respuesta
- `respuesta` (str): Respuesta correcta (a, b, c, o d)
- `imagen` (str): Ruta a la imagen asociada, vacío si no tiene

---

## Estructura del Proyecto

```
drive_test_backend/
├── main.py                          # Aplicación FastAPI
├── requirements.txt                 # Dependencias Python
├── README.md                        # Este archivo
├── .venv/                           # Entorno virtual
├── data/
│   └── CLASE_A_CATEGORÍA_I - NUEVO.pdf   # PDF original con preguntas
└── img/
    └── examen_a1/                   # Imágenes extraídas del PDF
        ├── pregunta_1.png
        ├── pregunta_101.png
        └── ... (55 imágenes totales)
```

---

## Estadísticas

- **Total de preguntas:** 200
- **Preguntas con imagen:** 55
- **Preguntas sin imagen:** 145
- **Formato de imágenes:** PNG
- **Tema único:** Reglamento de Tránsito y Manual de Dispositivos de Control de Tránsito

---

## Documentación Interactiva

Una vez el servidor esté ejecutándose, accede a la documentación interactiva en:

```
http://localhost:8000/docs
```

Aquí puedes:
- Ver todos los endpoints
- Leer descripciones detalladas
- Probar los endpoints interactivamente
- Ver esquemas de respuesta

---

## Ejemplos de Código

### Python - requests

```python
import requests

# Obtener pregunta específica
response = requests.get('http://localhost:8000/questions/15')
pregunta = response.json()
print(f"Pregunta: {pregunta['pregunta']}")
print(f"Respuesta: {pregunta['respuesta']}")

# Obtener 40 preguntas aleatorias
response = requests.get('http://localhost:8000/questions/random?count=40')
preguntas = response.json()
print(f"Se obtuvieron {len(preguntas)} preguntas")
```

### JavaScript - fetch

```javascript
// Obtener pregunta aleatoria
fetch('http://localhost:8000/questions/random')
  .then(res => res.json())
  .then(pregunta => {
    console.log('Pregunta:', pregunta.pregunta);
    console.log('Respuesta:', pregunta.respuesta);
    if (pregunta.imagen) {
      console.log('Imagen:', pregunta.imagen);
    }
  });

// Obtener 40 preguntas
fetch('http://localhost:8000/questions/random?count=40')
  .then(res => res.json())
  .then(preguntas => console.log(`${preguntas.length} preguntas obtenidas`));
```

---

## CORS - Acceso desde Frontend

Esta API está configurada para aceptar solicitudes desde **cualquier origen** (CORS habilitado). Esto permite que tu aplicación frontend (React, Vue, Angular, etc.) en localhost o cualquier dominio pueda consultar la API sin errores de CORS.

### Headers CORS configurados

```
Access-Control-Allow-Origin: *
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Access-Control-Allow-Headers: *
Access-Control-Allow-Credentials: true
```

### Ejemplo desde JavaScript

```javascript
// Fetch desde cualquier origen
fetch('http://localhost:8000/questions/random?count=40')
  .then(res => res.json())
  .then(preguntas => console.log(preguntas))
  .catch(err => console.error('Error:', err));
```

### ⚠️ Para Producción

Si deseas restringir CORS a orígenes específicos, modifica `main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://tu-dominio.com",
        "https://www.tu-dominio.com",
        "http://localhost:3000"  # Para desarrollo
    ],
    allow_credentials=True,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["*"],
)
```

---

## Desarrollo

Para ver los cambios en tiempo real mientras desarrollas, el servidor se reinicia automáticamente:

```bash
uvicorn main:app --reload
```

---

## Licencia

Este proyecto utiliza datos del balotario oficial de licencias de conducir de Perú.

---

## Contacto

Para preguntas o sugerencias, contacta al equipo de desarrollo.
