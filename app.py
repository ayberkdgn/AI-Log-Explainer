from flask import Flask, render_template, request, redirect, url_for
from utils.log_parser import get_errors_from_file, get_error_stats
from utils.ai_handler import get_ai_explanation
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Yükleme klasörü ayarları
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/', methods=['GET', 'POST'])
@app.route('/')
def index():
    # Uploads klasöründeki dosyaları kontrol et
    files = [os.path.join(app.config['UPLOAD_FOLDER'], f) for f in os.listdir(app.config['UPLOAD_FOLDER'])]
    
    # Eğer hiç dosya yoksa her şeyi boş gönder
    if not files:
        return render_template('index.html', 
                               errors=[], 
                               stats={}, 
                               all_errors_count=0, 
                               selected_cat=None)

    # Eğer dosya varsa en son yükleneni al
    current_file = max(files, key=os.path.getmtime)
    
    all_errors = get_errors_from_file(current_file)
    category = request.args.get('cat')
    
    # Filtreleme Mantığı
    if category == "Diğer":
        known_keywords = ["database", "memory", "auth"]
        errors = [e for e in all_errors if not any(k in e['message'].lower() for k in known_keywords)]
    elif category == "Authentication":
        errors = [e for e in all_errors if "auth" in e['message'].lower()]
    elif category:
        errors = [e for e in all_errors if category.lower() in e['message'].lower()]
    else:
        errors = all_errors

    stats = get_error_stats(current_file)
    
    return render_template('index.html', 
                           errors=errors, 
                           stats=stats, 
                           selected_cat=category,
                           all_errors_count=len(all_errors))

@app.route('/clear')
def clear_logs():
    for filename in os.listdir(app.config['UPLOAD_FOLDER']):
        os.remove(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    return redirect(url_for('index'))

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'log_file' not in request.files:
        return redirect(request.url)
    
    file = request.files['log_file']
    if file.filename == '':
        return redirect(request.url)
    
    if file:
        filename = secure_filename(file.filename)
        # Önceki yüklemeleri temizlemek istersen klasörü boşaltabilirsin
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        return redirect(url_for('index'))

@app.route('/analyze', methods=['POST'])
def analyze():
    message = request.form.get('log_message')
    explanation = get_ai_explanation(message)
    
    # Mevcut dosyayı bul
    files = [os.path.join(app.config['UPLOAD_FOLDER'], f) for f in os.listdir(app.config['UPLOAD_FOLDER'])]
    current_file = max(files, key=os.path.getmtime) if files else None
    
    all_errors = get_errors_from_file(current_file) if current_file else []
    stats = get_error_stats(current_file) if current_file else {}
    
    return render_template('index.html', 
                           errors=all_errors, 
                           stats=stats,
                           analysis=explanation, 
                           selected_message=message,
                           all_errors_count=len(all_errors))

if __name__ == '__main__':
    app.run(debug=True)