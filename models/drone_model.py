from odoo import api, fields, models
from odoo.exceptions import ValidationError


class DroneModel(models.Model):
    """Drone model reference used to define drone technical capabilities."""

    _name = "drone.drone.model"
    _description = "Drone Model"
    _order = "name"

    name = fields.Char(
        string="Model Name",
        required=True,
    )
    manufacturer = fields.Char(
        string="Manufacturer",
    )
    purpose = fields.Selection(
        selection=[
            ("spraying", "Spraying"),
            ("photo", "Aerial Photography"),
            ("both", "Spraying and Aerial Photography"),
        ],
        string="Purpose",
        required=True,
        default="both",
    )
    max_payload_liters = fields.Float(
        string="Max Payload, L",
    )
    max_flight_time = fields.Float(
        string="Max Flight Time, min",
    )
    active = fields.Boolean(
        default=True,
    )
    description = fields.Text(
        string="Description",
    )

    @api.constrains("name")
    def _check_unique_name(self):
        """Prevent duplicate drone model names."""
        for record in self:
            if not record.name:
                continue

            duplicate = self.search([
                ("id", "!=", record.id),
                ("name", "=ilike", record.name.strip()),
            ], limit=1)

            if duplicate:
                raise ValidationError("Drone model name must be unique.")


