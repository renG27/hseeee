# -*- coding: utf-8 -*-
{
    'name': "HSE Management",
    'version': '16.0.1.0.3', # Versi baru untuk membersihkan cache
    'summary': "Module to manage HSE activities.",
    'author': "Your Company Name",
    'website': "https://www.yourcompany.com",
    'category': 'Human Resources/Industries',
    'depends': ['base', 'hr', 'mail', 'website'],
    'data': [
        'security/hse_security.xml',
        'security/ir.model.access.csv',
        'data/hse_sequence.xml',
        'views/hse_location_views.xml',
        'views/hse_equipment_views.xml',
        'views/hse_accident_views.xml',
        'views/hse_checklist_views.xml',
        'views/hse_inspection_views.xml',
        'views/hse_corrective_action_views.xml',
        'templates/hse_portal_templates.xml',
        'views/hse_dashboard_views.xml',
        'views/hse_managerial_dashboard_views.xml',
        'report/hse_inspection_report.xml',
        'report/hse_inspection_report_template.xml',
    ],
    # Tidak ada lagi bagian 'assets'
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}