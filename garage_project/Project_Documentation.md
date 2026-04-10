# Project Report: Car Garage Billing & Resale Management System

## 1. Project Overview
The **Car Garage Billing and Car Resale Management System** is a complete, full-stack web application tailored specifically for managing the day-to-day operations of an automotive garage. It provides comprehensive digital tools for managing customer records, registering incoming vehicles, processing service invoices with automatic calculations, and tracking second-hand cars available for resale.

The system incorporates robust, hierarchical role-based security out-of-the-box allowing complete visibility to Administrators while restricting sensitive operations (like deletions) for common line Workers.

---

## 2. Technology Stack

### Backend Architecture
* **Language:** Python
* **Web Framework:** Flask
* **Database:** MySQL
* **Connector:** `mysql-connector-python`

### Frontend Architecture
* **Layout:** HTML5 / Jinja2 Templating
* **Styling:** Custom CSS3 leveraging modern Glassmorphism, CSS Variables, and CSS Grid/Flexbox
* **Interactivity:** Vanilla JavaScript (ES6) for dynamic mathematics and modal verification
* **Iconography:** FontAwesome 

---

## 3. Database Schema

The system operates on an interconnected MySQL relational database (`garage_db`) structured securely with `ON DELETE CASCADE ON UPDATE CASCADE` constraints.

### Tables
1. **`worker`**: Manages portal access.
   - `id`, `username`, `password`, `role` (`admin` or `worker`)
2. **`customer`**: Centralized user records.
   - `id`, `name`, `phone`, `address`
3. **`vehicle`**: Registered cars linked intrinsically to owners.
   - `id`, `customer_id` (FK), `vehicle_number`, `brand`, `model`, `fuel_type`, `year`
4. **`invoice`**: Billing logic tying services to vehicles.
   - `id`, `customer_id` (FK), `vehicle_id` (FK), `service_date`, `service_type`, `labour_charge`, `parts_charge`, `total_amount`, `payment_status`
5. **`resalecar`**: Tracks inventory and profitability of purchased vehicles.
   - `id`, `car_name`, `registration_number`, `purchase_price`, `repair_cost`, `selling_price`, `profit`, `status`

---

## 4. Backend Application Logic (`app.py`)

The application logic acts as the brain of the project, completely securing traffic flows.

* **Authentication Gateway:** All routes (except `/login`) trigger an `@app.before_request` interceptor securely blocking unauthenticated viewers entirely from the dashboard.
* **Role Verification:** An `@admin_required` python decorator protects critical modification and administrative endpoints. Standard workers are redirected if they attempt forceful routing overrides.
* **Intelligent Auto-Renumbering:** Injected directly into the `DELETE` actions, the database physically recalculates and collapses sequence gaps safely on deletion, guaranteeing flawless sequence ID presentations (1, 2, 3...) at all times.

### Core Modules
* **Dashboard (`/`)**: Gathers analytical sums mapping database records into overview metric cards.
* **Customer Routing (`/customers`)**: Create, Read, Update, Delete queries for clients.
* **Vehicle Routing (`/vehicles`)**: Handles garage intake filtering constraints specifically tied to customers.
* **Invoice Routing (`/invoices`)**: Executes mathematics to build printable bills. 
* **Resale Routing (`/resalecars`)**: Tracks margins automatically based on selling vs repair costs.

---

## 5. Frontend & UI Design

The interface was rigorously built to act as a **Premium, Real-World Software Product**, escaping standard generic boot-strapped themes.

### Design Features (`style.css`):
- **Glassmorphism Framework:** Data panels and login cards utilize translucent backgrounds overlaying vibrant CSS backdrop-filters (`backdrop-filter: blur(10px)`).
- **Smooth Animations:** Buttons explicitly utilize `translateY` hover lifts alongside variable shadows for a highly reactive and tactile user experience.
- **Empty States:** Specifically injected placeholder logic that guides users graphically when a table is currently zero-populated.

### Javascript Features (`script.js`):
- **Automatic Accounting:** `script.js` listens to user keystrokes dynamically calculating Invoice totals (`Total = Labour + Parts`) and Resale Profit trackers (`Profit = Sell - (Buy + Repair)`) live without requiring page refreshes.
- **Form Interception:** Protects users against accidentally deleting items via event listener dialog interrupts.
- **Flash Triggers**: Disappears error and success notifications beautifully after standard timeouts to keep UI perfectly clean. 

---

## 6. Security Implementation

- **Role Constraints:** Workers are denied backend and frontend deletion capabilities; buttons vanish actively via Jinja variable context `{% if session.get('role') == 'admin' %}`.
- **Administrator Panel:** Admin users are granted a secret control UI mapped directly to `/workers` acting as an instant IT desk.
- **SQL Parametrization:** All database inquiries securely map parameters through `(%s)` instead of raw string execution blocking standard injection.
