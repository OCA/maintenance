# Copyright 2017 Camptocamp SA
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import logging


def post_init_hook(env):
    logging.getLogger("odoo.addons.maintenance_plan").info(
        "Migrating existing preventive maintenance"
    )

    equipments = env["maintenance.equipment"].search([("expected_mtbf", "!=", False)])

    if equipments:
        maintenance_kind = env["maintenance.kind"].create(
            {"name": "Install", "active": True}
        )

        env["maintenance.plan"].create(
            [
                {
                    "equipment_id": equipment.id,
                    "maintenance_kind_id": maintenance_kind.id,
                    "duration": equipment.mtbf,
                    "interval": equipment.expected_mtbf,
                    "interval_step": "day",
                }
                for equipment in equipments
            ]
        )
