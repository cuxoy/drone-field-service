from odoo import api, fields, models
from odoo.exceptions import ValidationError


class DroneOperatorLicense(models.Model):
    """Drone operator license for a specific drone model."""

    _name = "drone.operator.license"
    _description = "Drone Operator License"
    _order = "operator_id, drone_model_id"

    operator_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Operator",
        required=True,
        domain=[("is_drone_operator", "=", True)],
    )
    drone_model_id = fields.Many2one(
        comodel_name="drone.drone.model",
        string="Drone Model",
        required=True,
    )
    valid_from = fields.Date(
        string="Valid From",
    )
    valid_to = fields.Date(
        string="Valid To",
    )
    active = fields.Boolean(
        default=True,
    )
    note = fields.Text(
        string="Notes",
    )

    @api.constrains("operator_id", "drone_model_id", "active")
    def _check_unique_active_license(self):
        """Prevent duplicate active licenses for same operator and drone model."""
        for record in self:
            if not record.active or not record.operator_id or not record.drone_model_id:
                continue

            duplicate = self.search([
                ("id", "!=", record.id),
                ("operator_id", "=", record.operator_id.id),
                ("drone_model_id", "=", record.drone_model_id.id),
                ("active", "=", True),
            ], limit=1)

            if duplicate:
                raise ValidationError(
                    "This operator already has an active license for this drone model."
                )

    @api.constrains("valid_from", "valid_to")
    def _check_valid_dates(self):
        """Check that valid to date is not earlier than valid from date."""
        for record in self:
            if record.valid_from and record.valid_to and record.valid_to < record.valid_from:
                raise ValidationError(
                    "Valid To date cannot be earlier than Valid From date."
                )
