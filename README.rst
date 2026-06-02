Drone Field Service
===================

Drone Field Service is an Odoo 19 module for managing agricultural drone service operations.

The module supports customer orders, field areas, drone fleet management, operators, operator licenses, flight tasks, flight permissions, chemicals, damages and repairs.

Main Features
-------------

* Drone models and individual drones management.
* Drone operators based on the standard HR Employee model.
* Customer management based on the standard Contact model.
* Operator licenses for specific drone models.
* Customer field areas with polygon coordinates and map preview.
* Drone service orders.
* Flight task planning and execution.
* Flight permissions with file attachments.
* Chemical usage for spraying tasks.
* Damage reporting and repair tracking.
* Printed Flight Task Report.
* Demo data for presentation.
* Unit tests for main business logic.

Business Flow
-------------

Typical workflow:

#. Create or select a customer.
#. Create a field area with polygon coordinates.
#. Configure drone models and drones.
#. Create drone operators and assign licenses.
#. Create a service order.
#. Use the wizard to create a flight task from the order.
#. Add a flight permission.
#. Start and complete the flight task.
#. Report damages if needed.
#. Create and complete repairs.
#. Print the Flight Task Report.

Security
--------

The module provides two security groups:

* **Drone User** — pilot role. Can access own flight tasks and related operational records.
* **Drone Admin** — administrator role. Has full access to all module records.

Drone Admin inherits Drone User.

The module also contains record rules to restrict pilot access to their own flight tasks and damages.

Models
------

The module adds the following main models:

* ``drone.drone.model``
* ``drone.drone``
* ``drone.operator.license``
* ``drone.field.area``
* ``drone.chemical``
* ``drone.order``
* ``drone.flight.task``
* ``drone.flight.permission``
* ``drone.damage``
* ``drone.repair``

The module also adds a transient wizard model:

* ``drone.create.flight.task.wizard``

Standard Model Extensions
-------------------------

The module extends standard Odoo models:

* ``res.partner`` — adds drone customer fields, field areas and drone order history.
* ``hr.employee`` — adds drone operator status, flight hours and license relations.

Reports
-------

The module contains a QWeb PDF report:

* Flight Task Report

The report includes customer, order, field, drone, operator, planned time, actual time, chemicals, permissions, damages and result information.

Demo Data
---------

Demo data includes customers, fields, drones, drone models, operators, licenses, chemicals, orders, flight tasks, permissions, damages and repairs.

Tests
-----

Run tests with:

.. code-block:: bash

   cd ~/odoo-learning/odoo
   ./odoo-bin -c ../config/odoo.conf -d drone_demo -u drone_field_service --test-enable --stop-after-init

Installation
------------

#. Copy the module into your Odoo custom addons directory.
#. Update the addons list.
#. Install ``Drone Field Service`` from the Apps menu.

Example addons path:

.. code-block:: bash

   /home/user/odoo-learning/custom_addons

Technical Notes
---------------

The module is developed for Odoo 19.

It uses:

* Python models and constraints.
* XML views and menus.
* QWeb PDF report.
* OWL backend widget for field polygon map preview.
* Demo XML data.
* Python tests.