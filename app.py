from flask import Flask, render_template, request, redirect, url_for, flash
import json

# Import from parser_engine
from parsers.parser_engine import parse_invoice_auto

app = Flask(__name__)
app.secret_key = "dev-key"


@app.get("/")
def home():
    return redirect(url_for("tool_detect_data"))


@app.get("/tool/detect-data")
def tool_detect_data():
    # Simple upload page – you can adjust template later
    return """
    <h1>Upload Invoice PDF</h1>
    <form action="/detect-data" method="post" enctype="multipart/form-data">
      <input type="file" name="pdf" accept="application/pdf" required>
      <button type="submit">Parse Invoice</button>
    </form>
    """


@app.post("/detect-data")
def detect_data():
    file = request.files.get("pdf")
    if not file:
        flash("Please select a PDF file")
        return redirect(url_for("tool_detect_data"))

    try:
        pdf_bytes = file.read()
        result = parse_invoice_auto(pdf_bytes)

        json_data = json.dumps(result, ensure_ascii=False, indent=2)

        # Simple plain output – you can change to render_template if you have HTML
        return f"""
        <h1>Parsed result for: {file.filename}</h1>
        <pre>{json_data}</pre>
        <a href="/tool/detect-data">Back</a>
        """
    except Exception as e:
        flash(f"Error: {e}")
        return redirect(url_for("tool_detect_data"))


if __name__ == "__main__":
    app.run(debug=True)
