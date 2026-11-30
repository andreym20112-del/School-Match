# Publicar School Match en la web (Firebase + Streamlit)

Antes de registrar alumnos reales, pide permiso a la escuela: los datos de
menores (nickname, clase, partidas) se guardan en servidores externos.

## 1. Firebase
1. En https://console.firebase.google.com crea un proyecto NUEVO.
2. Abre Firestore y crea la base de datos:
   - edición Standard, nombre `(default)` (es la que tiene cuota gratuita);
   - región cercana, por ejemplo `asia-southeast1` (no se puede cambiar luego);
   - modo bloqueado (production / locked).
3. En Firestore > Rules comprueba que las reglas sean las de `firestore.rules`
   (nadie lee ni escribe desde el navegador).
4. Configuración del proyecto > Cuentas de servicio > Generar nueva clave
   privada. Guarda el archivo .json FUERA de la carpeta de la app y no lo
   compartas: da acceso total a la base de datos.

## 2. En tu PC (PowerShell, dentro de la carpeta de la app)
    pip install -r requirements.txt
    python firebase_tools.py secrets C:\ruta\a\la\clave.json
    python firebase_tools.py check
    python firebase_tools.py upload

- `secrets` pide un "school code" (8 o más caracteres): los alumnos lo
  necesitan para registrarse. Crea `.streamlit\secrets.toml`, que además
  tiene el `setup_code` para crear la cuenta de profesor.
- `upload` copia lugares, deportes, fines de semana abiertos e imágenes.
  Con `upload --all` copia también cuentas y partidas (solo si Firebase no
  tiene cuentas todavía). Haz `upload` ANTES de usar la app web.
- Mientras exista `secrets.toml`, la app de tu PC usa Firebase. Para volver
  al modo local, cambia el nombre de ese archivo.

Prueba:  python -m streamlit run app.py   y crea la cuenta de profesor.

## 3. GitHub
Crea un repositorio PRIVADO y sube el contenido de la carpeta (app.py debe
quedar en la raíz, junto con las carpetas `.streamlit` y `static`).
Usa git, porque respeta `.gitignore`. NO arrastres los archivos en la web de
GitHub: podrías subir la clave o los datos.

    git init
    git add .
    git status        <- no deben aparecer secrets.toml, .db, .json ni photos
    git commit -m "School Match"
    (luego sigue las órdenes que muestra GitHub para hacer "push")

## 4. Streamlit Community Cloud
1. En https://share.streamlit.io pulsa "Create app" y elige el repositorio,
   la rama y `app.py`.
2. En "Advanced settings" elige Python 3.12 y pega en "Secrets" TODO el
   contenido de `.streamlit\secrets.toml`.
3. Despliega.
4. Una app de un repositorio privado empieza siendo privada. Para que entren
   los alumnos, hazla pública en los ajustes de compartir. El código sigue
   privado, y para registrarse hace falta el school code.

## Cosas que conviene saber
- La app se duerme tras 12 horas sin visitas; cualquiera puede despertarla
  con el botón. Ábrela antes de una prueba o presentación.
- Cuota gratuita de Firestore: 50.000 lecturas y 20.000 escrituras al día, y
  10 GiB de descarga al mes. Cada pantalla usa unas 3 lecturas (una más por
  cada 400 partidas). Mira el uso en la consola durante las pruebas.
- Copia de seguridad (no es automática): `python firebase_tools.py backup`
  una vez por semana. El archivo incluye datos privados.
- PIN del profesor olvidado: `python firebase_tools.py reset-teacher`
- Si pierdes o publicas la clave por error, bórrala en Google Cloud
  (cuentas de servicio) y genera otra.
- Cambios en el código: haz "push" a GitHub y la web se actualiza.

## Presentación sin internet
    python -m streamlit run app.py -- --demo
Funciona en tu PC con datos de ejemplo y no toca Firebase.
