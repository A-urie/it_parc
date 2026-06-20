from odoo import models, fields, api
from datetime import date


class ItAlerte(models.Model):
    _name = 'it.alerte'
    _description = 'Alerte Garantie / Contrat'
    _order = 'date_alerte desc'

    name = fields.Char(string='Titre', required=True)
    type_alerte = fields.Selection([
        ('garantie', 'Fin de garantie'),
        ('contrat', 'Expiration contrat'),
    ], string='Type', required=True)

    equipement_id = fields.Many2one('it.equipement', string='Équipement')
    contrat_id = fields.Many2one('it.contrat', string='Contrat')
    date_alerte = fields.Date(string="Date de l'alerte", default=fields.Date.today)
    jours_restants = fields.Integer(string='Jours restants')
    traite = fields.Boolean(string='Traitée', default=False)
    notes = fields.Text(string='Notes')

    def _generer_alertes(self, delai_garantie=30, delai_contrat=30):
        today = date.today()
        nb_crees = 0

        # --- Alertes garantie équipements ---
        equipements = self.env['it.equipement'].search([
            ('date_fin_garantie', '!=', False),
            ('state', '!=', 'retire'),
        ])
        for eq in equipements:
            jours = (eq.date_fin_garantie - today).days
            if jours <= delai_contrat:
                # Éviter les doublons
                existant = self.search([
                    ('type_alerte', '=', 'garantie'),
                    ('equipement_id', '=', eq.id),
                    ('traite', '=', False),
                ])
                if not existant:
                    self.create({
                        'name': f"Garantie expirante : {eq.name} ({jours}j restants)",
                        'type_alerte': 'garantie',
                        'equipement_id': eq.id,
                        'jours_restants': jours,
                    })
                    nb_crees += 1

        # --- Alertes contrats fournisseurs ---
        contrats = self.env['it.contrat'].search([
            ('date_fin', '!=', False),
            ('state', '=', 'actif'),
        ])
        for contrat in contrats:
            jours = (contrat.date_fin - today).days
            if jours <= delai_garantie:
                existant = self.search([
                    ('type_alerte', '=', 'contrat'),
                    ('contrat_id', '=', contrat.id),
                    ('traite', '=', False),
                ])
                if not existant:
                    self.create({
                        'name': f"Contrat expirant : {contrat.name} ({jours}j restants)",
                        'type_alerte': 'contrat',
                        'contrat_id': contrat.id,
                        'jours_restants': jours,
                    })
                    nb_crees += 1

        return nb_crees

    def action_cron_alertes(self):
        """Méthode appelée par le cron job"""
        self._generer_alertes()