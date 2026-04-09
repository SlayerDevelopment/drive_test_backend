import pdfplumber
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
import random
from pathlib import Path

# Modelo Pydantic para una pregunta
class Question(BaseModel):
    numero: int
    tipo_materia: str
    clase_categoria: str
    tema: str
    pregunta: str
    alternativa_a: str
    alternativa_b: str
    alternativa_c: str
    alternativa_d: str
    respuesta: str
    imagen: str = ""  # ruta a la imagen, vacía si no tiene


# Variable global para almacenar las preguntas
questions: List[Question] = []


def extract_images_from_pdf(pdf_path: str, output_dir: str) -> Dict[int, str]:
    """
    Extrae imágenes del PDF, las guarda en output_dir, y retorna
    un dict {numero_pregunta: ruta_relativa}.

    Las imágenes se asocian a preguntas usando la coordenada 'top'
    de pdfplumber (donde y=0 está en la parte superior).
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    image_map = {}

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            images = page.images
            if not images:
                continue

            # Encontrar posición top de cada número de pregunta en la página
            words = page.extract_words()
            question_positions = {}
            for word in words:
                try:
                    num = int(word["text"].strip())
                    if 1 <= num <= 200:
                        question_positions[num] = word["top"]
                except ValueError:
                    continue

            if not question_positions:
                continue

            sorted_questions = sorted(question_positions.items(), key=lambda x: x[1])

            for img in images:
                img_top = img["top"]

                # Encontrar pregunta cuyo top es el más cercano por encima
                best_num = None
                best_diff = float("inf")
                for qnum, qtop in sorted_questions:
                    diff = img_top - qtop
                    if -10 <= diff < best_diff:  # tolerancia de -10px para alinear
                        best_diff = diff
                        best_num = qnum

                if best_num is None:
                    continue

                # Recortar y guardar la imagen
                try:
                    cropped = page.crop((img["x0"], img["top"], img["x1"], img["bottom"]))
                    image_path = Path(output_dir) / f"pregunta_{best_num}.png"
                    cropped.to_image(resolution=150).save(str(image_path))
                    image_map[best_num] = f"/img/examen_a1/pregunta_{best_num}.png"
                except Exception:
                    continue

    return image_map


def load_questions_from_pdf(pdf_path: str, image_map: Dict[int, str] = None) -> List[Question]:
    """
    Extrae las preguntas del PDF y retorna una lista de objetos Question.

    La tabla del PDF tiene 14 columnas, pero los datos están en:
    [0]: Nº, [1]: Tipo materia, [4]: Clase/Categoría, [7]: Tema,
    [8]: Pregunta, [9-12]: Alternativas 1-4, [13]: Respuesta

    image_map: dict opcional con {numero_pregunta: ruta_imagen}
    """
    if image_map is None:
        image_map = {}

    questions_list = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            # Extraer tabla de la página
            table = page.extract_table()

            if table is None or len(table) == 0:
                continue

            # Procesar cada fila (saltando encabezados - primeras 2 filas)
            for row in table[2:]:
                if row is None or len(row) < 14:
                    continue

                try:
                    # Validar que la primera columna sea un número
                    if row[0] is None:
                        continue

                    numero = int(row[0].strip())

                    # Extraer datos con indices correctos (omitiendo columnas vacías)
                    tipo_materia = row[1].strip() if row[1] else ""
                    clase_categoria = row[4].strip() if row[4] else ""
                    tema = row[7].strip() if row[7] else ""
                    pregunta = row[8].strip() if row[8] else ""
                    alternativa_a = row[9].strip() if row[9] else ""
                    alternativa_b = row[10].strip() if row[10] else ""
                    alternativa_c = row[11].strip() if row[11] else ""
                    alternativa_d = row[12].strip() if row[12] else ""
                    respuesta = row[13].strip() if row[13] else ""

                    # Limpiar saltos de línea en los textos
                    tipo_materia = " ".join(tipo_materia.split())
                    tema = " ".join(tema.split())
                    pregunta = " ".join(pregunta.split())
                    alternativa_a = " ".join(alternativa_a.split())
                    alternativa_b = " ".join(alternativa_b.split())
                    alternativa_c = " ".join(alternativa_c.split())
                    alternativa_d = " ".join(alternativa_d.split())

                    # Crear objeto Question
                    imagen = image_map.get(numero, "")
                    question = Question(
                        numero=numero,
                        tipo_materia=tipo_materia,
                        clase_categoria=clase_categoria,
                        tema=tema,
                        pregunta=pregunta,
                        alternativa_a=alternativa_a,
                        alternativa_b=alternativa_b,
                        alternativa_c=alternativa_c,
                        alternativa_d=alternativa_d,
                        respuesta=respuesta,
                        imagen=imagen
                    )
                    questions_list.append(question)
                except (ValueError, IndexError, AttributeError) as e:
                    # Saltar filas con datos inválidos
                    continue

    return questions_list


# Crear aplicación FastAPI
app = FastAPI(
    title="Drive Test Backend",
    description="Backend para preguntas de examen de licencia de conducir Clase A Categoría I",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permite solicitudes desde cualquier origen
    allow_credentials=True,
    allow_methods=["*"],  # Permite todos los métodos HTTP (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Permite todos los headers
)

# Crear directorio de imágenes si no existe
img_base_dir = Path(__file__).parent / "img"
img_base_dir.mkdir(exist_ok=True)

# Montar directorio de imágenes
app.mount("/img", StaticFiles(directory=str(img_base_dir)), name="img")


@app.on_event("startup")
async def startup_event():
    """Cargar las preguntas e imágenes al iniciar la aplicación."""
    global questions
    pdf_path = Path(__file__).parent / "data" / "CLASE_A_CATEGORÍA_I - NUEVO.pdf"

    # Extraer imágenes primero
    img_dir = Path(__file__).parent / "img" / "examen_a1"
    image_map = extract_images_from_pdf(str(pdf_path), str(img_dir))

    # Luego parsear preguntas, enriqueciéndolas con imágenes
    questions = load_questions_from_pdf(str(pdf_path), image_map)
    print(f"Cargadas {len(questions)} preguntas, {len(image_map)} con imagen")


@app.get("/questions", response_model=List[Question])
async def get_all_questions():
    """Retorna todas las preguntas."""
    return questions


@app.get("/questions/random", response_model=Question | List[Question])
async def get_random_questions(count: int = 1):
    """
    Retorna preguntas aleatorias.

    - count=1 (default): retorna 1 pregunta (objeto Question)
    - count>1: retorna lista de preguntas (List[Question])
    """
    if not questions:
        raise HTTPException(status_code=404, detail="No hay preguntas disponibles")

    if count < 1:
        raise HTTPException(status_code=400, detail="count debe ser >= 1")

    if count > len(questions):
        raise HTTPException(status_code=400, detail=f"count no puede ser mayor a {len(questions)}")

    selected = random.sample(questions, count)

    # Si count=1, retornar un objeto; si count>1, retornar lista
    return selected[0] if count == 1 else selected


@app.get("/questions/{number}", response_model=Question)
async def get_question_by_number(number: int):
    """Retorna una pregunta específica por número."""
    for question in questions:
        if question.numero == number:
            return question
    raise HTTPException(status_code=404, detail=f"Pregunta {number} no encontrada")


@app.get("/stats")
async def get_stats():
    """Retorna estadísticas de las preguntas."""
    if not questions:
        return {"total": 0, "temas": {}}

    temas_count = {}
    for q in questions:
        temas_count[q.tema] = temas_count.get(q.tema, 0) + 1

    return {
        "total_preguntas": len(questions),
        "temas": temas_count
    }


@app.get("/")
async def root():
    """Endpoint raíz con información de la API."""
    return {
        "mensaje": "Bienvenido a Drive Test Backend",
        "endpoints": {
            "todas_preguntas": "/questions",
            "pregunta_aleatoria": "/questions/random",
            "pregunta_por_numero": "/questions/{number}",
            "estadisticas": "/stats",
            "documentacion": "/docs"
        }
    }
