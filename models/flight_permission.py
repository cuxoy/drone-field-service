from odoo import fields, models


class DroneFlightPermission(models.Model):
    """Flight permission document linked to flight task."""

    _name = "drone.flight.permission"
    _description = "Flight Permission"
    _order = "valid_until desc, name"

    name = fields.Char(
        string="Permission Name",
        required=True,
    )
    task_id = fields.Many2one(
        comodel_name="drone.flight.task",
        string="Flight Task",
        required=True,
        ondelete="cascade",
    )
    permission_number = fields.Char(
        string="Permission Number",
    )
    issued_by = fields.Char(
        string="Issued By",
    )
    issue_date = fields.Date(
        string="Issue Date",
    )
    valid_until = fields.Date(
        string="Valid Until",
    )
    attachment = fields.Binary(
        string="Attachment",
    )
    attachment_filename = fields.Char(
        string="Attachment Filename",
    )
    note = fields.Text(
        string="Notes",
    )
