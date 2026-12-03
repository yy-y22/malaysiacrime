#!/usr/bin/env python2
"""Deterministic Python 2 AST inventory of a Git snapshot; never imports app code.

Records syntax, not a resolved Django call graph. Dynamic dispatch, wildcard
imports and template selection require explicit manual verification.
"""
from __future__ import print_function
import ast
import json
import subprocess
import sys

BASELINE = '3d58b3077520bdec4b0a13905119274adba012d1'


def git(*args):
    return subprocess.check_output(['git'] + list(args))


def name(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return name(node.value) + '.' + node.attr
    return '<dynamic>'


class Inventory(ast.NodeVisitor):
    def __init__(self):
        self.scope = []
        self.rows = []

    def record(self, kind, node, value, **extra):
        row = dict(kind=kind, line=node.lineno,
                   scope='.'.join(self.scope) or '<module>', value=value)
        row.update(extra)
        self.rows.append(row)

    def visit_Import(self, node):
        for alias in node.names:
            self.record('import', node, alias.name, alias=alias.asname)

    def visit_ImportFrom(self, node):
        for alias in node.names:
            self.record('from_import', node, (node.module or '') + '.' + alias.name,
                        alias=alias.asname, relative_level=node.level)

    def visit_FunctionDef(self, node):
        self.record('function', node, node.name)
        self.scope.append(node.name)
        self.generic_visit(node)
        self.scope.pop()

    def visit_ClassDef(self, node):
        self.record('class', node, node.name)
        for base in node.bases:
            self.record('inherits', node, name(base))
        self.scope.append(node.name)
        self.generic_visit(node)
        self.scope.pop()

    def visit_Call(self, node):
        self.record('call_syntax', node, name(node.func))
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        self.record('except_syntax', node, name(node.type))
        self.generic_visit(node)

    def visit_Str(self, node):
        if any(token in node.s for token in ('monitor', 'TEMPLATE_', 'send_all', 'context_processors.request')):
            self.record('relevant_string', node, node.s)


def analyse():
    result = dict(snapshot=BASELINE, python=sys.version.split()[0], files={})
    for path in sorted(git('ls-tree', '-r', '--name-only', BASELINE).splitlines()):
        if not path.endswith('.py'):
            continue
        source = git('show', BASELINE + ':' + path)
        inventory = Inventory()
        inventory.visit(ast.parse(source, filename=path))
        result['files'][path] = sorted(inventory.rows, key=lambda row: (row['line'], row['kind'], row['value']))
    return result


def main():
    result = analyse()
    if '--json' in sys.argv:
        print(json.dumps(result, indent=2, sort_keys=True, separators=(',', ': ')))
        return
    print('STATIC ANALYSIS: Python 2.7 ast (custom deterministic extractor)')
    print('Snapshot: ' + result['snapshot'])
    print('Python: ' + result['python'])
    print('Parsed Python files: %s; parse errors: 0' % len(result['files']))
    print('Call syntax is NOT proof of a resolved runtime dependency.')
    print('Wildcard imports and string/template links require manual tracing.')
    for path in ('monitor/views.py', 'monitor/urls.py', 'monitor/forms.py', 'monitor/models.py'):
        print('\n' + path)
        for row in result['files'][path]:
            if path == 'monitor/views.py' and row['scope'] not in ('<module>', 'subscribe'):
                continue
            if row['kind'] == 'function' and path == 'monitor/views.py' and row['value'] != 'subscribe':
                continue
            print(('  L%-3s %-16s %-12s %s' % (row['line'], row['kind'], row['scope'], row['value'].replace('\n', '\\n'))).rstrip())
    print('\nMissing-import check (manual review of the printed inventory):')
    print('  monitor/views.py:33 names smtplib.SMTPException; no smtplib import above.')
    print('  This last observation is manually verified, not a name-resolution result.')


if __name__ == '__main__':
    main()
