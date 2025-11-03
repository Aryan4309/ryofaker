"""
RyoFaker Jupyter/IPython Integration
=====================================

Magic commands for interactive data generation in Jupyter notebooks.

Installation:
    Load the extension:
    
    %load_ext ryofaker.contrib.jupyter.magic

Usage:
    %%ryofaker users 100
    name: name
    email: email
    age: random_int min=18 max=80
"""

__all__ = ("magic",)
