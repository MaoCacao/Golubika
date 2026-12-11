from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="Golubika")


@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Golubika</title>
    </head>
    <body>
        <h1>🕊️ Golubika</h1>
        <p>Coo! Welcome to my little nest!</p>
        <p>Your pigeon oracle is waking up...</p>
    </body>
    </html>
    """


@app.get("/api/health")
def health():
    return {"status": "ok", "pigeon": "awake"}
