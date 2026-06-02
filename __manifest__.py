
{ "name": "Drone Field Service",
    "version": "19.0.1.0.0",
    "summary": "Manage drone field services",
    "description": """
Drone Field Service
===================

Manage drone field service operations: drones, operators, orders,
flight tasks, spraying and aerial photography.
""",
    "author": "Dmytro Sukhorukov",
    "website": "https://github.com/ccccuxoy",
    "category": "Services",
    "license": "LGPL-3",
    "depends": [
        "base",
        "mail",
        "portal",
        "hr",
    ],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "data/sequence_data.xml",
        "views/drone_model_views.xml",
        "views/drone_views.xml",
        "views/hr_operator_views.xml",
        "views/operator_license_views.xml",
        "views/field_area_views.xml",
        "views/res_partner_views.xml",
        "views/chemical_views.xml",
        "wizard/create_flight_task_wizard_views.xml",
        "views/drone_order_views.xml",
        "views/flight_permission_views.xml",
        "views/flight_task_views.xml",
        "report/flight_task_report.xml",
        "views/damage_views.xml",
        "views/repair_views.xml",
        "views/menu_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "drone_field_service/static/src/js/drone_polygon_map_widget.js",
            "drone_field_service/static/src/xml/drone_polygon_map_widget.xml",
            "drone_field_service/static/src/scss/drone_polygon_map_widget.scss",
        ],
    },
    "demo": [
    "demo/demo_data.xml",
    ],
    "installable": True,
    "application": True,
    "auto_install": False,
}
