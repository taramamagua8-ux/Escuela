from flask import Flask, render_template, request
from pymongo import MongoClient
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
import os

app = Flask(__name__)

# Configuración de imágenes
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Conexión a MongoDB
client = MongoClient('mongodb://localhost:27017/')
db = client['ConectaMercado360']
coleccion_usuarios = db['usuarios']
coleccion_locatarios = db['locatarios']

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    # Menú principal actualizado con tonos azul y verde
    return '''
    <body style="background-color: #e0f2f1; font-family: sans-serif; display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100vh; margin: 0;">
        <h1 style="color: #0277bd;">ConectaMercado360</h1>
        <div style="text-align:center; margin-top: 20px;">
            <a href="/registro/usuario" style="padding:15px 20px; background:#0277bd; color:white; text-decoration:none; border-radius:10px; margin-right: 10px; font-weight: bold;">👤 Registro Usuario</a>
            <a href="/registro/locatario" style="padding:15px 20px; background:#2e7d32; color:white; text-decoration:none; border-radius:10px; font-weight: bold;">🏪 Registro Locatario</a>
        </div>
    </body>
    '''

# --- RUTA USUARIO ---
@app.route('/registro/usuario', methods=['GET', 'POST'])
def registro_usuario():
    mensaje = None
    if request.method == 'POST':
        datos_usuario = {
            "nombre": request.form.get('nombre'),
            "apellido": request.form.get('apellido'),
            "correo": request.form.get('correo'),
            "password": generate_password_hash(request.form.get('password')), 
            "genero": request.form.get('genero'),
            "fecha_nacimiento": f"{request.form.get('dia')}/{request.form.get('mes')}/{request.form.get('ano')}",
            "terminos_aceptados": True if request.form.get('terminos') else False
        }
        coleccion_usuarios.insert_one(datos_usuario)
        mensaje = "¡Los datos del Usuario se guardaron correctamente!"
        
    return render_template('usuario.html', mensaje_exito=mensaje)

# --- RUTA LOCATARIO ---
@app.route('/registro/locatario', methods=['GET', 'POST'])
def registro_locatario():
    mensaje = None
    if request.method == 'POST':
        ruta_archivo_guardado = ""
        archivo = request.files.get('permiso_local')
        
        if archivo and allowed_file(archivo.filename):
            nombre_seguro = secure_filename(archivo.filename)
            ruta_completa = os.path.join(app.config['UPLOAD_FOLDER'], nombre_seguro)
            archivo.save(ruta_completa)
            ruta_archivo_guardado = ruta_completa

        datos_locatario = {
            "nombre": request.form.get('nombre'),
            "apellido": request.form.get('apellido'),
            "contacto": request.form.get('contacto'), 
            "password": generate_password_hash(request.form.get('password')),
            "genero": request.form.get('genero'),
            "ruta_permiso": ruta_archivo_guardado, 
            "terminos_aceptados": True if request.form.get('terminos') else False
        }
        coleccion_locatarios.insert_one(datos_locatario)
        mensaje = "¡Locatario y permiso local registrados exitosamente!"

    return render_template('locatario.html', mensaje_exito=mensaje)

if __name__ == '__main__':
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    app.run(debug=True) 