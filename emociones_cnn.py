#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Identificador de emociones con aprendizaje automático y una red neuronal
convolucional (CNN) programada desde cero con NumPy.

Fundamentos de Inteligencia Artificial - Universidad Tecnológica de Puebla

Usa el archivo .zip exportado de Machine Learning for Kids
(proyecto "Identificador de Emociones").

Instalación (una sola vez):
    pip install numpy scikit-learn scikit-image pillow matplotlib
    pip install opencv-python        # solo para el modo "camara"

Uso:
    python emociones_cnn.py descargar --zip Identificador_de_Emociones_1.zip
    python emociones_cnn.py entrenar --zip Identificador_de_Emociones_1.zip --imagenes imagenes_descargadas
    python emociones_cnn.py capturar --emocion Feliz            (toma fotos con la cámara)
    python emociones_cnn.py entrenar --zip Identificador_de_Emociones_1.zip --mis-imagenes mis_imagenes
    python emociones_cnn.py evaluar --carpeta prueba_imagenes   (mide con fotos nunca vistas)
    python emociones_cnn.py predecir --imagen mi_foto.jpg
    python emociones_cnn.py camara
"""
import argparse
import io
import json
import os
import zipfile

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv
from PIL import Image

ETIQUETAS = ['Feliz', 'Sorprendido', 'Neutral', 'Triste', 'Enojado']
# Nivel de interés del Producto No. 1 (tienda en línea)
INTERES = {'Feliz': 5, 'Sorprendido': 4, 'Neutral': 3, 'Triste': 2, 'Enojado': 1}
NEGATIVAS = [3, 4]            # Triste y Enojado = señal de afecto negativo
ALTO, ANCHO = 48, 64          # tamaño de imagen que recibe la red
MODELO = 'modelo_cnn.npz'
MENSAJE_CAMARA = ('No se pudo obtener imagen de la cámara. Cierra otros programas que la usen '
                  '(Teams, Zoom, el navegador con la tienda abierta) y revisa en Configuración > Privacidad > '
                  'Cámara que las aplicaciones de escritorio tengan permiso.')


# ----------------------------------------------------------------------
# 1. CARGA Y PREPARACIÓN DE DATOS
# ----------------------------------------------------------------------
def recortar_rostro(img):
    """
    Busca el rostro más grande y lo recorta con un pequeño margen.
    Si no encuentra un rostro, conserva la imagen original.
    """
    import cv2

    imagen = img.convert('RGB')
    arreglo = np.asarray(imagen)
    gris = cv2.cvtColor(arreglo, cv2.COLOR_RGB2GRAY)
    gris = cv2.equalizeHist(gris)

    ruta = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    detector = cv2.CascadeClassifier(ruta)

    rostros = detector.detectMultiScale(
        gris,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )

    if len(rostros) == 0:
        return imagen

    x, y, w, h = max(rostros, key=lambda r: r[2] * r[3])

    # Agregar margen para no cortar partes del rostro
    margen_x = int(w * 0.20)
    margen_y = int(h * 0.20)

    x1 = max(0, x - margen_x)
    y1 = max(0, y - margen_y)
    x2 = min(arreglo.shape[1], x + w + margen_x)
    y2 = min(arreglo.shape[0], y + h + margen_y)

    return imagen.crop((x1, y1, x2, y2))


def preparar_imagen(img):
    """
    Detecta y recorta el rostro.
    Después convierte la imagen a escala de grises de 48x64.
    """
    img = recortar_rostro(img)
    g = img.convert('L').resize((ANCHO, ALTO), Image.LANCZOS)
    return np.asarray(g, dtype=np.float32) / 255.0


def cargar_zip(ruta_zip, carpeta_extra=None):
    """Lee training.json y las imágenes guardadas dentro del zip.

    Machine Learning for Kids solo guarda dentro del zip las fotos tomadas
    con la cámara (isstored = True); las demás son enlaces de internet y se
    omiten porque no están en el archivo. Si se indica `carpeta_extra` (creada
    con el modo "descargar"), también se usan esas imágenes (<id>.jpg).
    """
    X, y, ids = [], [], []
    with zipfile.ZipFile(ruta_zip) as z:
        registros = json.loads(z.read('training.json'))
        for r in registros:
            if r.get('isstored'):
                img = Image.open(io.BytesIO(z.read('images/%d.jpg' % r['id'])))
            else:
                ruta = os.path.join(carpeta_extra or '', '%d.jpg' % r['id'])
                if not carpeta_extra or not os.path.exists(ruta):
                    continue
                img = Image.open(ruta)
            X.append(preparar_imagen(img))
            y.append(ETIQUETAS.index(r['label']))
            ids.append(r['id'])
    print('Registros en el zip: %d | imágenes usadas: %d' % (len(registros), len(X)))
    return np.stack(X), np.array(y), np.array(ids)


EXTENSIONES = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')


def cargar_carpetas(carpeta):
    """Lee imágenes propias organizadas en subcarpetas con el nombre de la emoción:
        carpeta/Feliz/*.jpg, carpeta/Sorprendido/*.jpg, carpeta/Neutral/*.jpg,
        carpeta/Triste/*.jpg, carpeta/Enojado/*.jpg
    """
    X, y = [], []
    for i, emocion in enumerate(ETIQUETAS):
        sub = os.path.join(carpeta, emocion)
        if not os.path.isdir(sub):
            continue
        for nombre in sorted(os.listdir(sub)):
            if nombre.lower().endswith(EXTENSIONES):
                try:
                    X.append(preparar_imagen(Image.open(os.path.join(sub, nombre))))
                    y.append(i)
                except Exception as e:
                    print('  se omitió %s/%s (%s)' % (emocion, nombre, str(e)[:50]))
    if not X:
        raise SystemExit('No se encontraron imágenes en "%s". Debe tener subcarpetas: %s' %
                         (carpeta, ', '.join(ETIQUETAS)))
    print('Imágenes propias cargadas desde "%s": %d' % (carpeta, len(X)))
    return np.stack(X), np.array(y)


def estandarizar(X):
    """(N,H,W) -> (N,1,H,W) con media 0 y desviación 1 por imagen."""
    X = X.reshape(len(X), 1, *X.shape[-2:]).astype(np.float64)
    m = X.mean((2, 3), keepdims=True)
    s = X.std((2, 3), keepdims=True) + 1e-6
    return (X - m) / s


# ----------------------------------------------------------------------
# 2. RED NEURONAL CONVOLUCIONAL (NumPy)
#    Entrada -> Conv(8)+ReLU -> MaxPool -> Conv(16)+ReLU -> MaxPool
#            -> Dropout -> Densa(5) -> Softmax
# ----------------------------------------------------------------------
def conv_adelante(x, W, b):
    ventanas = swv(x, (3, 3), axis=(2, 3))                     # N,C,H',W',3,3
    salida = np.einsum('nchwij,fcij->nfhw', ventanas, W, optimize=True)
    return salida + b[None, :, None, None], ventanas


def conv_atras(dsal, ventanas, W):
    dW = np.einsum('nfhw,nchwij->fcij', dsal, ventanas, optimize=True)
    db = dsal.sum((0, 2, 3))
    pad = np.pad(dsal, ((0, 0), (0, 0), (2, 2), (2, 2)))
    vp = swv(pad, (3, 3), axis=(2, 3))
    dx = np.einsum('nfhwij,fcij->nchw', vp, W[:, :, ::-1, ::-1], optimize=True)
    return dx, dW, db


def pool_adelante(x):
    N, C, H, W = x.shape
    h2, w2 = H // 2, W // 2
    xr = x[:, :, :h2 * 2, :w2 * 2].reshape(N, C, h2, 2, w2, 2)
    sal = xr.max((3, 5))
    mascara = (xr == sal[:, :, :, None, :, None])
    mascara = mascara / mascara.sum((3, 5), keepdims=True)
    return sal, (mascara, x.shape)


def pool_atras(d, cache):
    mascara, forma = cache
    N, C, h2, w2 = d.shape
    dx = np.zeros(forma, dtype=d.dtype)
    dx[:, :, :h2 * 2, :w2 * 2] = (mascara * d[:, :, :, None, :, None]).reshape(N, C, h2 * 2, w2 * 2)
    return dx


class CNN:
    def __init__(self, n_clases=5, f1=8, f2=16, semilla=0, dropout=0.4):
        self.r = np.random.RandomState(semilla)
        self.dropout = dropout
        r = self.r
        h, w = ALTO, ANCHO
        h, w = (h - 2) // 2, (w - 2) // 2
        h, w = (h - 2) // 2, (w - 2) // 2
        n_plano = f2 * h * w
        self.p = {
            'W1': r.randn(f1, 1, 3, 3) * np.sqrt(2 / 9), 'b1': np.zeros(f1),
            'W2': r.randn(f2, f1, 3, 3) * np.sqrt(2 / (9 * f1)), 'b2': np.zeros(f2),
            'W3': r.randn(n_plano, n_clases) * np.sqrt(1 / n_plano), 'b3': np.zeros(n_clases),
        }
        self.m = {k: np.zeros_like(v) for k, v in self.p.items()}   # Adam
        self.v = {k: np.zeros_like(v) for k, v in self.p.items()}
        self.t = 0

    def adelante(self, x, entrenando=False):
        p = self.p
        z1, w1 = conv_adelante(x, p['W1'], p['b1'])
        a1 = np.maximum(z1, 0)
        q1, c1 = pool_adelante(a1)
        z2, w2 = conv_adelante(q1, p['W2'], p['b2'])
        a2 = np.maximum(z2, 0)
        q2, c2 = pool_adelante(a2)
        plano = q2.reshape(len(x), -1)
        if entrenando:
            dm = (self.r.rand(*plano.shape) > self.dropout) / (1 - self.dropout)
            plano = plano * dm
        else:
            dm = None
        logits = plano @ p['W3'] + p['b3']
        return logits, (w1, z1, c1, q1, w2, z2, c2, q2.shape, plano, dm, x.shape)

    def perdida_y_gradientes(self, x, y, l2=1e-3, pesos=None):
        logits, ca = self.adelante(x, True)
        w1, z1, c1, q1, w2, z2, c2, q2s, plano, dm, xs = ca
        e = np.exp(logits - logits.max(1, keepdims=True))
        P = e / e.sum(1, keepdims=True)
        n = len(y)
        w = np.ones(n) if pesos is None else pesos[y]          # peso por clase (balanceo)
        perdida = (-np.log(P[np.arange(n), y] + 1e-12) * w).mean()
        d = P.copy()
        d[np.arange(n), y] -= 1
        d = d * w[:, None] / n
        g = {'W3': plano.T @ d + l2 * self.p['W3'], 'b3': d.sum(0)}
        dplano = (d @ self.p['W3'].T) * dm
        dz2 = pool_atras(dplano.reshape(q2s), c2) * (z2 > 0)
        dq1, g['W2'], g['b2'] = conv_atras(dz2, w2, self.p['W2'])
        g['W2'] = g['W2'] + l2 * self.p['W2']
        dz1 = pool_atras(dq1, c1) * (z1 > 0)
        _, g['W1'], g['b1'] = conv_atras(dz1, w1, self.p['W1'])
        g['W1'] = g['W1'] + l2 * self.p['W1']
        return perdida, g

    def paso_adam(self, g, lr=2e-3, b1=0.9, b2=0.999):
        self.t += 1
        for k in self.p:
            self.m[k] = b1 * self.m[k] + (1 - b1) * g[k]
            self.v[k] = b2 * self.v[k] + (1 - b2) * g[k] ** 2
            mh = self.m[k] / (1 - b1 ** self.t)
            vh = self.v[k] / (1 - b2 ** self.t)
            self.p[k] -= lr * mh / (np.sqrt(vh) + 1e-8)

    def probabilidades(self, x):
        logits, _ = self.adelante(x)
        e = np.exp(logits - logits.max(1, keepdims=True))
        return e / e.sum(1, keepdims=True)

    def guardar(self, ruta=MODELO):
        np.savez(ruta, **self.p)

    @classmethod
    def cargar(cls, ruta=MODELO):
        m = cls()
        datos = np.load(ruta)
        m.p = {k: datos[k] for k in datos.files}
        return m


def aumentar(x, r):
    """Aumento de datos: reflejo, desplazamiento, brillo/contraste y ruido."""
    sal = np.empty_like(x)
    for i in range(len(x)):
        im = x[i, 0]
        if r.rand() < 0.5:
            im = im[:, ::-1]
        im = np.roll(np.roll(im, r.randint(-4, 5), 0), r.randint(-5, 6), 1)
        im = (im - im.mean()) * r.uniform(0.75, 1.25) + im.mean() + r.uniform(-0.1, 0.1)
        sal[i, 0] = im + r.randn(*im.shape) * 0.02
    return sal


def entrenar_cnn(Xtr, ytr, epocas=80, lote=16, lr=2e-3, semilla=0, Xva=None, yva=None, verbose=False,
                 balancear=True):
    modelo = CNN(semilla=semilla)
    pesos = None
    if balancear:   # las clases con menos fotos pesan más, para que no domine la más numerosa
        cuenta = np.bincount(ytr, minlength=len(ETIQUETAS)).astype(float)
        pesos = np.where(cuenta > 0, len(ytr) / (len(ETIQUETAS) * np.maximum(cuenta, 1)), 0.0)
    r = np.random.RandomState(semilla + 100)
    hist = []
    for ep in range(epocas):
        orden = r.permutation(len(Xtr))
        perdidas = []
        for i in range(0, len(orden), lote):
            b = orden[i:i + lote]
            L, g = modelo.perdida_y_gradientes(aumentar(Xtr[b], r), ytr[b], pesos=pesos)
            modelo.paso_adam(g, lr)
            perdidas.append(L)
        reg = {'epoca': ep + 1, 'perdida': float(np.mean(perdidas)),
               'acc_entrenamiento': float((modelo.probabilidades(Xtr).argmax(1) == ytr).mean())}
        if Xva is not None:
            reg['acc_validacion'] = float((modelo.probabilidades(Xva).argmax(1) == yva).mean())
        hist.append(reg)
        if verbose and (ep + 1) % 10 == 0:
            print('  época %3d  pérdida %.3f  acc. entrenamiento %.2f' % (ep + 1, reg['perdida'], reg['acc_entrenamiento']))
    return modelo, hist


# ----------------------------------------------------------------------
# 3. MODELOS DE APRENDIZAJE AUTOMÁTICO CLÁSICO (scikit-learn)
# ----------------------------------------------------------------------
def modelos_clasicos():
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.neural_network import MLPClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.svm import SVC
    return {
        'HOG + KNN (k=3)': ('hog', lambda: make_pipeline(StandardScaler(), KNeighborsClassifier(3))),
        'HOG + SVM (RBF)': ('hog', lambda: make_pipeline(StandardScaler(), SVC(C=10, gamma='scale'))),
        'HOG + Random Forest': ('hog', lambda: RandomForestClassifier(300, random_state=0)),
        'Red neuronal densa (MLP)': ('pix', lambda: make_pipeline(
            StandardScaler(), MLPClassifier((64,), alpha=1e-2, max_iter=800, random_state=0))),
    }


def caracteristicas(X):
    from skimage.feature import hog
    H = np.stack([hog(im, orientations=9, pixels_per_cell=(8, 8), cells_per_block=(2, 2)) for im in X])
    P = np.stack([np.asarray(Image.fromarray((im * 255).astype('uint8')).resize((32, 24)),
                             dtype=float).ravel() / 255 for im in X])
    return {'hog': H, 'pix': P}


# ----------------------------------------------------------------------
# 4. ENTRENAR Y EVALUAR
# ----------------------------------------------------------------------
def modo_entrenar(args):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from sklearn.metrics import confusion_matrix, f1_score
    from sklearn.model_selection import RepeatedStratifiedKFold

    os.makedirs(args.salida, exist_ok=True)
    X, y, ids = cargar_zip(args.zip, args.imagenes)
    if args.mis_imagenes:
        Xp, yp = cargar_carpetas(args.mis_imagenes)
        X, y = np.concatenate([X, Xp]), np.concatenate([y, yp])
    if len(X) < 25 or np.bincount(y, minlength=5).min() < 5:
        raise SystemExit('Se necesitan al menos 5 imágenes por emoción para la validación cruzada.')
    print('Imágenes por emoción:', dict(zip(ETIQUETAS, np.bincount(y, minlength=5).tolist())))
    Xn = estandarizar(X)
    F = caracteristicas(X)
    clasicos = modelos_clasicos()

    nombres = ['Azar (clase mayoritaria)'] + list(clasicos) + ['CNN (2 conv + pooling)']
    pred = {n: np.full((args.repeticiones, len(y)), -1) for n in nombres}
    hist_ejemplo = None

    print('\nValidación cruzada estratificada de 5 particiones x %d repeticiones' % args.repeticiones)
    rskf = RepeatedStratifiedKFold(n_splits=5, n_repeats=args.repeticiones, random_state=42)
    for k, (tr, te) in enumerate(rskf.split(Xn, y)):
        rep = k // 5
        pred['Azar (clase mayoritaria)'][rep, te] = np.bincount(y[tr]).argmax()
        for n, (tipo, fabrica) in clasicos.items():
            m = fabrica().fit(F[tipo][tr], y[tr])
            pred[n][rep, te] = m.predict(F[tipo][te])
        cnn, h = entrenar_cnn(Xn[tr], y[tr], epocas=args.epocas, semilla=k, Xva=Xn[te], yva=y[te])
        pred['CNN (2 conv + pooling)'][rep, te] = cnn.probabilidades(Xn[te]).argmax(1)
        if k == 0:
            hist_ejemplo = h
        print('  partición %d/%d lista' % (k + 1, 5 * args.repeticiones))

    es_neg = np.isin(y, NEGATIVAS).astype(int)
    print('\n%-28s %-18s %-8s %s' % ('Modelo', 'Exactitud 5 clases', 'F1', 'Exactitud afecto negativo'))
    resumen = {}
    for n in nombres:
        acc = [(pred[n][r] == y).mean() for r in range(args.repeticiones)]
        f1 = [f1_score(y, pred[n][r], average='macro') for r in range(args.repeticiones)]
        acb = [(np.isin(pred[n][r], NEGATIVAS).astype(int) == es_neg).mean() for r in range(args.repeticiones)]
        resumen[n] = {'acc': float(np.mean(acc)), 'f1': float(np.mean(f1)), 'acc_binaria': float(np.mean(acb))}
        print('%-28s %5.1f%% ± %-8.1f %-8.2f %5.1f%%' % (n, 100 * np.mean(acc), 100 * np.std(acc),
                                                         np.mean(f1), 100 * np.mean(acb)))

    # Matriz de confusión de la CNN (repetición 0)
    cm = confusion_matrix(y, pred['CNN (2 conv + pooling)'][0], labels=range(5))
    print('\nMatriz de confusión de la CNN (filas = real, columnas = predicha):')
    print('            ' + ' '.join('%-11s' % e[:10] for e in ETIQUETAS))
    for i, e in enumerate(ETIQUETAS):
        print('%-11s ' % e + ' '.join('%-11d' % v for v in cm[i]))

    # Figuras
    fig, ax = plt.subplots(figsize=(5, 4.2))
    ax.imshow(cm, cmap='Blues')
    for i in range(5):
        for j in range(5):
            ax.text(j, i, cm[i, j], ha='center', va='center')
    ax.set_xticks(range(5)); ax.set_xticklabels(ETIQUETAS, rotation=35, ha='right')
    ax.set_yticks(range(5)); ax.set_yticklabels(ETIQUETAS)
    ax.set_xlabel('Predicha'); ax.set_ylabel('Real'); ax.set_title('Matriz de confusión (CNN)')
    fig.tight_layout(); fig.savefig(os.path.join(args.salida, 'matriz_confusion.png'), dpi=150); plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(9, 3.4))
    axs[0].plot([h['perdida'] for h in hist_ejemplo]); axs[0].set_title('Pérdida'); axs[0].set_xlabel('Época')
    axs[1].plot([100 * h['acc_entrenamiento'] for h in hist_ejemplo], label='Entrenamiento')
    axs[1].plot([100 * h['acc_validacion'] for h in hist_ejemplo], label='Validación')
    axs[1].set_title('Exactitud (%)'); axs[1].set_xlabel('Época'); axs[1].legend()
    fig.tight_layout(); fig.savefig(os.path.join(args.salida, 'curvas_cnn.png'), dpi=150); plt.close(fig)

    # Modelo final con todas las imágenes, para predecir después
    print('\nEntrenando el modelo final con todas las imágenes...')
    final, _ = entrenar_cnn(Xn, y, epocas=args.epocas, semilla=123, verbose=True)
    ruta_modelo = os.path.join(args.salida, MODELO)
    final.guardar(ruta_modelo)
    with open(os.path.join(args.salida, 'resultados.json'), 'w', encoding='utf-8') as f:
        json.dump(resumen, f, ensure_ascii=False, indent=2)
    print('\nListo. Archivos en "%s": %s, matriz_confusion.png, curvas_cnn.png, resultados.json' %
          (args.salida, MODELO))


# ----------------------------------------------------------------------
# 4b. DESCARGAR LAS IMÁGENES DE INTERNET DEL PROYECTO
# ----------------------------------------------------------------------
def modo_descargar(args):
    """Descarga las imágenes cuyo registro es un enlace de internet.

    Requiere conexión a internet. Algunos enlaces pueden haber dejado de
    funcionar; esas imágenes simplemente se omiten.
    """
    import urllib.request
    os.makedirs(args.carpeta, exist_ok=True)
    with zipfile.ZipFile(args.zip) as z:
        registros = json.loads(z.read('training.json'))
    pendientes = [r for r in registros if not r.get('isstored')]
    ok = fallos = 0
    for k, r in enumerate(pendientes, 1):
        destino = os.path.join(args.carpeta, '%d.jpg' % r['id'])
        if os.path.exists(destino):
            ok += 1
            continue
        try:
            req = urllib.request.Request(r['imageurl'], headers={'User-Agent': 'Mozilla/5.0'})
            datos = urllib.request.urlopen(req, timeout=15).read()
            Image.open(io.BytesIO(datos)).convert('RGB').save(destino, 'JPEG')
            ok += 1
        except Exception as e:
            fallos += 1
            print('  no se pudo descargar el registro %d (%s)' % (r['id'], str(e)[:60]))
        if k % 20 == 0:
            print('  %d/%d procesadas' % (k, len(pendientes)))
    print('Descargadas: %d | fallidas: %d | carpeta: %s' % (ok, fallos, args.carpeta))


# ----------------------------------------------------------------------
# 5. PREDICCIÓN CON EL MODELO ENTRENADO
# ----------------------------------------------------------------------
def clasificar(modelo, img_pil):
    x = estandarizar(preparar_imagen(img_pil)[None])
    p = modelo.probabilidades(x)[0]
    i = int(p.argmax())
    return ETIQUETAS[i], float(p[i]), p


def modo_predecir(args):
    modelo = CNN.cargar(args.modelo)
    etiqueta, conf, p = clasificar(modelo, Image.open(args.imagen))
    print('Emoción detectada: %s (%.0f %% de confianza)' % (etiqueta, 100 * conf))
    print('Nivel de interés (escala del Producto 1): %d' % INTERES[etiqueta])
    print('Señal de afecto negativo:', 'SÍ' if etiqueta in ('Triste', 'Enojado') else 'no')
    for e, v in zip(ETIQUETAS, p):
        print('  %-12s %5.1f %%' % (e, 100 * v))

def abrir_camara():
    import cv2
    import time

    # Seleccionar directamente la webcam integrada
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        cap.release()
        cap = cv2.VideoCapture(0, cv2.CAP_MSMF)

    if cap.isOpened():
        for _ in range(20):
            ok, frame = cap.read()

            if ok:
                print("Usando cámara: Integrated Webcam")
                return cap

            time.sleep(0.1)

    cap.release()
    print("No se pudo abrir la cámara integrada.")
    return None

def modo_capturar(args):
    """Toma fotos con la cámara y las guarda en mis_imagenes/<Emoción>/.

    ESPACIO = una foto | R = ráfaga de 10 fotos | Q = salir.
    """
    import time
    import cv2
    if args.emocion not in ETIQUETAS:
        raise SystemExit('La emoción debe ser una de: ' + ', '.join(ETIQUETAS))
    destino = os.path.join(args.carpeta, args.emocion)
    os.makedirs(destino, exist_ok=True)
    cap = abrir_camara()
    if cap is None:
        raise SystemExit(MENSAJE_CAMARA)
    total = len([f for f in os.listdir(destino) if f.lower().endswith(EXTENSIONES)])

    def guardar(frame):
        nonlocal total
        img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).resize((224, 168), Image.LANCZOS)
        img.save(os.path.join(destino, 'foto_%d.jpg' % int(time.time() * 1000)), quality=92)
        total += 1

    print('Emoción: %s | ESPACIO = foto | R = ráfaga de 10 | Q = salir' % args.emocion)
    rafaga = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        vista = frame.copy()
        cv2.putText(vista, '%s: %d fotos (ESPACIO / R / Q)' % (args.emocion, total), (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.imshow('Capturar imagenes', vista)
        tecla = cv2.waitKey(1) & 0xFF
        if tecla == ord('q'):
            break
        if tecla == ord(' '):
            guardar(frame)
        if tecla == ord('r'):
            rafaga = 10
        if rafaga > 0:
            guardar(frame)
            rafaga -= 1
            time.sleep(0.3)
    cap.release()
    cv2.destroyAllWindows()
    print('Total de fotos de "%s": %d (carpeta %s)' % (args.emocion, total, destino))


def modo_evaluar(args):
    """Mide el modelo guardado con fotos NUEVAS (que no se usaron para entrenar).

    Las fotos deben estar en subcarpetas por emoción, igual que mis_imagenes:
        prueba_imagenes/Feliz, prueba_imagenes/Triste, ...
    Lo ideal es tomarlas otro día, con otra luz o en otro lugar.
    """
    from sklearn.metrics import confusion_matrix
    modelo = CNN.cargar(args.modelo)
    X, y = cargar_carpetas(args.carpeta)
    pred = modelo.probabilidades(estandarizar(X)).argmax(1)
    print('\nExactitud con fotos nuevas: %.1f %% (%d fotos)' % (100 * (pred == y).mean(), len(y)))
    cm = confusion_matrix(y, pred, labels=range(5))
    print('\nMatriz de confusión (filas = real, columnas = predicha):')
    print('            ' + ' '.join('%-11s' % e[:10] for e in ETIQUETAS))
    for i, e in enumerate(ETIQUETAS):
        print('%-11s ' % e + ' '.join('%-11d' % v for v in cm[i]))
    print('\nAcierto por emoción y porcentaje de veces que el modelo la predice:')
    for i, e in enumerate(ETIQUETAS):
        n = cm[i].sum()
        print('  %-12s acierto %5s | predicha %4.0f %% de las veces' % (
            e, ('%.0f %%' % (100 * cm[i, i] / n)) if n else 's/d', 100 * (pred == i).mean()))
def modo_camara(args):
    import cv2

    modelo = CNN.cargar(args.modelo)

    ruta_detector = (
        cv2.data.haarcascades
        + 'haarcascade_frontalface_default.xml'
    )

    detector = cv2.CascadeClassifier(ruta_detector)

    if detector.empty():
        raise SystemExit("No se pudo cargar el detector facial.")

    cap = abrir_camara()

    if cap is None:
        raise SystemExit(MENSAJE_CAMARA)

    print("Sistema de reconocimiento iniciado.")
    print("Presiona Q para salir.")

    historial_predicciones = []

    try:
        while True:

            ok, frame = cap.read()

            if not ok:
                print("No se pudo leer la cámara.")
                break

            gris = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2GRAY
            )

            gris = cv2.equalizeHist(gris)

            rostros = detector.detectMultiScale(
                gris,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(60, 60)
            )

            if len(rostros) > 0:

                rostro_principal = max(
                    rostros,
                    key=lambda r: r[2] * r[3]
                )

                x, y, w, h = rostro_principal

                # Margen alrededor del rostro
                margen_x = int(w * 0.20)
                margen_y = int(h * 0.20)

                x1 = max(0, x - margen_x)
                y1 = max(0, y - margen_y)
                x2 = min(frame.shape[1], x + w + margen_x)
                y2 = min(frame.shape[0], y + h + margen_y)

                rostro = frame[y1:y2, x1:x2]

                if rostro.size > 0:

                    rostro_rgb = cv2.cvtColor(
                        rostro,
                        cv2.COLOR_BGR2RGB
                    )

                    imagen_rostro = Image.fromarray(rostro_rgb)

                    etiqueta, conf, probabilidades = clasificar(
                        modelo,
                        imagen_rostro
                    )

                    historial_predicciones.append(
                        probabilidades.copy()
                    )

                    if len(historial_predicciones) > 10:
                        historial_predicciones.pop(0)

                    promedio = np.mean(
                        historial_predicciones,
                        axis=0
                    )

                    indice = int(promedio.argmax())

                    etiqueta = ETIQUETAS[indice]
                    conf = float(promedio[indice])

                    cv2.rectangle(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0, 255, 0),
                        2
                    )

                    texto = "%s: %.1f%%" % (
                        etiqueta,
                        conf * 100
                    )

                    cv2.putText(
                        frame,
                        texto,
                        (x1, max(y1 - 10, 25)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 0),
                        2
                    )

            else:

                historial_predicciones = []

                cv2.putText(
                    frame,
                    "Buscando rostro...",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )

            cv2.imshow(
                "Reconocimiento de expresiones faciales",
                frame
            )

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='modo', required=True)
    e = sub.add_parser('entrenar', help='entrena, evalúa y guarda el modelo')
    e.add_argument('--zip', required=True, help='zip exportado de Machine Learning for Kids')
    e.add_argument('--imagenes', default=None, help='carpeta con las imágenes descargadas (opcional)')
    e.add_argument('--mis-imagenes', default=None, help='carpeta con tus fotos en subcarpetas por emoción (opcional)')
    e.add_argument('--salida', default='resultados', help='carpeta de salida')
    e.add_argument('--epocas', type=int, default=80)
    e.add_argument('--repeticiones', type=int, default=3)
    e.set_defaults(f=modo_entrenar)
    d = sub.add_parser('descargar', help='descarga las imágenes de internet del proyecto')
    d.add_argument('--zip', required=True)
    d.add_argument('--carpeta', default='imagenes_descargadas')
    d.set_defaults(f=modo_descargar)
    p = sub.add_parser('predecir', help='clasifica una imagen')
    p.add_argument('--imagen', required=True)
    p.add_argument('--modelo', default=os.path.join('resultados', MODELO))
    p.set_defaults(f=modo_predecir)
    cp = sub.add_parser('capturar', help='toma fotos con la cámara para ampliar el entrenamiento')
    cp.add_argument('--emocion', required=True, help=', '.join(ETIQUETAS))
    cp.add_argument('--carpeta', default='mis_imagenes')
    cp.set_defaults(f=modo_capturar)
    ev = sub.add_parser('evaluar', help='mide el modelo con fotos nuevas (carpeta por emoción)')
    ev.add_argument('--carpeta', default='prueba_imagenes')
    ev.add_argument('--modelo', default=os.path.join('resultados', MODELO))
    ev.set_defaults(f=modo_evaluar)
    c = sub.add_parser('camara', help='clasifica en vivo con la cámara web')
    c.add_argument('--modelo', default=os.path.join('resultados', MODELO))
    c.set_defaults(f=modo_camara)
    args = ap.parse_args()
    args.f(args)


if __name__ == '__main__':
    main()
