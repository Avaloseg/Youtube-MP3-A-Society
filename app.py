from flask import Flask, request, send_file, render_template_string
import os
import tempfile
import re

app = Flask(__name__)

# Intenta importar pytubefix primero, fallback a pytube
try:
    from pytubefix import YouTube
    USING = "pytubefix"
except ImportError:
    from pytube import YouTube
    USING = "pytube"

# Función para sanitizar nombre de archivo
def sanitize_filename(filename):
    return re.sub(r'[<>:"/\\|?*]', '_', filename)

# Callback de progreso para depuración en consola
def on_progress(stream, chunk, bytes_remaining):
    total_size = stream.filesize
    bytes_downloaded = total_size - bytes_remaining
    percentage = (bytes_downloaded / total_size) * 100
    print(f"Descargando: {percentage:.2f}% completado")

# Plantilla HTML mejorada con diseño profesional
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>YouTube-MP3 | A-Society</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        :root {
            --primary: #a30707;
            --primary-dark: #753737;
            --secondary: #1A1A1A;
            --accent: #be340a;
            --light: #F5F5F5;
            --dark: #121212;
            --success: #c01b1b;
            --warning: #4e0707;
            --danger: #b81727;
            --gray: #493f3f;
            --shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
            --transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
        }
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
        }
        
        body {
            background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%);
            color: var(--light);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 20px;
            position: relative;
            overflow-x: hidden;
        }
        
        body::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-image: 
                radial-gradient(circle at 15% 50%, rgba(255, 0, 0, 0.1) 0%, transparent 20%),
                radial-gradient(circle at 85% 30%, rgba(0, 194, 255, 0.1) 0%, transparent 20%);
            z-index: -1;
        }
        
        .container {
            max-width: 800px;
            width: 100%;
            background: rgba(30, 30, 30, 0.9);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 40px;
            box-shadow: var(--shadow);
            border: 1px solid rgba(255, 255, 255, 0.1);
            animation: fadeIn 0.8s ease-out;
            position: relative;
            overflow: hidden;
        }
        
        .container::after {
            content: '';
            position: absolute;
            top: -50%;
            left: -50%;
            width: 200%;
            height: 200%;
            background: linear-gradient(45deg, transparent 30%, rgba(255, 0, 0, 0.05) 50%, transparent 70%);
            animation: shimmer 8s infinite linear;
            z-index: 0;
        }
        
        .content {
            position: relative;
            z-index: 1;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        @keyframes shimmer {
            0% { transform: translateX(-100%) translateY(-100%) rotate(45deg); }
            100% { transform: translateX(100%) translateY(100%) rotate(45deg); }
        }
        
        @keyframes pulse {
            0% { transform: scale(1); }
            50% { transform: scale(1.05); }
            100% { transform: scale(1); }
        }
        
        @keyframes float {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-10px); }
        }
        
        .header {
            text-align: center;
            margin-bottom: 40px;
        }
        
        .logo {
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 15px;
            margin-bottom: 20px;
            animation: float 4s ease-in-out infinite;
        }
        
        .logo-icon {
            color: var(--primary);
            font-size: 2.5rem;
            filter: drop-shadow(0 0 10px rgba(255, 0, 0, 0.5));
        }
        
        .logo-text {
            font-size: 2.5rem;
            font-weight: 700;
            background: linear-gradient(90deg, var(--primary), var(--accent));
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent;
            letter-spacing: 1px;
        }
        
        .logo-subtext {
            color: var(--gray);
            font-size: 1rem;
            font-weight: 500;
            letter-spacing: 3px;
            text-transform: uppercase;
            margin-top: 5px;
        }
        
        .tagline {
            color: var(--light);
            font-size: 1.2rem;
            max-width: 600px;
            margin: 0 auto 30px;
            line-height: 1.6;
        }
        
        .main-card {
            background: rgba(40, 40, 40, 0.7);
            border-radius: 15px;
            padding: 30px;
            margin-bottom: 30px;
            border: 1px solid rgba(255, 255, 255, 0.05);
            transition: var(--transition);
        }
        
        .main-card:hover {
            border-color: rgba(255, 0, 0, 0.2);
            box-shadow: 0 5px 20px rgba(255, 0, 0, 0.1);
        }
        
        .form-group {
            margin-bottom: 25px;
        }
        
        .form-label {
            display: block;
            margin-bottom: 10px;
            font-weight: 600;
            color: var(--light);
            font-size: 1.1rem;
        }
        
        .input-container {
            position: relative;
            display: flex;
            align-items: center;
        }
        
        .input-icon {
            position: absolute;
            left: 20px;
            color: var(--gray);
            font-size: 1.2rem;
            z-index: 2;
        }
        
        .url-input {
            width: 100%;
            padding: 18px 20px 18px 55px;
            background: rgba(20, 20, 20, 0.8);
            border: 2px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            color: var(--light);
            font-size: 1rem;
            transition: var(--transition);
        }
        
        .url-input:focus {
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 3px rgba(255, 0, 0, 0.2);
        }
        
        .url-input::placeholder {
            color: var(--gray);
        }
        
        .btn-container {
            text-align: center;
        }
        
        .download-btn {
            background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
            color: white;
            border: none;
            border-radius: 12px;
            padding: 18px 40px;
            font-size: 1.1rem;
            font-weight: 600;
            cursor: pointer;
            transition: var(--transition);
            display: inline-flex;
            align-items: center;
            gap: 12px;
            box-shadow: 0 5px 15px rgba(255, 0, 0, 0.3);
            position: relative;
            overflow: hidden;
            z-index: 1;
        }
        
        .download-btn::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
            transition: left 0.7s;
            z-index: -1;
        }
        
        .download-btn:hover {
            transform: translateY(-3px);
            box-shadow: 0 8px 20px rgba(255, 0, 0, 0.4);
            animation: pulse 1.5s infinite;
        }
        
        .download-btn:hover::before {
            left: 100%;
        }
        
        .download-btn:active {
            transform: translateY(-1px);
        }
        
        .btn-icon {
            font-size: 1.2rem;
        }
        
        .warning-card {
            background: rgba(220, 53, 69, 0.1);
            border-left: 4px solid var(--danger);
            border-radius: 10px;
            padding: 20px;
            margin-top: 30px;
            animation: fadeIn 1s ease-out 0.5s both;
        }
        
        .warning-title {
            color: var(--danger);
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 10px;
            font-weight: 600;
        }
        
        .warning-text {
            color: rgba(255, 255, 255, 0.8);
            line-height: 1.6;
            font-size: 0.95rem;
        }
        
        .features {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 40px;
        }
        
        .feature {
            background: rgba(255, 255, 255, 0.05);
            border-radius: 12px;
            padding: 20px;
            text-align: center;
            transition: var(--transition);
        }
        
        .feature:hover {
            transform: translateY(-5px);
            background: rgba(255, 0, 0, 0.05);
        }
        
        .feature-icon {
            font-size: 2rem;
            color: var(--accent);
            margin-bottom: 15px;
        }
        
        .feature-title {
            font-weight: 600;
            margin-bottom: 10px;
            color: var(--light);
        }
        
        .feature-desc {
            color: var(--gray);
            font-size: 0.9rem;
            line-height: 1.5;
        }
        
        .footer {
            text-align: center;
            margin-top: 40px;
            color: var(--gray);
            font-size: 0.9rem;
            border-top: 1px solid rgba(255, 255, 255, 0.05);
            padding-top: 20px;
            width: 100%;
        }
        
        .footer-text {
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 5px;
        }
        
        .heart {
            color: var(--danger);
            animation: pulse 1.5s infinite;
        }
        
        .developer {
            color: var(--accent);
            font-weight: 600;
        }
        
        .loader {
            display: none;
            width: 50px;
            height: 50px;
            border: 4px solid rgba(255, 255, 255, 0.1);
            border-top: 4px solid var(--primary);
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 20px auto;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .status-message {
            display: none;
            padding: 15px;
            border-radius: 10px;
            margin: 20px 0;
            text-align: center;
            font-weight: 600;
        }
        
        .status-success {
            background: rgba(40, 167, 69, 0.1);
            border-left: 4px solid var(--success);
            color: var(--success);
        }
        
        .status-error {
            background: rgba(220, 53, 69, 0.1);
            border-left: 4px solid var(--danger);
            color: var(--danger);
        }
        
        .progress-container {
            display: none;
            margin-top: 20px;
            background: rgba(20, 20, 20, 0.8);
            border-radius: 10px;
            padding: 20px;
        }
        
        .progress-bar {
            height: 10px;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 5px;
            overflow: hidden;
            margin-bottom: 10px;
        }
        
        .progress-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--primary), var(--accent));
            width: 0%;
            transition: width 0.3s ease;
            border-radius: 5px;
        }
        
        .progress-text {
            font-size: 0.9rem;
            color: var(--gray);
            display: flex;
            justify-content: space-between;
        }
        
        @media (max-width: 768px) {
            .container {
                padding: 25px;
            }
            
            .logo-text {
                font-size: 2rem;
            }
            
            .features {
                grid-template-columns: 1fr;
            }
            
            .download-btn {
                width: 100%;
                justify-content: center;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="content">
            <div class="header">
                <div class="logo">
                    <i class="fas fa-music logo-icon"></i>
                    <div>
                        <div class="logo-text">YouTube-MP3</div>
                        <div class="logo-subtext">by A-Society</div>
                    </div>
                </div>
                
                <p class="tagline">
                    Convierte cualquier video de YouTube a archivos MP3 de alta calidad con un solo clic. 
                    Rápido, seguro y completamente gratuito.
                </p>
            </div>
            
            <div class="main-card">
                <form id="download-form" action="/download" method="post">
                    <div class="form-group">
                        <label class="form-label" for="url">
                            <i class="fas fa-link"></i> Enlace de YouTube
                        </label>
                        <div class="input-container">
                            <i class="fas fa-play-circle input-icon"></i>
                            <input 
                                type="text" 
                                id="url" 
                                name="url" 
                                class="url-input" 
                                placeholder="Ej: https://www.youtube.com/watch?v=VIDEO_ID o https://youtu.be/VIDEO_ID" 
                                required
                            >
                        </div>
                    </div>
                    
                    <div class="btn-container">
                        <button type="submit" class="download-btn" id="download-button">
                            <i class="fas fa-download btn-icon"></i>
                            <span>Convertir a MP3</span>
                        </button>
                    </div>
                </form>
                
                <div class="loader" id="loader"></div>
                
                <div class="progress-container" id="progress-container">
                    <div class="progress-bar">
                        <div class="progress-fill" id="progress-fill"></div>
                    </div>
                    <div class="progress-text">
                        <span id="progress-status">Iniciando descarga...</span>
                        <span id="progress-percentage">0%</span>
                    </div>
                </div>
                
                <div class="status-message" id="status-message"></div>
            </div>
             
            <div class="features">
                <div class="feature">
                    <i class="fas fa-bolt feature-icon"></i>
                    <h3 class="feature-title">Conversión Rápida</h3>
                    <p class="feature-desc">Procesa videos en segundos manteniendo la calidad del audio.</p>
                </div>
                
                <div class="feature">
                    <i class="fas fa-highlighter feature-icon"></i>
                    <h3 class="feature-title">Alta Calidad</h3>
                    <p class="feature-desc">Extrae audio en la mejor calidad disponible hasta 320kbps.</p>
                </div>
                
                <div class="feature">
                    <i class="fas fa-shield-alt feature-icon"></i>
                    <h3 class="feature-title">Seguro y Limpio</h3>
                    <p class="feature-desc">Sin anuncios, sin malware, sin límites de uso. Totalmente gratuito.</p>
                </div>
            </div>
        </div>
    </div>
    
    <div class="footer">
        <p class="footer-text">
            Hecho</i> por 
            <span class="developer">A-Society</span> 
         
    </div>
    
    <script>
        document.getElementById('download-form').addEventListener('submit', function(e) {
            e.preventDefault();
            
            // Mostrar loader y ocultar botón
            const downloadBtn = document.getElementById('download-button');
            const loader = document.getElementById('loader');
            const progressContainer = document.getElementById('progress-container');
            const statusMessage = document.getElementById('status-message');
            
            downloadBtn.style.display = 'none';
            loader.style.display = 'block';
            progressContainer.style.display = 'block';
            statusMessage.style.display = 'none';
            
            // Simular progreso (en un caso real, esto vendría del servidor)
            let progress = 0;
            const progressInterval = setInterval(() => {
                progress += Math.random() * 15;
                if (progress > 95) progress = 95;
                
                updateProgress(progress, "Descargando y convirtiendo audio...");
                
                if (progress >= 95) {
                    clearInterval(progressInterval);
                }
            }, 500);
            
            // Enviar formulario después de un breve delay para mostrar animación
            setTimeout(() => {
                // Enviar el formulario realmente
                this.submit();
            }, 1000);
        });
        
        function updateProgress(percent, status) {
            const progressFill = document.getElementById('progress-fill');
            const progressPercentage = document.getElementById('progress-percentage');
            const progressStatus = document.getElementById('progress-status');
            
            progressFill.style.width = percent + '%';
            progressPercentage.textContent = Math.round(percent) + '%';
            progressStatus.textContent = status;
        }
        
        // Efecto de entrada para elementos
        document.addEventListener('DOMContentLoaded', function() {
            const features = document.querySelectorAll('.feature');
            features.forEach((feature, index) => {
                feature.style.animationDelay = (index * 0.2) + 's';
                feature.style.animation = 'fadeIn 0.8s ease-out both';
            });
        });
        
        // Validación de URL de YouTube
        document.getElementById('url').addEventListener('input', function(e) {
            const url = e.target.value;
            const downloadBtn = document.getElementById('download-button');
            
            // Expresión regular para validar URLs de YouTube
            const youtubeRegex = /^(https?:\/\/)?(www\.)?(youtube\.com|youtu\.?be)\/.+$/;
            
            if (youtubeRegex.test(url)) {
                downloadBtn.disabled = false;
                downloadBtn.style.opacity = '1';
                e.target.style.borderColor = 'var(--success)';
            } else if (url.length > 10) {
                e.target.style.borderColor = 'var(--danger)';
            } else {
                e.target.style.borderColor = 'rgba(255, 255, 255, 0.1)';
            }
        });
    </script>
</body>
</html>
'''

@app.route('/', methods=['GET'])
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/download', methods=['POST'])
def download():
    url = request.form['url']
    fallback_used = False

    def try_download(yt_class):
        yt = yt_class(url, on_progress_callback=on_progress)
        audio_stream = yt.streams.filter(only_audio=True).first()
        if not audio_stream:
            raise ValueError("No se encontró stream de audio.")
        title = sanitize_filename(yt.title)
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_file:
            temp_file_path = temp_file.name
            audio_stream.download(output_path=os.path.dirname(temp_file_path), filename=os.path.basename(temp_file_path))
        return temp_file_path, title

    try:
        # Intenta con pytubefix primero
        from pytubefix import YouTube as YT
        temp_file_path, title = try_download(YT)
    except (ImportError, Exception) as e:
        print(f"Error con pytubefix: {str(e)}. Intentando fallback a pytube.")
        fallback_used = True
        try:
            from pytube import YouTube as YT
            temp_file_path, title = try_download(YT)
        except Exception as e:
            return f"Error al descargar: {str(e)}. Intenta otro video o verifica las bibliotecas."

    # Enviar el archivo
    response = send_file(temp_file_path, as_attachment=True, download_name=f"{title}.mp3")

    # Limpieza después de enviar
    @response.call_on_close
    def cleanup():
        try:
            os.remove(temp_file_path)
        except Exception:
            pass

    return response
if __name__ == '__main__':
    print(f"Usando principalmente: {USING}")
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=False)