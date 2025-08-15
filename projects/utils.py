import nbformat
from nbconvert import HTMLExporter
import os
from django.conf import settings

def convert_ipynb_to_html(file_path):
    abs_path = os.path.join(settings.MEDIA_ROOT, file_path)
    if not os.path.exists(abs_path):
        return None
        
    with open(abs_path, 'r', encoding='utf-8') as f:
        nb = nbformat.read(f, as_version=4)
        html_exporter = HTMLExporter()
        (body, resources) = html_exporter.from_notebook_node(nb)
        return body