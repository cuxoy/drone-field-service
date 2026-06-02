from odoo.tests.common import TransactionCase


class TestDroneOrder(TransactionCase):
    def setUp(self):
        super().setUp()

        self.partner = self.env["res.partner"].create({
            "name": "Test Customer",
            "is_drone_customer": True,
        })

        self.field_area = self.env["drone.field.area"].create({
            "name": "Test Field",
            "partner_id": self.partner.id,
            "polygon_coordinates": "50.450001,30.523333;50.451001,30.524333;50.449001,30.525333",
        })

    def test_order_confirm(self):
        order = self.env["drone.order"].create({
            "partner_id": self.partner.id,
            "service_type": "photo",
            "field_area_id": self.field_area.id,
        })

        order.action_confirm()

        self.assertEqual(order.state, "confirmed")

    def test_order_cancel(self):
        order = self.env["drone.order"].create({
            "partner_id": self.partner.id,
            "service_type": "photo",
            "field_area_id": self.field_area.id,
        })

        order.action_cancel()

        self.assertEqual(order.state, "cancelled")
