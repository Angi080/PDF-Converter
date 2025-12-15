from flask import Flask, render_template, request, send_file
from PyPDF2 import PdfMerger, PdfReader, PdfWriter
from PIL import Image
import os


app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route('/')
def index():
return render_template('index.html')


# Image to PDF
@app.route('/img-to-pdf', methods=['GET', 'POST'])
def img_to_pdf():
if request.method == 'POST':
images = request.files.getlist('images')
img_list = []
for img in images:
image = Image.open(img).convert('RGB')
img_list.append(image)
output = os.path.join(UPLOAD_FOLDER, 'images.pdf')
img_list[0].save(output, save_all=True, append_images=img_list[1:])
return send_file(output, as_attachment=True)
return render_template('img_to_pdf.html')


# Merge PDFs
@app.route('/merge-pdf', methods=['GET', 'POST'])
def merge_pdf():
if request.method == 'POST':
files = request.files.getlist('pdfs')
merger = PdfMerger()
for pdf in files:
merger.append(pdf)
output = os.path.join(UPLOAD_FOLDER, 'merged.pdf')
merger.write(output)
merger.close()
return send_file(output, as_attachment=True)
return render_template('merge_pdf.html')


# Split PDF
@app.route('/split-pdf', methods=['GET', 'POST'])
def split_pdf():
if request.method == 'POST':
pdf = request.files['pdf']
page_no = int(request.form['page']) - 1
reader = PdfReader(pdf)
writer = PdfWriter()
writer.add_page(reader.pages[page_no])
output = os.path.join(UPLOAD_FOLDER, 'split.pdf')
with open(output, 'wb') as f:
writer.write(f)
return send_file(output, as_attachment=True)
return render_template('split_pdf.html')


if __name__ == '__main__':
app.run(debug=True)