"""
Private compatibility surface for runtime internals.

This module preserves the historical flat symbol access pattern for internal QIS
modules while the public package root moves to explicit modular imports.
"""

from qis.perfstats import *  # noqa: F401,F403
from qis.plots import *  # noqa: F401,F403
from qis.utils import *  # noqa: F401,F403
