import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

project = 'graph_algorithm_visualizer'
copyright = '2025, Andrei Kononovich'
author = 'Andrei Kononovich'
release = '1.0'


extensions = [
    'sphinx.ext.autodoc',
]

templates_path = ['_templates']
exclude_patterns = []

language = 'ru'

html_theme = 'sphinx_rtd_theme'
html_static_path = ['_static']
