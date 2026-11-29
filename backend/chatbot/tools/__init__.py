"""
Tool registry. Tools are built per request as closures over a ChatContext, so
they always act as the real logged-in user (the model can never choose whose
orders it sees), and staff-only tools are bound only for staff.
"""
from ..context import ChatContext
from .admin import build_admin_tools
from .catalog import build_catalog_tools
from .orders import build_order_tools
from .support import build_support_tools


def build_tools(ctx: ChatContext) -> list:
    return [
        *build_catalog_tools(ctx),
        *build_order_tools(ctx),
        *build_support_tools(ctx),
        *build_admin_tools(ctx),
    ]
