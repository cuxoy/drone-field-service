from odoo import fields, models
from odoo.exceptions import UserError


class CreateFlightTaskWizard(models.TransientModel):
    """Wizard for creating a flight task from a drone order."""

    _name = "drone.create.flight.task.wizard"
    _description = "Create Flight Task Wizard"

    order_id = fields.Many2one(
        comodel_name="drone.order",
        string="Order",
        required=True,
    )
    partner_id = fields.Many2one(
        related="order_id.partner_id",
        string="Customer",
        readonly=True,
    )
    service_type = fields.Selection(
        related="order_id.service_type",
        string="Service Type",
        readonly=True,
    )
    field_area_id = fields.Many2one(
        related="order_id.field_area_id",
        string="Field Area",
        readonly=True,
    )
    drone_id = fields.Many2one(
        comodel_name="drone.drone",
        string="Drone",
        required=True,
        domain=[("state", "=", "ready")],
    )
    operator_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Operator",
        required=True,
        domain=[("is_drone_operator", "=", True), ("drone_operator_state", "=", "available")],
    )
    planned_start = fields.Datetime(
        string="Planned Start",
    )
    planned_end = fields.Datetime(
        string="Planned End",
    )
    chemical_id = fields.Many2one(
        comodel_name="drone.chemical",
        string="Chemical",
    )
    planned_liters = fields.Float(
        string="Planned Liters",
    )

    def action_create_flight_task(self):
        """Create a flight task from wizard values."""
        self.ensure_one()

        if self.service_type == "spraying":
            if not self.chemical_id:
                raise UserError("Chemical is required for spraying task.")
            if self.planned_liters <= 0:
                raise UserError("Planned liters must be greater than zero for spraying task.")

        task = self.env["drone.flight.task"].create({
            "order_id": self.order_id.id,
            "partner_id": self.partner_id.id,
            "service_type": self.service_type,
            "field_area_id": self.field_area_id.id,
            "drone_id": self.drone_id.id,
            "operator_id": self.operator_id.id,
            "planned_start": self.planned_start,
            "planned_end": self.planned_end,
            "chemical_id": self.chemical_id.id,
            "planned_liters": self.planned_liters,
        })

        self.order_id.state = "in_progress"

        return {
            "type": "ir.actions.act_window",
            "name": "Flight Task",
            "res_model": "drone.flight.task",
            "view_mode": "form",
            "res_id": task.id,
        }
