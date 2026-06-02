from odoo import api, fields, models
from odoo.exceptions import UserError


class DroneOrder(models.Model):
    """Customer order for drone field services."""

    _name = "drone.order"
    _description = "Drone Service Order"
    _inherit = ["mail.thread", "mail.activity.mixin", "portal.mixin"]
    _order = "requested_date desc, name desc"

    name = fields.Char(
        string="Order Reference",
        required=True,
        default="New",
        copy=False,
        tracking=True,
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Customer",
        required=True,
        tracking=True,
        domain=[("is_drone_customer", "=", True)],
    )
    service_type = fields.Selection(
        selection=[
            ("spraying", "Spraying"),
            ("photo", "Aerial Photography"),
        ],
        string="Service Type",
        required=True,
        tracking=True,
    )
    field_area_id = fields.Many2one(
        comodel_name="drone.field.area",
        string="Field Area",
        required=True,
        tracking=True,
    )
    area_hectares = fields.Float(
        string="Area, ha",
        related="field_area_id.area_hectares",
        store=True,
        readonly=True,
    )
    requested_date = fields.Date(
        string="Requested Date",
        required=True,
        default=fields.Date.context_today,
        tracking=True,
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("in_progress", "In Progress"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
    )
    task_ids = fields.One2many(
        comodel_name="drone.flight.task",
        inverse_name="order_id",
        string="Flight Tasks",
    )
    task_count = fields.Integer(
        string="Task Count",
        compute="_compute_task_count",
    )
    description = fields.Text(
        string="Description",
    )

    @api.depends("task_ids")
    def _compute_task_count(self):
        """Compute number of flight tasks linked to this order."""
        for order in self:
            order.task_count = len(order.task_ids)

    @api.onchange("partner_id")
    def _onchange_partner_id(self):
        """Clear field area if selected customer changes."""
        self.field_area_id = False

    def action_confirm(self):
        """Confirm customer order."""
        for order in self:
            if order.state != "draft":
                continue
            order.state = "confirmed"

    def action_create_task(self):
        """Open wizard for creating flight task from order."""
        self.ensure_one()

        if self.state not in ['confirmed', 'in_progress']:
            raise UserError('Flight task can be created only for confirmed orders.')

        return {
            'type': 'ir.actions.act_window',
            'name': 'Create Flight Task',
            'res_model': 'drone.create.flight.task.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_order_id': self.id,
            },
        }
    def action_done(self):
        """Mark order as done."""
        for order in self:
            order.state = "done"

    def action_cancel(self):
        """Cancel order."""
        for order in self:
            order.state = "cancelled"

    def action_view_tasks(self):
        """Open flight tasks linked to this order."""
        self.ensure_one()

        return {
            "type": "ir.actions.act_window",
            "name": "Flight Tasks",
            "res_model": "drone.flight.task",
            "view_mode": "list,form",
            "domain": [("order_id", "=", self.id)],"context": {
            "default_order_id": self.id,
            "default_partner_id": self.partner_id.id,
            "default_service_type": self.service_type,
            "default_field_area_id": self.field_area_id.id if self.field_area_id else False,
        },
                }

    @api.model_create_multi
    def create(self, vals_list):
        """Assign sequence number to new drone orders."""
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('drone.order') or 'New'

        return super().create(vals_list)
