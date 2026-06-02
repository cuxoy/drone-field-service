/** @odoo-module **/

import { Component, onMounted, onPatched, useRef } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { standardFieldProps } from "@web/views/fields/standard_field_props";

class DronePolygonMapWidget extends Component {
    static template = "drone_field_service.DronePolygonMapWidget";
    static props = {
        ...standardFieldProps,
    };

    setup() {
        this.mapRef = useRef("mapFrame");

        onMounted(() => this.renderMap());
        onPatched(() => this.renderMap());
    }

    parseCoordinates() {
        const value = this.props.record.data[this.props.name];

        if (!value) {
            return [];
        }

        return value
            .split(";")
            .map((item) => item.trim())
            .filter((item) => item)
            .map((item) => {
                const parts = item.split(",");
                return [parseFloat(parts[0]), parseFloat(parts[1])];
            })
            .filter((point) => !isNaN(point[0]) && !isNaN(point[1]));
    }

    renderMap() {
        const iframe = this.mapRef.el;
        const points = this.parseCoordinates();

        if (!iframe) {
            return;
        }

        if (points.length < 3) {
            iframe.srcdoc = `
                <div style="font-family: Arial; padding: 16px;">
                    Enter at least 3 coordinates to show the field polygon.
                    <br/><br/>
                    Example:
                    <br/>
                    50.450001,30.523333; 50.451001,30.524333; 50.449001,30.525333
                </div>
            `;
            return;
        }

        const centerLat = points.reduce((sum, point) => sum + point[0], 0) / points.length;
        const centerLon = points.reduce((sum, point) => sum + point[1], 0) / points.length;

        iframe.srcdoc = `
            <!DOCTYPE html>
            <html>
                <head>
                    <meta charset="utf-8"/>
                    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
                    <style>
                        html, body, #map {
                            height: 100%;
                            margin: 0;
                        }
                    </style>
                </head>
                <body>
                    <div id="map"></div>

                    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
                    <script>
                        const points = ${JSON.stringify(points)};
                        const map = L.map("map").setView([${centerLat}, ${centerLon}], 15);

                        L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
                            maxZoom: 19,
                            attribution: "© OpenStreetMap"
                        }).addTo(map);

                        const polygon = L.polygon(points).addTo(map);
                        L.marker([${centerLat}, ${centerLon}]).addTo(map);

                        map.fitBounds(polygon.getBounds(), { padding: [20, 20] });
                    </script>
                </body>
            </html>
        `;
    }
}

registry.category("fields").add("drone_polygon_map", {
    component: DronePolygonMapWidget,
    supportedTypes: ["text"],
});

