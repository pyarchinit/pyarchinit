# PyArchInit - Site Management (Gestione Cantiere)

## Table of Contents
1. [Introduction](#introduction)
2. [Accessing the Module](#accessing-the-module)
3. [Site Dashboard](#site-dashboard)
4. [Personnel](#personnel)
5. [Attendance](#attendance)
6. [Equipment](#equipment)
7. [Budget](#budget)
8. [Quantity Surveying and DEM Calculation](#quantity-surveying-and-dem-calculation)
9. [2D and 3D Visualization of the Quantity Survey](#2d-and-3d-visualization-of-the-quantity-survey)
10. [Dashboard PDF and CSV Export](#dashboard-pdf-and-csv-export)
11. [Recommended Workflow](#recommended-workflow)
12. [Troubleshooting](#troubleshooting)
13. [Frequently Asked Questions](#frequently-asked-questions)

---

## Introduction

The **Site Management** module (*Gestione Cantiere*) brings together the tools for the operational and administrative side of an excavation: personnel, daily attendance, equipment, budget and the quantity survey of excavated volumes computed from two DEMs. The data live in the PyArchInit database (PostgreSQL or SQLite) together with the excavation data, and every record belongs to a **site**.

<!-- VIDEO: Introduction to the Site Management module -->
> **Video Tutorial**: [Insert link to the Site Management introduction video]

### Module components

The module consists of five windows:

| Window | Description | Table |
|--------|-------------|-------|
| **Site Dashboard** | Summary of budget, personnel and equipment, quantity survey, PDF/CSV export | `budget_table`, `presenze_table`, `attrezzature_table`, `computo_metrico_table` (read-only and history) |
| **Personnel** | Personal and contract data of the people working on site | `personale_table` |
| **Attendance** | Daily register of attendance, holidays, sick leave and hours worked | `presenze_table` |
| **Equipment** | Equipment inventory with status, assignment and maintenance | `attrezzature_table` |
| **Budget** | Expense items per year with budgeted and actual amounts, plus an analysis tab | `budget_table` |

### Vocabularies (thesaurus)

The main drop-down lists of the forms are filled from the **Thesaurus** with codes **14.1–14.7**. A new database has no entries: the example ones, in 11 languages, are only in the example database `pyarchinit_db.sqlite`, and each project uses them, changes them or writes its own. The form shows those of the QGIS language, then those that exist only in another language. The drop-down lists are editable: you can also type a value by hand.

| Code | Field | Default entries (English) |
|------|-------|---------------------------|
| **14.1** | Personnel › Role | Director, Area Supervisor, Archaeologist, Technician, Worker, Conservator, Surveyor, Draftsperson, Photographer, Student |
| **14.2** | Personnel › Contract Type | Permanent, Fixed-term, Collaboration, Freelance, Volunteer, Internship |
| **14.3** | Attendance › Day Type | Working, Holiday, Sick leave, Leave, Rest, Travel |
| **14.4** | Equipment › Category | Machinery, Survey instrument, Photographic equipment, Hand tool, Safety equipment, Lab equipment, Vehicle |
| **14.5** | Equipment › Status | In use, Under maintenance, Out of service, Available |
| **14.6** | Equipment › Ownership | Owned, Rented, On loan (free), Borrowed |
| **14.7** | Budget › Category | Personnel, Materials, Equipment, Logistics, Documentation, Laboratory, Other |

---

## Accessing the Module

### From the toolbar

The module has its own toolbar, **"pyArchInit - Gestione Cantiere"**, with five icons (separated into three groups):

1. **Site Dashboard** -- opens the summary dashboard
2. **Personnel** -- opens the personnel form
3. **Attendance** -- opens the attendance form
4. **Equipment** -- opens the equipment form
5. **Budget** -- opens the budget form

<!-- IMAGE: Site Management toolbar with the 5 icons -->
> **Fig. 1**: The five icons of the "pyArchInit - Gestione Cantiere" toolbar

### From the menu

The same five entries are in the menu **Plugins › pyArchInit - Archaeological GIS Tools**.

### Permissions

With a **SQLite** database access is always open. With **PostgreSQL**, if the PyArchInit users table (`pyarchinit_users`) exists, the five windows open only for active users with the **admin** or **responsabile** role and for the `postgres` superuser; everyone else gets the **"Access Denied"** message. A user who is not in the table, or a database without the table, has open access.

---

## Site Dashboard

The **Site Dashboard** (controller: `Cantiere.py`) is the module's control panel. It is not filled in: it reads the data of the other forms.

### Header: Site, Year, Refresh

At the top, always visible, there are:

| Control | Behaviour |
|---------|-----------|
| **Site** | List of the sites from the Site form. If a working site is set in the configuration, it is selected on opening |
| **Year** | The current year and the nine previous ones. It applies **only to the budget**: personnel, equipment and the survey history do not depend on the year |
| **Refresh** | Reloads the data from the database |

Changing site or year refreshes the dashboard automatically.

### The three tabs

| Tab | Content |
|-----|---------|
| **Overview** | At the top the **Budget Summary**; below, side by side, the **Personnel** and **Equipment** summaries |
| **Quantity Surveying** | Choice of DEMs and polygons, **Calculate**, area and volume, **Save Record**, the **Cost Analysis** panel, the **Show 2D**, **Show 3D**, **Export 2DM + 3D** buttons and the survey history table |
| **Export** | The **Export PDF** and **Export CSV** buttons |

<!-- IMAGE: Overview / Quantity Surveying / Export tabs of the Site Dashboard -->
> **Fig. 2**: The Site Dashboard with the Site / Year / Refresh header and the three tabs

### Budget Summary

It considers the budget items of the selected site and year:

- **Budget Forecast**: sum of the budgeted amounts
- **Budget Spent**: sum of the actual amounts
- **Progress bar**: percentage of spent over budgeted (it stops at 100%; zero if there is no budgeted amount)
- **"Budget by Category" pie chart**: **actual** amounts grouped by category (Plotly if available, otherwise matplotlib). Items without a category end up in "Other". If no item has an actual amount the chart is not drawn

<!-- IMAGE: Budget summary with progress bar and pie chart -->
> **Fig. 3**: Budget summary with progress bar and chart by category

### Personnel Summary

It reads the Attendance form of the site:

| Indicator | How it is computed |
|-----------|--------------------|
| **Present** | Rows with a worked day type: "Working" or "Travel" (and their equivalents in the other languages, plus values from earlier versions such as "Ordinaria", "Mezza giornata", "Formazione") |
| **On Leave** | Rows with day type "Holiday" |
| **Sick** | Rows with day type "Sick leave" |
| **Total Hours** | Sum of regular and overtime hours of the current month |
| **Total Cost** | Sum of the daily costs of the current month |

The comparison is case-insensitive. "Leave" and "Rest" are not counted by any indicator. Watch out for two fallbacks:

- **Present / On Leave / Sick** count **today's** attendance; if there is no entry for today, they count **all** the entries of the site.
- **Total Hours / Total Cost** add up the **current month**; if the month is empty, they add up **all** the entries of the site.

<!-- IMAGE: Personnel summary of the dashboard -->
> **Fig. 4**: Personnel summary in the Site Dashboard

### Equipment Summary

| Indicator | How it is computed |
|-----------|--------------------|
| **Total** | All the equipment of the site |
| **In Use** | Status "In use" (and its equivalents in the other languages) |
| **Under Maintenance** | Status "Under maintenance" |
| **Maintenance alert** | In red **"⚠ N maintenance overdue!"** if some equipment has a **Next Maintenance** earlier than today; otherwise in green **"No overdue"** |

**Decommissioned** equipment ("Out of service", "Decommissioned", and the Italian "Dismessa", "Fuori uso") does not raise the alert. The "Out of service" and "Available" statuses have no counter of their own: they are only included in **Total**.

<!-- IMAGE: Equipment summary with overdue maintenance alert -->
> **Fig. 5**: Equipment summary with the overdue maintenance alert

### Survey history

At the bottom of the **Quantity Surveying** tab a table lists the **saved** surveys of the site, with the columns **Date**, **Type**, **Area (m²)**, **Volume (m³)** and **Notes**. Calculation and saving are described in the section [Quantity Surveying and DEM Calculation](#quantity-surveying-and-dem-calculation).

---

## Personnel

The **Personnel** form (controller: `Personale.py`) is the register of the people working on site. It has the standard PyArchInit DBMS toolbar (navigation, new record, save, delete, search, sort, show all).

### Form fields

| Section | Field | Description |
|---------|-------|-------------|
| Header | **Site** | Site of the excavation. **Required** |
| Personal Data | **First Name**, **Surname** | **Required** |
| Personal Data | **Role** | Drop-down from thesaurus 14.1 |
| Personal Data | **Qualification** | Professional title, free text |
| Personal Data | **Tax ID** | Together with the site it forms the unique key: there cannot be two people with the same tax ID on the same site |
| Personal Data | **Email**, **Phone**, **Address** | Contacts |
| Personal Data | **Date of Birth** | Calendar |
| Contract | **Contract Type** | Drop-down from thesaurus 14.2 |
| Contract | **Start Date**, **End Date** | Contract period |
| Contract | **Hourly Rate** | Euro per hour; the Attendance form uses it to compute the daily cost |
| Contract | **Daily Rate** | Euro per day; the Attendance form uses it (÷ 8 hours) when there is no hourly rate; appears in the personnel list of the Dashboard exports |
| Status | **Active** | Check box: checked = in service. It is information only, it does not filter the other forms |
| Bottom | **Notes** | Free text |

Dates that are not set stay at **01/01/2000** and are saved that way. Amounts are written with a decimal point; a non-numeric value is discarded.

<!-- IMAGE: Personnel form with filled-in fields -->
> **Fig. 6**: The Personnel form

---

## Attendance

The **Attendance** form (controller: `Presenze.py`) is the daily register. Each row is unique by **site, person, date and shift**: two different shifts of the same person on the same day are allowed.

### Form fields

| Field | Description |
|-------|-------------|
| **Site** | **Required** |
| **Personnel** | Drop-down with the people of the site in the form "id - First name Surname"; the database stores the number `id_personale` |
| **Date** | **Required**: with the default date 01/01/2000 saving is blocked |
| **Clock In**, **Clock Out** | Format hh:mm; when both are filled in, the form computes the hours |
| **Regular Hours**, **Overtime Hours** | Computed from the times: up to 8 regular hours, the rest is overtime. Overtime can be corrected by hand (decimal point) |
| **Day Type** | Drop-down from thesaurus 14.3 |
| **Shift** | Free text (e.g. "Morning", "Afternoon") |
| **Work Area** | Free text |
| **Daily Cost** | Euro, computed from the person's rate (see below) |
| **Notes** | Free text |

How the form computes hours and cost:

- The **hours** are recomputed when you **change** Clock In or Clock Out and leave the field (Enter or Tab). A clock-out earlier than the clock-in counts as a shift across midnight. The form has no break field: the whole interval counts, so subtract a break by correcting the time
- The **cost** is (regular hours + overtime hours × 1.25) × the person's **Hourly Rate** (Personnel form); if the person only has a **Daily Rate**, the hourly rate is the daily rate ÷ 8. It is recomputed when the times change, when overtime is corrected and when the person is chosen
- If the person has no rate at all, the cost is left as it is
- Browsing records does **not** recompute anything: saved hours and cost, also from earlier versions, stay until you change a time, the overtime or the person

### Quick buttons

| Button | Effect |
|--------|--------|
| **Register Today** | Today's date, **Day Type = "Working"**, clock-in time = current time, 8 regular hours, 0 overtime, **Shift = "Morning"**; if the person is already chosen, the cost from their rate |
| **Holiday** / **Sick Leave** / **Day Off** | Today's date, the corresponding day type ("Holiday", "Sick leave", "Leave"), times cleared, hours and cost set to 0 |

The day type is taken from the thesaurus in the language in use ("Lavorativa", "Arbeitstag"… in Italian, German…); if the thesaurus is empty the same default value is used. If you were viewing a record, the button first switches to a **new record** and then fills it, so the record you were viewing is not changed; the four buttons behave the same way whether you start from a new record or from one you were viewing. The record must then be saved with **Save**.

### Export

- **Export PDF**: landscape A4 report of the current records (those shown after a search, or all of them), with first name and surname instead of the person's number
- **Export Excel**: **CSV** or **Excel (.xlsx)** file of the current records; the person is written as the number `id_personale`

<!-- IMAGE: Attendance form with the quick buttons -->
> **Fig. 7**: The Attendance form with the Register Today, Holiday, Sick Leave, Day Off buttons

---

## Equipment

The **Equipment** form (controller: `Attrezzature.py`) is the site inventory. Each item of equipment is unique by **site and inventory code**.

### Form fields

| Section | Field | Description |
|---------|-------|-------------|
| Header | **Site** | **Required** |
| Identification | **Inventory Code** | Together with the site it forms the unique key |
| Identification | **Name** | **Required**, typed by hand |
| Identification | **Category** | Drop-down from thesaurus 14.4 |
| Identification | **Brand**, **Model**, **Serial Number** | Free text |
| Ownership & Costs | **Ownership** | Drop-down from thesaurus 14.6 |
| Ownership & Costs | **Purchase Date**, **Purchase Cost**, **Rental Cost/Day** | Dates and amounts in euro |
| Status & Assignment | **Status** | Drop-down from thesaurus 14.5 |
| Status & Assignment | **Assigned To** | Identification number of the person (id from the Personnel form); accepts numbers only, empty if not assigned |
| Maintenance | **Last Maintenance**, **Next Maintenance** | Calendar |
| Bottom | **Notes** | Free text |

### Status values

| Value | Effect in the Dashboard |
|-------|-------------------------|
| **In use** | Counted in "In Use" |
| **Under maintenance** | Counted in "Under Maintenance" |
| **Out of service** | Considered decommissioned: no maintenance alert |
| **Available** | Only in the total |

### Maintenance alert

When a record is opened, if **Next Maintenance** is **today or already past**, the form shows the alert "Equipment '…' needs maintenance!", except for out-of-service equipment. The Dashboard, instead, counts the dates **earlier than today**.

Note: a **Next Maintenance** that was never set stays at 01/01/2000 and is therefore overdue. After every service, update both the last and the next maintenance.

<!-- IMAGE: Equipment form with filled-in fields -->
> **Fig. 8**: The Equipment form

---

## Budget

The **Budget** form (controller: `Budget.py`) has two tabs: **Data** and **Analytics**.

### Data tab

| Section | Field | Description |
|---------|-------|-------------|
| Header | **Site** | **Required** |
| Header | **Year** | **Required** and numeric |
| Expense Item | **Category** | Drop-down from thesaurus 14.7; totals and charts group by this value |
| Expense Item | **Description** | Free text |
| Expense Item | **Supplier**, **Invoice Number** | Free text |
| Expense Item | **Expense Date** | Used by the monthly chart of the Analytics tab |
| Expense Item | **Registration Date** | Administrative reference |
| Amounts | **Budgeted Amount**, **Actual Amount** | Euro, with a decimal point |
| Bottom | **Notes** | Free text |

Several items can have the same category.

### Analytics tab

It refreshes when you open it or with **Refresh Analytics**; the **Year** filter (empty = all years) narrows down the items of the site.

- Four cards: **Total Planned**, **Total Actual**, **Variance** (planned − actual: green if positive, red if negative) and **Budget Usage** (green bar up to 100%, red beyond)
- Table by category: planned, actual, variance, percentage and status **Under Budget** / **On Budget** / **Over Budget**, with a totals row
- Charts **Spending by Category**, **Monthly Spending Trend** (by month of the Expense Date) and **Variance by Category**
- **Export Analytics PDF**: PDF of the summary

### Example budget structure

| Category | Description | Budgeted amount | Actual amount |
|----------|-------------|:---------------:|:-------------:|
| Personnel | Archaeologists' fees | 15000.00 | 12350.00 |
| Personnel | Workers' wages | 8000.00 | 7200.00 |
| Equipment | Total station rental | 3000.00 | 3000.00 |
| Materials | Covering sheets | 500.00 | 480.00 |
| Logistics | Fuel | 2000.00 | 1800.00 |
| Documentation | Bags, labels, record sheets | 300.00 | 250.00 |

<!-- IMAGE: Analytics tab of the Budget form -->
> **Fig. 9**: The Analytics tab of the Budget form

---

## Quantity Surveying and DEM Calculation

The quantity survey is done in the **Quantity Surveying** tab of the Dashboard and compares **two DEMs** of the same excavation: one **before** and one **after**.

### The controls

| Control | Use |
|---------|-----|
| **Pre-DEM** | Terrain raster before the excavation |
| **Post-DEM** | Terrain raster after the excavation |
| **Polygon layer** | Optional: polygon of the work area, used as a **clipping mask** |
| **Walls / Structures** | Optional: polygons of walls and structures to **exclude** from the volume |
| **Calculate** | Runs the calculation |
| **Area (m²)**, **Volume (m³)** | Results |
| **Save Record** | Saves the result to the history |

The drop-down lists show the raster and polygon layers of the QGIS project and are **reloaded at every click on Calculate**: a layer added after the dashboard was opened is found straight away.

### Procedure

1. Load the two DEMs in QGIS (same coordinate reference system)
2. Open the **Site Dashboard**, **Quantity Surveying** tab
3. Choose **Pre-DEM** and **Post-DEM**: they must be two **different** rasters (also as files on disk), otherwise the calculation stops with a warning
4. Optional: choose the **Polygon layer** and/or **Walls / Structures**
5. Press **Calculate**
6. Read area and volume; press **Save Record** to keep them in the history

### What it computes

- The difference is **DEM pre − DEM post** on the grid of the DEM pre: **positive** values = soil removed (cut), **negative** = soil added (fill)
- **Volume (m³)**: sum of the absolute values of the difference times the pixel area, i.e. the total earth movement (cut + fill)
- **Area (m²)**: surface of the cells where the difference exceeds **1 cm**

### Clipping polygon

With a **Polygon layer** chosen, both DEMs are clipped to the polygon **before** the difference, on the same pixel grid as the DEM pre (so the two clips stay aligned). The clipped DEMs are added to the project. The outcome of the clip (files written, or the reason it failed: different CRS, no intersection, unreadable file) appears in the **QGIS message bar**.

### Walls and structures

With a layer in **Walls / Structures**, the cells covered by the wall polygons become NODATA in the difference raster and are not counted in the volume. The message bar confirms it (e.g. `walls masked: muri_trincea_42`).

### Saving to the history

The calculation is **not** saved automatically: **Save Record** does it, storing site, name "Calcolo yyyy-mm-dd hh:mm", type `differenza_dem`, names of the DEMs and of the polygon, area, volume and date. The history is updated immediately. Surveys of type `dem_poligono` saved with earlier versions remain visible in the history, but this mode can no longer be chosen: the polygon is used only for clipping.

### Cost Analysis

The **Cost Analysis** panel, below **Save Record**, has two values to set:

- **Unit cost** (€/m³)
- **Production rate** (m³ per day)

and three results computed on the current volume: **Total cost** (volume × unit cost), **Estimated days** (volume ÷ production rate) and **Daily cost** (unit cost × production rate). The two values are remembered **per site** in the QGIS settings (`pyArchInit/site_dashboard/costs/<site>/…`) and reloaded when you return to that site.

### Practical applications

- **Excavation volumes**: comparing the DEMs of two campaigns gives the volume moved
- **Sectors**: with the clipping polygon the calculation is limited to a trench or an area
- **Structures**: with the walls excluded, the volume is only that of the soil
- **Progressive documentation**: the history records progress over time

<!-- IMAGE: Quantity Surveying tab after a calculation -->
> **Fig. 10**: The Quantity Surveying tab after a calculation, with area, volume and Cost Analysis

---

## 2D and 3D Visualization of the Quantity Survey

### What happens when you press "Calculate"

1. The difference raster is saved as a GeoTIFF in `<PYARCHINIT_HOME>/site_dashboard/<site name>/`, where the clips, the area polygon and the 2DM files are also kept
2. It is added to the project in the **"Site Dashboard - Quantity Surveying"** group
3. It gets a diverging colour ramp centred on zero: **red** for cut (positive values), **blue** for fill (negative values), almost white around zero
4. The cells with a change above 1 cm become a polygon layer **"Cut area - <site>"** (GeoPackage), with a semi-transparent red fill, in the same group
5. The map zooms to the extent of the calculation
6. The **Show 2D**, **Show 3D** and **Export 2DM + 3D** buttons are enabled

### Show 2D

Opens the **"DEM Sections - Quantity Surveying"** window (matplotlib):

| Panel | Description |
|-------|-------------|
| **DEM difference (pre - post)** | Heat map of the difference |
| **Cut / fill distribution** | Histogram of cut depths and fill heights |
| **Longitudinal section (E-W)** | DEM pre and DEM post along a row, with the excavated volume filled between the two lines |
| **Transverse section (N-S)** | The same along a column |
| **Row (0 = north)** / **Column (0 = west)** | Move the two sections across the raster |
| **Save PNG** | Saves the whole figure as an image |

If the window cannot be opened, the button only zooms the map to the difference raster.

<!-- IMAGE: DEM Sections window with heat map, histogram and sections -->
> **Fig. 11**: The Show 2D window with heat map, histogram and the two sections

### Show 3D

Opens the **"3D DEM View - Quantity Surveying"**, choosing the first available engine, in this order:

1. **PyVista** (VTK)
2. **Plotly** in a web view (requires Qt WebEngine)
3. **QGIS 3D view** (`Qgs3DMapCanvas`), with the DEM pre as terrain and the difference draped on it
4. **matplotlib**, which always works (spikes may appear at the edges of the clip)

The engine used, or the reason one was skipped, appears in the QGIS message bar. The PyVista, Plotly and matplotlib windows have:

| Control | Description |
|---------|-------------|
| **Mode** | **Pre + Post**, **Difference only**, **Pre-DEM only** |
| **Vertical exaggeration** | From 0.1 to 20 (default 2) |
| **Save PNG** / **Close** | Saves the image / closes |

<!-- IMAGE: 3D view in Pre + Post mode -->
> **Fig. 12**: The 3D view of the survey in Pre + Post mode

### Export 2DM + 3D

Writes to disk, in the site folder, one **2DM** file for the DEM pre and one for the DEM post (regular mesh of quadrilaterals; above about **15,000 cells** the DEM is resampled, NODATA cells are skipped and the mesh follows the clip). Then it opens the 3D view (PyVista, otherwise Plotly, otherwise matplotlib). The 2DM files are **not** loaded into the QGIS project: they are meant for external programs.

---

## Dashboard PDF and CSV Export

The buttons are in the **Export** tab. A site must be selected. The proposed file is `site_dashboard_<site>_<year>` in the PyArchInit folder.

### PDF export

A4 report with:

- **Cover** with site, year and generation date
- **Budget Summary** of the site and year: Category / Description / Budgeted / Actual / Variance table with a total and a bar chart by category
- **Personnel**: list of the people of the site (First Name, Last Name, Role, Contract, Email, Daily Rate)
- **Equipment Inventory**: Code, Name, Category, Brand, Model, Status
- **Quantity Surveying**: all the saved surveys of the site, with total area and volume
- **Cost Analysis**: unit cost and production rate set, and for each survey volume, cost, days and daily cost, with the totals
- **Statistics**: total personnel, total equipment, budgeted, actual, variance, number of surveys, total area and volume, cut and fill, total cost and days

In the statistics, **Cut volume** adds up the volumes of the `differenza_dem` surveys and **Fill volume** those of the other types (the old `dem_poligono`). The PDF uses Unicode fonts, so it renders accented letters, Greek, Arabic, Romanian and Polish correctly.

### CSV export

- **UTF-8 with BOM** encoding and **`;`** separator, so that Excel opens it correctly
- Sections: `=== METADATA ===`, `=== BUDGET ===`, `=== PERSONNEL ===`, `=== EQUIPMENT ===`, `=== QUANTITY SURVEYING ===`, `=== COST ANALYSIS ===`, `=== SUMMARY ===`
- The budget includes supplier, invoice and date; personnel also the phone; equipment also the ownership
- Headers are in the QGIS language (all 11 languages)

<!-- IMAGE: PDF exported from the Dashboard -->
> **Fig. 13**: Example of a PDF exported from the Site Dashboard

---

## Recommended Workflow

### Initial phase (before the excavation)

1. **Set up the site** in the PyArchInit Site form (if it is not already there)
2. **Enter the personnel** with role, contract and rates
3. **Enter the equipment** with status and maintenance dates
4. **Define the budget**: the planned items for the campaign, with the year and the budgeted amount

### Operational phase (during the excavation)

1. **Record attendance every day** (Register Today, then Save)
2. **Update the actual amounts** of the budget as money is spent
3. **Update the equipment status** and the maintenance carried out
4. **Check the Dashboard** for progress

### Closing phase (end of the excavation)

1. **Compute the volumes** with the quantity survey and save them with **Save Record**
2. **Check the final budget** in the Analytics tab
3. **Close the contracts**: End Date and Active check box in the Personnel form
4. **Export** the Dashboard PDF or CSV

```
Campaign start          During excavation          Campaign end
 +-----------+          +----------------+         +-----------+
 | Personnel |   --->   | Attendance     |   --->  | Quantity  |
 | Equipment |          | (daily)        |         | survey    |
 | Budget    |          | Budget         |         | Budget    |
 | (planned) |          | (actual)       |         | (final)   |
 +-----------+          +----------------+         +-----------+
                              |
                        Site Dashboard
                        (ongoing monitoring)
```

---

## Troubleshooting

### The dashboard shows no data

- Check the selected **site** and press **Refresh**
- For the budget also check the **year**: the summary only considers the items of that year
- On PostgreSQL, if "Access Denied" appears, the admin or responsabile role is required

### "Present" stays at zero

- The day type must be "Working" or "Travel" (or an equivalent in the other languages); a different value typed by hand is not counted
- "Leave" and "Rest" are not counted as attendance

### The budget pie chart is empty

- The chart uses the **actual amounts**: at least one item of the site and year with an actual amount greater than zero is needed

### Unexpected maintenance alerts

- A **Next Maintenance** that was never set stays at 01/01/2000 and is overdue: set the real date
- For equipment no longer in use set the status **Out of service**

### The DEM calculation stops

- "Select both DEM layers": choose both DEMs
- DEM pre and DEM post are the same layer or the same file: choose two different rasters
- The clip is not applied: read the reason in the QGIS message bar (CRS different from the DEMs, polygon that does not touch the rasters)

### The person does not appear in the Personnel drop-down of the Attendance form

- The drop-down only shows the people of the **site** selected in the Attendance form

---

## Frequently Asked Questions

### Does the module work with both PostgreSQL and SQLite?

**Yes.** Tables and thesaurus entries are created by the database update on both. On PostgreSQL access can be restricted by role (see [Accessing the Module](#accessing-the-module)).

### Can I manage several excavation sites?

**Yes.** Every record belongs to a site; the Dashboard shows the selected site.

### Is the budget linked to personnel costs?

No. The budget comes from the Budget form, the personnel cost from the sum of the daily costs in Attendance. To compare them, use a budget item of the "Personnel" category.

### Can the budget categories be customized?

**Yes.** You can add entries to thesaurus 14.7 or type a category by hand. Always using the same terms keeps totals and charts readable.

### Are quantity survey calculations lost when QGIS is closed?

Surveys saved with **Save Record** stay in the database; rasters and polygons stay in the site's `site_dashboard` folder. A calculation that was not saved does not appear in the history.

### Can I delete a survey from the history?

Not from the Dashboard. Surveys are rows of the `computo_metrico_table` table and can be deleted with an SQL query.

---

*PyArchInit Documentation - Site Management*
*Version: 5.31*
*Last updated: December 2026*
