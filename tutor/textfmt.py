"""LaTeX and text formatting utilities."""

import re


def normalize_latex(text: str) -> str:
    """Normalize LaTeX delimiters to Streamlit-compatible format.
    
    Converts \(...\) to $...$ and \[...\] to $$...$$ for Markdown rendering.
    """
    if not text:
        return text
    
    # Replace \[...\] with $$...$$
    text = re.sub(r'\\\[(.*?)\\\]', r'$$\1$$', text, flags=re.DOTALL)
    
    # Replace \(...\) with $...$
    text = re.sub(r'\\\((.*?)\\\)', r'$\1$', text, flags=re.DOTALL)
    
    return text


def repair_latex_escapes(text: str) -> str:
    """Repair common LaTeX escape issues from JSON parsing.
    
    Handles cases where JSON parsing corrupts LaTeX commands like:
    - \\text -> \text (tab character issue)
    - \\frac -> \frac
    - \\begin -> \begin
    """
    if not text:
        return text
    
    # Fix common LaTeX commands that get corrupted by JSON parsing
    repairs = {
        r'\text': r'\\text',
        r'\frac': r'\\frac',
        r'\begin': r'\\begin',
        r'\end': r'\\end',
        r'\right': r'\\right',
        r'\left': r'\\left',
        r'\boxed': r'\\boxed',
    }
    
    for broken, fixed in repairs.items():
        text = text.replace(broken, fixed)
    
    return text

