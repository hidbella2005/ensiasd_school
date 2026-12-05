{
    "name": "ENSIASD School",
    "version": "19.0.1.0.0",
    "category": "Education",
    "summary": "Academic records and ETL target models for ENSIASD Taroudant",
    "depends": ["base", "base_import"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "views/ensiasd_school_views.xml",
    ],
    "installable": True,
    "application": True,
    "license": "LGPL-3",
}
