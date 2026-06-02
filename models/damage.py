from odoo import api, fields, models
from odoo.exceptions import UserError


class DroneDamage(models.Model):
    """Damage report linked to drone and flight task."""

    _name = "drone.damage"
    _description = "Drone Damage"
    _order = "damage_date desc, id desc"

    name = fields.Char(
        string="Damage Reference",
        required=True,
        default="New",
        copy=False,
    )
    drone_id = fields.Many2one(
        comodel_name="drone.drone",
        string="Drone",
        required=True,
    )
    task_id = fields.Many2one(
        comodel_name="drone.flight.task",
        string="Flight Task",
    )
    operator_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Operator",
        domain=[("is_drone_operator", "=", True)],
    )
    damage_date = fields.Datetime(
        string="Damage Date",
        default=fields.Datetime.now,
    )
    state = fields.Selection(
        selection=[
            ("reported", "Reported"),
            ("confirmed", "Confirmed"),
            ("in_repair", "In Repair"),
            ("fixed", "Fixed"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="reported",
        required=True,
    )
    description = fields.Text(
        string="Description",
    )
    repair_ids = fields.One2many(
        comodel_name="drone.repair",
        inverse_name="damage_id",
        string="Repairs",
    )

    def action_confirm(self):
        """Confirm damage and mark drone as broken."""
        for damage in self:
            damage.state = "confirmed"
            damage.drone_id.state = "broken"

    def action_create_repair(self):
        """Create repair record from damage."""
        self.ensure_one()

        if self.state not in ["confirmed", "reported"]:
            raise UserError("Repair can be created only for reported or confirmed damage.")

        repair = self.env["drone.repair"].create({
            "drone_id": self.drone_id.id,
            "damage_id": self.id,
        })

        self.state = "in_repair"
        self.drone_id.state = "repair"

        return {
            "type": "ir.actions.act_window",
            "name": "Repair",
            "res_model": "drone.repair",
            "view_mode": "form",
            "res_id": repair.id,
        }

    def action_fixed(self):
        """Mark damage as fixed if at least one repair is completed."""
        for damage in self:
            done_repair = damage.repair_ids.filtered(lambda repair: repair.state == "done")

            if not done_repair:
                raise UserError("You need at least one completed repair before marking damage as fixed.")

            damage.state = "fixed"
            damage.drone_id.state = "ready"

    @api.model_create_multi
    def create(self, vals_list):
        """Assign sequence number to new damage reports."""
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('drone.damage') or 'New'

        return super().create(vals_list)
