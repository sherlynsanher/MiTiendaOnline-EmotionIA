#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Busca fotos dañadas (negras, casi uniformes o muy oscuras) dentro de mis_imagenes
y las MUEVE (no las borra) a mis_imagenes_descartadas, conservando la subcarpeta.

Uso:
    python revisar_imagenes.py                    (revisa mis_imagenes y mueve las sospechosas)
    python revisar_imagenes.py --solo-listar      (solo muestra cuáles serían, sin mover nada)
    python revisar_imagenes.py --carpeta prueba_imagenes

Para deshacer, copia las fotos de vuelta desde la carpeta de descartadas.
"""
import argparse
import os
import shutil

import numpy as np
from PIL import Image

EXT = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--carpeta', default='mis_imagenes')
    ap.add_argument('--solo-listar', action='store_true')
    ap.add_argument('--brillo-min', type=float, default=20, help='brillo medio (0-255) por debajo del cual es muy oscura')
    ap.add_argument('--contraste-min', type=float, default=10, help='desviación estándar por debajo de la cual es casi uniforme')
    a = ap.parse_args()
    if not os.path.isdir(a.carpeta):
        raise SystemExit('No existe la carpeta "%s".' % a.carpeta)
    destino = a.carpeta.rstrip('/\\') + '_descartadas'
    total = malas = 0
    for emocion in sorted(os.listdir(a.carpeta)):
        sub = os.path.join(a.carpeta, emocion)
        if not os.path.isdir(sub):
            continue
        for nombre in sorted(os.listdir(sub)):
            if not nombre.lower().endswith(EXT):
                continue
            ruta = os.path.join(sub, nombre)
            try:
                g = np.asarray(Image.open(ruta).convert('L'), dtype=float)
            except Exception as e:
                print('No se pudo abrir %s/%s (%s)' % (emocion, nombre, str(e)[:40]))
                continue
            total += 1
            if g.mean() < a.brillo_min or g.std() < a.contraste_min:
                malas += 1
                print('SOSPECHOSA  %s/%s  (brillo %.0f, contraste %.0f)' % (emocion, nombre, g.mean(), g.std()))
                if not a.solo_listar:
                    os.makedirs(os.path.join(destino, emocion), exist_ok=True)
                    shutil.move(ruta, os.path.join(destino, emocion, nombre))
    print('\nRevisadas: %d | sospechosas: %d' % (total, malas))
    if malas and not a.solo_listar:
        print('Movidas a "%s". Ábrelas para confirmar; si alguna estaba bien, cópiala de vuelta.' % destino)


if __name__ == '__main__':
    main()
