from odoo import fields, models


class ResPartner(models.Model):
    """Extend contacts with drone service customer information."""

    _inherit = "res.partner"

    is_drone_customer = fields.Boolean(
        string="Is Drone Customer",
        default=False,
    )

    drone_field_area_ids = fields.One2many(
        comodel_name="drone.field.area",
        inverse_name="partner_id",
        string="Field Areas",
    )

    drone_field_area_count = fields.Integer(
        string="Field Areas Count",
        compute="_compute_drone_field_area_count",
    )

    drone_order_ids = fields.One2many(
        comodel_name="drone.order",
        inverse_name="partner_id",
        string="Drone Orders",
    )

    drone_order_count = fields.Integer(
        string="Drone Orders Count",
        compute="_compute_drone_order_count",
    )

    def _compute_drone_field_area_count(self):
        """Compute number of field areas linked to customer."""
        for partner in self:
            partner.drone_field_area_count = len(partner.drone_field_area_ids)

    def _compute_drone_order_count(self):
        """Compute number of drone orders linked to customer."""
        for partner in self:
            partner.drone_order_count = len(partner.drone_order_ids)

    def action_open_drone_field_areas(self):
        """Open field areas linked to this customer."""
        self.ensure_one()

        return {
            "type": "ir.actions.act_window",
            "name": "Field Areas",
            "res_model": "drone.field.area",
            "view_mode": "list,form",
            "domain": [("partner_id", "=", self.id)],
            "context": {
                "default_partner_id": self.id,
            },
        }

    def action_open_drone_orders(self):
        """Open drone orders linked to this customer."""
        self.ensure_one()

        return {
            "type": "ir.actions.act_window",
            "name": "Drone Orders",
            "res_model": "drone.order",
            "view_mode": "list,form",
            "domain": [("partner_id", "=", self.id)],
            "context": {
                "default_partner_id": self.id,
            },
        }
