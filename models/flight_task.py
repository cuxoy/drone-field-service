from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class DroneFlightTask(models.Model):
    """Main flight task model for drone field service execution."""

    _name = "drone.flight.task"
    _description = "Drone Flight Task"
    _inherit = ["mail.thread", "mail.activity.mixin", "portal.mixin"]
    _order = "planned_start desc, name desc"

    name = fields.Char(
        string="Task Reference",
        required=True,
        default="New",
        copy=False,
        tracking=True,
    )
    order_id = fields.Many2one(
        comodel_name="drone.order",
        string="Order",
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
    drone_id = fields.Many2one(
        comodel_name="drone.drone",
        string="Drone",
        required=True,
        tracking=True,
        domain=[("state", "=", "ready")],
    )
    operator_id = fields.Many2one(
        comodel_name="hr.employee",
        string="Operator",
        required=True,
        tracking=True,
        domain=[("is_drone_operator", "=", True)],
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("ready", "Ready"),
            ("in_progress", "In Progress"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
    )
    planned_start = fields.Datetime(
        string="Planned Start",
        tracking=True,
    )
    planned_end = fields.Datetime(
        string="Planned End",
        tracking=True,
    )
    actual_start = fields.Datetime(
        string="Actual Start",
        tracking=True,
    )
    actual_end = fields.Datetime(
        string="Actual End",
        tracking=True,
    )
    duration_hours = fields.Float(
        string="Duration, hours",
        compute="_compute_duration_hours",
        store=True,
    )
    permission_ids = fields.One2many(
        comodel_name="drone.flight.permission",
        inverse_name="task_id",
        string="Flight Permissions",
    )
    chemical_id = fields.Many2one(
        comodel_name="drone.chemical",
        string="Chemical",
    )
    planned_liters = fields.Float(
        string="Planned Liters",
    )
    actual_liters = fields.Float(
        string="Actual Liters",
    )
    damage_ids = fields.One2many(
        comodel_name="drone.damage",
        inverse_name="task_id",
        string="Damages",
    )
    damage_count = fields.Integer(
        string="Damage Count",
        compute="_compute_damage_count",
    )
    map_url = fields.Char(
        string="Map URL",
        related="field_area_id.map_url",
        store=True,
        readonly=True,
    )
    polygon_coordinates = fields.Text(
        string="Polygon Coordinates",
        related="field_area_id.polygon_coordinates",
        store=True,
        readonly=True,
    )
    result_note = fields.Text(
        string="Result Note",
    )

    @api.depends("actual_start", "actual_end")
    def _compute_duration_hours(self):
        """Compute actual task duration in hours."""
        for task in self:
            task.duration_hours = 0.0

            if task.actual_start and task.actual_end:
                delta = task.actual_end - task.actual_start
                task.duration_hours = delta.total_seconds() / 3600

    @api.depends("damage_ids")
    def _compute_damage_count(self):
        """Compute number of damages linked to this task."""
        for task in self:
            task.damage_count = len(task.damage_ids)

    @api.onchange("order_id")
    def _onchange_order_id(self):
        """Fill task fields from selected order."""
        if self.order_id:
            self.partner_id = self.order_id.partner_id
            self.service_type = self.order_id.service_type
            self.field_area_id = self.order_id.field_area_id

    @api.onchange("partner_id")
    def _onchange_partner_id(self):
        """Clear field area when customer changes."""
        self.field_area_id = False

    @api.constrains("planned_start", "planned_end")
    def _check_planned_dates(self):
        """Check that planned end is not earlier than planned start."""
        for task in self:
            if task.planned_start and task.planned_end and task.planned_end < task.planned_start:
                raise ValidationError("Planned End cannot be earlier than Planned Start.")

    @api.constrains("actual_start", "actual_end")
    def _check_actual_dates(self):
        """Check that actual end is not earlier than actual start."""
        for task in self:
            if task.actual_start and task.actual_end and task.actual_end < task.actual_start:
                raise ValidationError("Actual End cannot be earlier than Actual Start.")

    @api.constrains("service_type", "chemical_id", "planned_liters")
    def _check_spraying_required_fields(self):
        """Require chemical and planned liters for spraying tasks."""
        for task in self:
            if task.service_type == "spraying":
                if not task.chemical_id:
                    raise ValidationError("Chemical is required for spraying task.")
                if task.planned_liters <= 0:
                    raise ValidationError("Planned liters must be greater than zero for spraying task.")

    @api.constrains("drone_id")
    @api.constrains('drone_id', 'state')
    def _check_drone_ready(self):
        """Allow only ready drones for active flight tasks."""
        for task in self:
            if not task.drone_id:
                continue

            if task.state in ['done', 'cancelled']:
                continue

            if task.drone_id.state != 'ready':
                raise ValidationError('Only ready drones can be assigned to flight tasks.')

    @api.constrains('operator_id', 'drone_id', 'planned_start')
    def _check_operator_license(self):
        """Check that operator has active and valid license for selected drone model."""
        for task in self:
            if not task.operator_id or not task.drone_id:
                continue

            check_date = task.planned_start.date() if task.planned_start else fields.Date.context_today(task)

            license_record = self.env['drone.operator.license'].search(
                [
                    ('operator_id', '=', task.operator_id.id),
                    ('drone_model_id', '=', task.drone_id.model_id.id),
                    ('active', '=', True),
                    '|',
                    ('valid_from', '=', False),
                    ('valid_from', '<=', check_date),
                    '|',
                    ('valid_to', '=', False),
                    ('valid_to', '>=', check_date),
                ],
                limit=1,
            )

            if not license_record:
                raise ValidationError('Operator does not have an active valid license for this drone model.')

    @api.constrains('operator_id', 'state')
    def _check_operator_available(self):
        """Allow only available operators for active flight tasks."""
        for task in self:
            if not task.operator_id:
                continue

            if task.state in ['done', 'cancelled']:
                continue

            if task.operator_id.drone_operator_state != 'available':
                raise ValidationError('Only available operators can be assigned to flight tasks.')

    def action_ready(self):
        """Mark task as ready for execution."""
        for task in self:
            if task.drone_id.state != "ready":
                raise UserError("Drone must be ready before task can be prepared.")
            task.state = "ready"

    def action_start(self):
        """Start task execution and mark drone/operator as busy."""
        for task in self:
            if task.state != 'ready':
                raise UserError('Only ready tasks can be started.')

            if task.drone_id.state != 'ready':
                raise UserError('Drone is not ready.')

            valid_permissions = task.permission_ids.filtered(
                lambda permission: (
                    not permission.valid_until or permission.valid_until >= fields.Date.context_today(task)
                )
            )

            if not valid_permissions:
                raise UserError('A valid flight permission is required before starting the task.')

            task.write(
                {
                    'state': 'in_progress',
                    'actual_start': fields.Datetime.now(),
                }
            )

            task.drone_id.write({'state': 'busy'})
            task.operator_id.write({'drone_operator_state': 'busy'})

    def action_done(self):
        """Complete task and release drone/operator."""
        for task in self:
            if not task.actual_start:
                raise UserError("Actual Start is required before completing task.")

            if not task.actual_end:
                task.actual_end = fields.Datetime.now()

            task.write({
                "state": "done",
            })

            task.drone_id.write({
                "state": "ready",
                "flight_hours": task.drone_id.flight_hours + task.duration_hours,
            })

            task.operator_id.write({
                "drone_operator_state": "available",
                "drone_flight_hours": task.operator_id.drone_flight_hours + task.duration_hours,
            })

            if task.order_id:
                task.order_id.state = "done"

    def action_cancel(self):
        """Cancel task and release resources if needed."""
        for task in self:
            task.state = "cancelled"

            if task.drone_id.state == "busy":
                task.drone_id.state = "ready"

            if task.operator_id.drone_operator_state == "busy":
                task.operator_id.drone_operator_state = "available"

    def action_report_damage(self):
        """Create damage report for this task."""
        self.ensure_one()

        return {
            "type": "ir.actions.act_window",
            "name": "Report Damage",
            "res_model": "drone.damage",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_task_id": self.id,
                "default_drone_id": self.drone_id.id,
                "default_operator_id": self.operator_id.id,
            },
        }

    def action_view_damages(self):
        """Open damages linked to this task."""
        self.ensure_one()

        return {
            "type": "ir.actions.act_window",
            "name": "Damages",
            "res_model": "drone.damage",
            "view_mode": "list,form",
            "domain": [("task_id", "=", self.id)],
            "context": {
                "default_task_id": self.id,
                "default_drone_id": self.drone_id.id,
                "default_operator_id": self.operator_id.id,
            },
        }

    @api.model_create_multi
    def create(self, vals_list):
        """Assign sequence number to new flight tasks."""
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('drone.flight.task') or 'New'

        return super().create(vals_list)


