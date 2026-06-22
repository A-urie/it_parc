{
    'name': 'IT Parc - Gestion de Parc Informatique',
    'version': '18.0.1.0.0',
    'category': 'Technical',
    'summary': 'Gestion du parc informatique de TECHPARK CI',
    'description': """
        Module de gestion du parc informatique :
        - Inventaire des équipements
        - Affectation aux employés
        - Suivi des interventions
        - Gestion des contrats fournisseurs
        - Alertes automatiques
        - Rapports PDF et exports Excel
        - Dashboard OWL
    """,
    'author': 'TECHPARK CI',
    'depends': [
        'base',
        'hr',
        'stock',
        'purchase',
        'account',
        'maintenance',
        'mail',
        'contacts',
        'web',
    ],
    'data': [
        'security/it_parc_groups.xml',
        'security/ir.model.access.csv',
        'data/it_parc_sequence.xml',
        'views/it_equipement_views.xml',
        'views/it_intervention_views.xml',
        'views/it_contrat_views.xml',
        'views/it_alerte_views.xml',
        'views/it_reaffectation_wizards_views.xml',
        'report/it_parc_reports.xml',
        'views/it_export_excel_views.xml',
        'wizards/it_alerte_scan_wizard.xml',
        'wizards/it_import_csv_wizard.xml',
        'views/it_parc_menus.xml',
        'data/it_parc_demo.xml',
        'wizards/it_contrat_renouvellement_wizard.xml',
        'data/it_parc_cron.xml',
        'data/it_ticket_sequence.xml',
        'views/it_ticket_views.xml',
    
    ],

    'assets': {
    'web.assets_backend': [
        'it_parc/static/src/js/chart.umd.min.js',
        'it_parc/static/src/js/dashboard.js',
        'it_parc/static/src/xml/dashboard.xml',
    ],
},

    'demo': [
       
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}