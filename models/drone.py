from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Drone(models.Model):
    """Physical drone used for field service tasks."""

    _name = "drone.drone"
    _description = "Drone"
    _order = "name"

    name = fields.Char(
        string="Drone Name",
        required=True,
    )
    serial_number = fields.Char(
        string="Serial Number",
        required=True,
    )
    model_id = fields.Many2one(
        comodel_name="drone.drone.model",
        string="Drone Model",
        required=True,
    )
    purpose = fields.Selection(
        related="model_id.purpose",
        string="Purpose",
        store=True,
        readonly=True,
    )
    state = fields.Selection(
        selection=[
            ("ready", "Ready"),
            ("busy", "Busy"),
            ("broken", "Broken"),
            ("repair", "In Repair"),
            ("retired", "Retired"),
        ],
        string="Status",
        default="ready",
        required=True,
    )
    purchase_date = fields.Date(
        string="Purchase Date",
    )
    flight_hours = fields.Float(
        string="Flight Hours",
        default=0.0,
    )
    last_service_date = fields.Date(
        string="Last Service Date",
    )
    active = fields.Boolean(
        default=True,
    )
    note = fields.Text(
        string="Notes",
    )

    @api.constrains("serial_number")
    def _check_unique_serial_number(self):
        """Prevent duplicate drone serial numbers."""
        for record in self:
            if not record.serial_number:
                continue

            duplicate = self.search([
                ("id", "!=", record.id),
                ("serial_number", "=ilike", record.serial_number.strip()),
            ], limit=1)

            if duplicate:
                raise ValidationError("Drone serial number must be unique.")

    def action_set_ready(self):
        """Set drone status to ready."""
        self.write({"state": "ready"})

    def action_set_broken(self):
        """Set drone status to broken."""
        self.write({"state": "broken"})

    def action_set_repair(self):
        """Set drone status to in repair."""
        self.write({"state": "repair"})

    def action_set_retired(self):
        """Set drone status to retired."""
        self.write({"state": "retired"})
