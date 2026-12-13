# Copyright 2023 Tecnativa - Víctor Martínez
# Copyright 2023 Tecnativa - Pedro M. Baeza
# Copyright 2023 Tecnativa - Carolina Fernandez
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
{
    "name": "Maintenance Security",
    "version": "19.0.1.0.0",
    "category": "Tools",
    "website": "https://github.com/OCA/maintenance",
    "author": "Tecnativa, Odoo Community Association (OCA)",
    "license": "AGPL-3",
    "depends": ["maintenance"],
    "data": [
        "views/maintenance_views.xml",
    ],
    "installable": True,
    "uninstall_hook": "uninstall_hook",
    "maintainers": ["victoralmau"],
}
