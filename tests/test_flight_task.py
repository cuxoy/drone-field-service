from odoo.exceptions import UserError, ValidationError
from odoo.tests.common import TransactionCase


class TestFlightTask(TransactionCase):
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

        self.drone_model = self.env["drone.drone.model"].create({
            "name": "Test Model",
            "purpose": "both",
        })

        self.drone = self.env["drone.drone"].create({
            "name": "Test Drone",
            "serial_number": "TEST-001",
            "model_id": self.drone_model.id,
        })

        self.operator = self.env["hr.employee"].create({
            "name": "Test Operator",
            "is_drone_operator": True,
            "drone_operator_state": "available",
        })

        self.env["drone.operator.license"].create({
            "operator_id": self.operator.id,
            "drone_model_id": self.drone_model.id,
            "active": True,
        })

    def test_operator_without_license_not_allowed(self):
        second_operator = self.env["hr.employee"].create({
            "name": "Second Operator",
            "is_drone_operator": True,
        })

        with self.assertRaises(ValidationError):
            self.env["drone.flight.task"].create({
                "partner_id": self.partner.id,
                "service_type": "photo",
                "field_area_id": self.field_area.id,
                "drone_id": self.drone.id,
                "operator_id": second_operator.id,
            })

    def test_task_start_and_done_changes_statuses(self):
        task = self.env["drone.flight.task"].create({
            "partner_id": self.partner.id,
            "service_type": "photo",
            "field_area_id": self.field_area.id,
            "drone_id": self.drone.id,
            "operator_id": self.operator.id,
        })

        task.action_ready()
        task.action_start()

        self.assertEqual(task.state, "in_progress")
        self.assertEqual(self.drone.state, "busy")
        self.assertEqual(self.operator.drone_operator_state, "busy")

        task.action_done()

        self.assertEqual(task.state, "done")
        self.assertEqual(self.drone.state, "ready")
        self.assertEqual(self.operator.drone_operator_state, "available")

    def test_done_without_start_not_allowed(self):
        task = self.env["drone.flight.task"].create({
            "partner_id": self.partner.id,
            "service_type": "photo",
            "field_area_id": self.field_area.id,
            "drone_id": self.drone.id,
            "operator_id": self.operator.id,
        })

        with self.assertRaises(UserError):
            task.action_done()
