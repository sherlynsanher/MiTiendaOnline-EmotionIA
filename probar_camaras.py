from pygrabber.dshow_graph import FilterGraph

graph = FilterGraph()
camaras = graph.get_input_devices()

print("CAMARAS DETECTADAS:\n")

for i, nombre in enumerate(camaras):
    print(i, "-", nombre)