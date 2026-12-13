# Copyright 2023-2025 Tecnativa - Víctor Martínez
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import new_test_user
from odoo.tests.common import users

from odoo.addons.base.tests.common import BaseCommon

from ..hooks import uninstall_hook


class TestMaintenanceSecurity(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = new_test_user(
            cls.env,
            login="test-basic-user",
        )
        cls.manager = new_test_user(
            cls.env,
            login="test-maintenance-user",
            groups="maintenance.group_equipment_manager",
        )
        cls.category = cls.env["maintenance.equipment.category"].create(
            {"name": "Test category"}
        )
        cls.equipment = cls.env["maintenance.equipment"].create(
            {
                "name": "Test equipment",
                "category_id": cls.category.id,
            }
        )
        cls.maintenance_menus = [
            cls.env.ref("maintenance.menu_maintenance_title"),
            cls.env.ref("maintenance.menu_m_dashboard"),
            cls.env.ref("maintenance.menu_m_request"),
            cls.env.ref("maintenance.menu_m_request_form"),
            cls.env.ref("maintenance.menu_m_request_calendar"),
            cls.env.ref("maintenance.menu_equipment_form"),
        ]

    def test_maintenance_equipment_full(self):
        mt_mat_assign = self.env.ref("maintenance.mt_mat_assign")
        # Change to manager (with mt_mat_assign subtype)
        self.equipment.write({"owner_user_id": self.manager.id})
        self.assertNotIn(
            self.user.partner_id,
            self.equipment.message_follower_ids.mapped("partner_id"),
        )
        follower = self.equipment.message_follower_ids.filtered(
            lambda x: x.partner_id == self.manager.partner_id
        )
        self.assertIn(mt_mat_assign, follower.subtype_ids)
        # Change to user (without mt_mat_assign subtype)
        self.equipment.write({"owner_user_id": self.user.id})
        follower = self.equipment.message_follower_ids.filtered(
            lambda x: x.partner_id == self.user.partner_id
        )
        self.assertNotIn(mt_mat_assign, follower.subtype_ids)

    @users("test-basic-user")
    def test_ir_ui_menu_user(self):
        items = self.env["ir.ui.menu"]._visible_menu_ids()
        for maintenance_menu in self.maintenance_menus:
            self.assertFalse(maintenance_menu.id in items)

    @users("test-maintenance-user")
    def test_ir_ui_menu_manager(self):
        items = self.env["ir.ui.menu"]._visible_menu_ids()
        for maintenance_menu in self.maintenance_menus:
            self.assertTrue(maintenance_menu.id in items)

    def test_maintenance_equipment_partner_without_user(self):
        mt_mat_assign = self.env.ref("maintenance.mt_mat_assign")
        partner = self.env["res.partner"].create({"name": "Test partner"})
        self.equipment.message_subscribe(
            partner_ids=partner.ids, subtype_ids=mt_mat_assign.ids
        )
        follower = self.equipment.message_follower_ids.filtered(
            lambda x: x.partner_id == partner
        )
        self.assertNotIn(mt_mat_assign, follower.subtype_ids)

    def test_maintenance_equipment_follower_without_assign_subtype(self):
        mt_comment = self.env.ref("mail.mt_comment")
        partner = self.env["res.partner"].create({"name": "Test partner"})
        self.equipment.message_subscribe(
            partner_ids=partner.ids, subtype_ids=mt_comment.ids
        )
        follower = self.equipment.message_follower_ids.filtered(
            lambda x: x.partner_id == partner
        )
        self.assertEqual(follower.subtype_ids, mt_comment)

    def test_maintenance_request_follower_is_not_filtered(self):
        mt_req_status = self.env.ref("maintenance.mt_req_status")
        partner = self.env["res.partner"].create({"name": "Test partner"})
        request = self.env["maintenance.request"].create(
            {"name": "Test request", "equipment_id": self.equipment.id}
        )
        request.message_subscribe(
            partner_ids=partner.ids, subtype_ids=mt_req_status.ids
        )
        follower = request.message_follower_ids.filtered(
            lambda x: x.partner_id == partner
        )
        self.assertEqual(follower.subtype_ids, mt_req_status)

    def test_uninstall_hook_restores_menu_groups(self):
        uninstall_hook(self.env)
        self.env.registry.clear_cache()
        items = self.env["ir.ui.menu"].with_user(self.user)._visible_menu_ids()
        for maintenance_menu in self.maintenance_menus:
            self.assertIn(maintenance_menu.id, items)

    def test_uninstall_hook_skips_deleted_menus(self):
        title = self.env.ref("maintenance.menu_maintenance_title")
        dashboard = self.env.ref("maintenance.menu_m_dashboard")
        (title | dashboard).unlink()
        uninstall_hook(self.env)
        request_menu = self.env.ref("maintenance.menu_m_request")
        self.assertIn(self.env.ref("base.group_user"), request_menu.group_ids)
