"""Sandboxed Python execution for mathematical operations."""

import ast
import subprocess
import sys
from typing import Tuple


# Allowed imports for mathematical operations
ALLOWED_MODULES = {
    'math', 'numpy', 'sympy', 'scipy', 'pandas', 'matplotlib',
    'statistics', 'fractions', 'decimal', 'cmath', 'array',
}

# Forbidden built-in functions
FORBIDDEN_BUILTINS = {
    'open', 'exec', 'eval', '__import__', 'compile',
    'input', 'raw_input', 'file',
}


def is_safe_code(code: str) -> Tuple[bool, str]:
    """Check if code is safe to execute.
    
    Args:
        code: Python code to check
        
    Returns:
        (is_safe, error_message)
    """
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return False, f"Syntax error: {e}"
    
    for node in ast.walk(tree):
        # Check imports
        if isinstance(node, ast.Import):
            for alias in node.names:
                module = alias.name.split('.')[0]
                if module not in ALLOWED_MODULES:
                    return False, f"Import not allowed: {module}"
        
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                module = node.module.split('.')[0]
                if module not in ALLOWED_MODULES:
                    return False, f"Import not allowed: {node.module}"
        
        # Check for forbidden builtins
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                if node.func.id in FORBIDDEN_BUILTINS:
                    return False, f"Function not allowed: {node.func.id}"
        
        # Check for dunder attribute access
        elif isinstance(node, ast.Attribute):
            if node.attr.startswith('_'):
                return False, f"Dunder attribute access not allowed: {node.attr}"
    
    return True, ""


def run_python(code: str, timeout: int = 20) -> Tuple[bool, str]:
    """Execute Python code in a sandboxed subprocess.
    
    Args:
        code: Python code to execute
        timeout: Maximum execution time in seconds
        
    Returns:
        (success, output)
    """
    is_safe, error = is_safe_code(code)
    if not is_safe:
        return False, f"Code rejected: {error}"
    
    try:
        result = subprocess.run(
            [sys.executable, '-c', code],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        
        output = result.stdout or result.stderr
        success = result.returncode == 0
        
        # Limit output size
        return success, output[:2000]
    except subprocess.TimeoutExpired:
        return False, f"Execution timeout (>{timeout}s)"
    except Exception as e:
        return False, f"Execution error: {e}"


def check_answer_equivalence(student_answer: str, correct_answer: str) -> bool:
    """Check if two mathematical answers are equivalent using SymPy.
    
    Args:
        student_answer: Student's answer
        correct_answer: Correct answer
        
    Returns:
        True if answers are mathematically equivalent
    """
    try:
        from sympy import sympify, simplify
        from sympy.core.sympify import SympifyError
        
        try:
            student_expr = sympify(student_answer)
            correct_expr = sympify(correct_answer)
            
            # Check if they're equal after simplification
            diff = simplify(student_expr - correct_expr)
            return diff == 0
        except (SympifyError, TypeError):
            return False
    except ImportError:
        return student_answer.strip() == correct_answer.strip()

