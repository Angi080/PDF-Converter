from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from PyPDF2 import PdfMerger, PdfReader, PdfWriter
from PIL import Image
from docx import Document
import pdfplumber
import os

app = Flask(__name__)
app.secret_key = "secret123"

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/img-to-pdf', methods=['GET', 'POST'])
def img_to_pdf():
    if request.method == 'POST':
        images = request.files.getlist('images')

        if not images or images[0].filename == "":
            flash("Please select images")
            return redirect(url_for('img_to_pdf'))

        img_list = []
        for img in images:
            image = Image.open(img).convert('RGB')
            img_list.append(image)

        output = os.path.join(UPLOAD_FOLDER, 'images.pdf')
        img_list[0].save(output, save_all=True, append_images=img_list[1:])
        return send_file(output, as_attachment=True)

    return render_template('img_to_pdf.html')


@app.route('/merge-pdf', methods=['GET', 'POST'])
def merge_pdf():
    if request.method == 'POST':
        files = request.files.getlist('pdfs')

        if len(files) < 2:
            flash("Select at least two PDFs")
            return redirect(url_for('merge_pdf'))

        merger = PdfMerger()
        for pdf in files:
            merger.append(pdf)

        output = os.path.join(UPLOAD_FOLDER, 'merged.pdf')
        merger.write(output)
        merger.close()
        return send_file(output, as_attachment=True)

    return render_template('merge_pdf.html')


@app.route('/split-pdf', methods=['GET', 'POST'])
def split_pdf():
    if request.method == 'POST':
        pdf = request.files.get('pdf')
        page = int(request.form.get('page')) - 1

        reader = PdfReader(pdf)
        writer = PdfWriter()
        writer.add_page(reader.pages[page])

        output = os.path.join(UPLOAD_FOLDER, 'split.pdf')
        with open(output, 'wb') as f:
            writer.write(f)

        return send_file(output, as_attachment=True)

    return render_template('split_pdf.html')


@app.route('/compress-pdf', methods=['GET', 'POST'])
def compress_pdf():
    if request.method == 'POST':
        pdf = request.files.get('pdf')

        reader = PdfReader(pdf)
        writer = PdfWriter()

        for page in reader.pages:
            page.compress_content_streams()
            writer.add_page(page)

        output = os.path.join(UPLOAD_FOLDER, 'compressed.pdf')
        with open(output, 'wb') as f:
            writer.write(f)

        return send_file(output, as_attachment=True)

    return render_template('compress_pdf.html')


@app.route('/pdf-to-word', methods=['GET', 'POST'])
def pdf_to_word():
    if request.method == 'POST':
        pdf = request.files.get('pdf')

        doc = Document()
        with pdfplumber.open(pdf) as pdf_file:
            for page in pdf_file.pages:
                text = page.extract_text()
                if text:
                    doc.add_paragraph(text)

        output = os.path.join(UPLOAD_FOLDER, 'converted.docx')
        doc.save(output)
        return send_file(output, as_attachment=True)

    return render_template('pdf_to_word.html')


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)

git --version
