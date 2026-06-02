from odoo import api, fields, models
from odoo.exceptions import ValidationError


class DroneChemical(models.Model):
    """Chemical product used for field spraying services."""

    _name = "drone.chemical"
    _description = "Spraying Chemical"
    _order = "name"

    name = fields.Char(
        string="Chemical Name",
        required=True,
    )
    manufacturer = fields.Char(
        string="Manufacturer",
    )
    chemical_type = fields.Selection(
        selection=[
            ("herbicide", "Herbicide"),
            ("fungicide", "Fungicide"),
            ("insecticide", "Insecticide"),
            ("fertilizer", "Fertilizer"),
            ("other", "Other"),
        ],
        string="Chemical Type",
        required=True,
        default="other",
    )
    unit = fields.Selection(
        selection=[
            ("liter", "Liter"),
            ("kg", "Kilogram"),
        ],
        string="Unit",
        required=True,
        default="liter",
    )
    active = fields.Boolean(
        default=True,
    )
    description = fields.Text(
        string="Description",
    )

    @api.constrains("name")
    def _check_unique_name(self):
        """Prevent duplicate chemical names."""
        for chemical in self:
            if not chemical.name:
                continue

            duplicate = self.search([
                ("id", "!=", chemical.id),
                ("name", "=ilike", chemical.name.strip()),
            ], limit=1)

            if duplicate:
                raise ValidationError("Chemical name must be unique.")
