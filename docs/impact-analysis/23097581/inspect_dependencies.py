#!/usr/bin/env python3
"""Read-only, reproducible impact-analysis evidence for the legacy baseline.

This script does not import Django or modify application files. Run with
--mode static, history, or templates. Screenshots show its actual terminal output.
"""
import argparse
import ast
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
BASELINE = '3d58b3077520bdec4b0a13905119274adba012d1'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True)


def source(path):
    return git('show', BASELINE + ':' + path)


def static():
    print('TOOL 1: Python standard-library AST (static source inspection)')
    print('Baseline: ' + BASELINE)
    print('No Django imports or application execution. Call names are syntactic.')
    print()
    for path, classes in [('crime/forms.py', ['CrimeCreateForm', 'CrimeUpdateForm']),
                          ('crime/models.py', ['Crime'])]:
        tree = ast.parse(source(path), filename=path)
        for cls in tree.body:
            if isinstance(cls, ast.ClassDef) and cls.name in classes:
                for stmt in cls.body:
                    if isinstance(stmt, ast.Assign) and any(
                            isinstance(t, ast.Name) and t.id in ('lat', 'lng')
                            for t in stmt.targets):
                        name = stmt.targets[0].id
                        print(f'{path}:{stmt.lineno} {cls.name}.{name}')
                        print('  ' + ast.unparse(stmt.value))
    tree = ast.parse(source('crime/views.py'))
    for fn in tree.body:
        if isinstance(fn, ast.FunctionDef) and fn.name in ('create', 'update'):
            print(f'crime/views.py:{fn.lineno} {fn.name}()')
            for call in sorted((n for n in ast.walk(fn) if isinstance(n, ast.Call)),
                               key=lambda n: n.lineno):
                label = ast.unparse(call.func)
                if label in ('form_class', 'form.is_valid', 'form.save', 'crime.save'):
                    print(f'  L{call.lineno}: {ast.unparse(call)}')
    print('Interpretation: both forms declare hidden FloatFields with no range bounds;')
    print('both public views check is_valid() before saving. This is not a runtime test.')


def history():
    paths = ['crime/forms.py', 'crime/views.py', 'templates/crime/create.html',
             'templates/crime/update.html', 'crime/templates/crime/create.html',
             'crime/templates/crime/update.html']
    print('TOOL 2: Git history (raw git output follows)')
    print('Baseline: ' + BASELINE)
    print('$ git log -3 --format="%h %ad %s" --date=short --name-status BASELINE -- PATHS')
    print(git('log', '-3', '--format=%h %ad %s', '--date=short', '--name-status',
              BASELINE, '--', *paths), end='')
    print('Interpretation: 75bb85f changed both project-level map templates together.')
    print('Co-change suggests a joint check; it does not prove a runtime dependency.')


def templates():
    print('TOOL 3: Git grep (text search of the same baseline)')
    print('Baseline: ' + BASELINE)
    print('$ git grep -n -E PATTERN BASELINE -- PATHS')
    patterns = [
        (r'getElementById\("id_(lat|lng)"\)|form\.(lat|lng)',
         ['templates/crime/create.html', 'templates/crime/update.html',
          'crime/templates/crime/create.html', 'crime/templates/crime/update.html']),
        (r'loaders\.(filesystem|app_directories)|TEMPLATE_DIRS =|settings.TEMPLATE_DIRS =',
         ['settings_default.py', 'crime/tests/create_tests.py', 'crime/tests/update_tests.py'])]
    for pattern, paths in patterns:
        out = git('grep', '-n', '-E', pattern, BASELINE, '--', *paths)
        print(out.replace(BASELINE + ':', ''), end='')
    print('Interpretation: both template locations contain the hidden form fields;')
    print('test setup clears TEMPLATE_DIRS, so app-local templates also need checks.')
    print('Search results show references, not a completed browser/rendering test.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=['static', 'history', 'templates'], required=True)
    args = parser.parse_args()
    {'static': static, 'history': history, 'templates': templates}[args.mode]()
