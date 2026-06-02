from odoo import fields, models


class HrEmployee(models.Model):
    """Extend HR employee with drone operator information."""

    _inherit = "hr.employee"

    is_drone_operator = fields.Boolean(
        string="Is Drone Operator",
        default=False,
    )

    drone_operator_state = fields.Selection(
        selection=[
            ("available", "Available"),
            ("busy", "Busy"),
            ("inactive", "Inactive"),
        ],
        string="Drone Operator Status",
        default="available",
    )

    drone_flight_hours = fields.Float(
        string="Drone Flight Hours",
        default=0.0,
    )

    drone_operator_notes = fields.Text(
        string="Drone Operator Notes",
    )

    drone_license_ids = fields.One2many(
        comodel_name='drone.operator.license',
        inverse_name='operator_id',
        string='Drone Licenses',
    )

    def action_set_drone_operator_available(self):
        """Set drone operator status to available."""
        self.write({"drone_operator_state": "available"})

    def action_set_drone_operator_busy(self):
        """Set drone operator status to busy."""
        self.write({"drone_operator_state": "busy"})

    def action_set_drone_operator_inactive(self):
        """Set drone operator status to inactive."""
        self.write({"drone_operator_state": "inactive"})
