"""
Portable runtime surface for QIS.

The public package now favors explicit modular imports instead of exposing a flat
top-level namespace. Import from the relevant subpackage directly, for example:

- ``qis.utils``
- ``qis.perfstats``
- ``qis.plots``
- ``qis.models``
- ``qis.portfolio``

Internal runtime modules that still need transitional flat-style access use the
private ``qis._compat`` module instead of the public package root.
"""
