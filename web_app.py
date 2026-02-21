import os
import tempfile
from flask import Flask, render_template, request

from drweb_free import DrWebFree


app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB
scanner = DrWebFree()


def _scan_uploaded_file(file_storage):
    suffix = os.path.splitext(file_storage.filename or "")[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
        file_storage.save(temp_file)
        temp_path = temp_file.name

    try:
        return scanner.scan_file(temp_path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/scan")
def scan_file():
    uploaded = request.files.get("file")
    if uploaded is None or uploaded.filename == "":
        return render_template("index.html", error="Выберите файл для проверки")

    result = _scan_uploaded_file(uploaded)
    return render_template("index.html", result=result, filename=uploaded.filename)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
