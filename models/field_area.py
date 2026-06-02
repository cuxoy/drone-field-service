import math

from odoo import api, fields, models


class DroneFieldArea(models.Model):
    """Customer field area used for drone service tasks."""

    _name = "drone.field.area"
    _description = "Field Area"
    _order = "partner_id, name"

    name = fields.Char(
        string="Field Name",
        required=True,
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Customer",
        required=True,
    )
    area_hectares = fields.Float(
        string="Area, ha",
        compute="_compute_area_hectares",
        store=True,
    )
    polygon_coordinates = fields.Text(
        string="Polygon Coordinates",
        help="Coordinates of the field polygon. For now, store them as plain text.",
    )
    map_url = fields.Char(
        string="Map URL",
        help="Link to Google Maps, OpenStreetMap or another map service.",
    )
    description = fields.Text(
        string="Description",
    )
    active = fields.Boolean(
        default=True,
    )

    @api.depends("polygon_coordinates")
    def _compute_area_hectares(self):
        """Compute approximate field area from polygon coordinates."""
        for record in self:
            record.area_hectares = 0.0

            if not record.polygon_coordinates:
                continue

            try:
                points = []

                for item in record.polygon_coordinates.split(";"):
                    lat, lon = item.strip().split(",")
                    points.append((float(lat), float(lon)))

                if len(points) < 3:
                    continue

                avg_lat = sum(point[0] for point in points) / len(points)
                meters_per_degree_lat = 111_320
                meters_per_degree_lon = 111_320 * math.cos(math.radians(avg_lat))

                xy_points = [
                    (
                        lon * meters_per_degree_lon,
                        lat * meters_per_degree_lat,
                    )
                    for lat, lon in points
                ]

                area = 0.0

                for index in range(len(xy_points)):
                    x1, y1 = xy_points[index]
                    x2, y2 = xy_points[(index + 1) % len(xy_points)]
                    area += x1 * y2 - x2 * y1

                area_square_meters = abs(area) / 2.0
                record.area_hectares = area_square_meters / 10_000

            except Exception:
                record.area_hectares = 0.0
