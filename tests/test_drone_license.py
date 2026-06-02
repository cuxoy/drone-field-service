from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestDroneLicense(TransactionCase):
    def setUp(self):
        super().setUp()

        self.operator = self.env["hr.employee"].create({
            "name": "Test Operator",
            "is_drone_operator": True,
        })

        self.drone_model = self.env["drone.drone.model"].create({
            "name": "Test Drone Model",
            "purpose": "both",
        })

    def test_duplicate_active_license_not_allowed(self):
        self.env["drone.operator.license"].create({
            "operator_id": self.operator.id,
            "drone_model_id": self.drone_model.id,
            "active": True,
        })

        with self.assertRaises(ValidationError):
            self.env["drone.operator.license"].create({
                "operator_id": self.operator.id,
                "drone_model_id": self.drone_model.id,
                "active": True,
            })
