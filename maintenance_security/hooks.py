# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
from odoo import Command

# Menus that the maintenance module shows to internal users
USER_MENUS = [
    "maintenance.menu_m_dashboard",
    "maintenance.menu_m_request",
    "maintenance.menu_m_request_form",
    "maintenance.menu_m_request_calendar",
    "maintenance.menu_equipment_form",
    "maintenance.menu_m_reports",
    "maintenance.menu_m_reports_oee",
    "maintenance.menu_m_reports_losses",
]


def uninstall_hook(env):
    """Give the maintenance menus back the groups set by the maintenance module."""
    title = env.ref("maintenance.menu_maintenance_title", raise_if_not_found=False)
    if title:
        title.group_ids = [Command.clear()]
    groups = env.ref("maintenance.group_equipment_manager") | env.ref("base.group_user")
    for xmlid in USER_MENUS:
        menu = env.ref(xmlid, raise_if_not_found=False)
        if menu:
            menu.group_ids = [Command.set(groups.ids)]
