# API de Juegos
### Instalación y Ejecución


1.  **Crea y activa un entorno virtual:**
    ```bash
    # Para Windows
    python -m venv .venv
    .\.venv\Scripts\activate
    ```

2.  **Instala las dependencias de Python:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Inicia la base de datos con Docker:**
    Asegúrate de que Docker se esté ejecutando en tu sistema y luego ejecuta el siguiente comando en la raíz del proyecto para iniciar el contenedor de PostgreSQL.
    ```bash
    docker-compose up -d
    ```
    Esto creará y ejecutará un contenedor con la base de datos PostgreSQL en el puerto `5432`.

4.  **Inicia la aplicación FastAPI:**
    ```bash
    uvicorn main:app --reload
    ```

5.  **Accede a la API:**
    La API estará disponible en `http://127.0.0.1:8000`.
    Puedes ver la documentación interactiva de la API (generada por Swagger UI) en `http://127.0.0.1:8000/docs`.
