from odoo import models, fields, api
from datetime import date


class ItAlerteScanWizard(models.TransientModel):
    _name = 'it.alerte.scan.wizard'
    _description = 'Wizard de scan des alertes'

    delai_garantie = fields.Integer(
        string='Délai garantie (jours)',
        default=30,
        help="Générer une alerte si la garantie expire dans ce délai"
    )
    delai_contrat = fields.Integer(
        string='Délai contrat (jours)',
        default=30,
        help="Générer une alerte si le contrat expire dans ce délai"
    )
    nb_alertes_crees = fields.Integer(
        string='Alertes créées',
        readonly=True
    )
    scan_effectue = fields.Boolean(default=False)

    def action_scanner(self):
        self.ensure_one()
        nb = self.env['it.alerte']._generer_alertes(
            self.delai_garantie,
            self.delai_contrat
        )
        self.write({'nb_alertes_crees': nb, 'scan_effectue': True})
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'it.alerte.scan.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }