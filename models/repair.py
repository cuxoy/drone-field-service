from odoo import api, fields, models
from odoo.exceptions import UserError


class DroneRepair(models.Model):
    """Repair record for a damaged drone."""

    _name = "drone.repair"
    _description = "Drone Repair"
    _order = "repair_date desc, id desc"

    name = fields.Char(
        string="Repair Reference",
        required=True,
        default="New",
        copy=False,
    )
    drone_id = fields.Many2one(
        comodel_name="drone.drone",
        string="Drone",
        required=True,
    )
    damage_id = fields.Many2one(
        comodel_name="drone.damage",
        string="Damage",
    )
    repair_date = fields.Datetime(
        string="Repair Date",
        default=fields.Datetime.now,
    )
    finish_date = fields.Datetime(
        string="Finish Date",
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("in_progress", "In Progress"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
        required=True,
    )
    parts_used = fields.Text(
        string="Parts Used",
    )
    cost = fields.Float(
        string="Cost",
    )
    description = fields.Text(
        string="Description",
    )

    def action_start(self):
        """Start repair and mark drone as in repair."""
        for repair in self:
            if repair.state != "draft":
                raise UserError("Only draft repairs can be started.")

            repair.state = "in_progress"
            repair.drone_id.state = "repair"

            if repair.damage_id:
                repair.damage_id.state = "in_repair"

    def action_done(self):
        """Finish repair and mark drone as ready."""
        for repair in self:
            if repair.state != "in_progress":
                raise UserError("Only repairs in progress can be completed.")

            repair.write({
                "state": "done",
                "finish_date": fields.Datetime.now(),
            })

            repair.drone_id.state = "ready"

            if repair.damage_id:
                repair.damage_id.state = "fixed"

    def action_cancel(self):
        """Cancel repair."""
        for repair in self:
            repair.state = "cancelled"

    @api.model_create_multi
    def create(self, vals_list):
        """Assign sequence number to new repairs."""
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('drone.repair') or 'New'

        return super().create(vals_list)
