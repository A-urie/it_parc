from odoo import models, fields, api
from datetime import date


class ItContrat(models.Model):
    _name = 'it.contrat'
    _description = 'Contrat Fournisseur'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Nom du contrat', required=True)
    fournisseur_id = fields.Many2one(
        'res.partner',
        string='Fournisseur',
        required=True
    )
    type_contrat = fields.Selection([
        ('maintenance', 'Maintenance'),
        ('licence', 'Licence'),
        ('support', 'Support'),
    ], string='Type', required=True)

    date_debut = fields.Date(string='Date de début', required=True)
    date_fin = fields.Date(string='Date de fin', required=True, tracking=True)
    montant = fields.Float(string='Montant (FCFA)')

    jours_restants = fields.Integer(
        string='Jours restants',
        compute='_compute_jours_restants',
        store=True
    )
    expire = fields.Boolean(
        string='Expiré',
        compute='_compute_jours_restants',
        store=True
    )

    equipement_ids = fields.Many2many(
        'it.equipement',
        string='Équipements couverts'
    )
    notes = fields.Text(string='Notes')

    state = fields.Selection([
        ('actif', 'Actif'),
        ('expire', 'Expiré'),
        ('renouvele', 'Renouvelé'),
    ], string='État', default='actif', tracking=True)

    @api.depends('date_fin')
    def _compute_jours_restants(self):
        today = date.today()
        for rec in self:
            if rec.date_fin:
                delta = (rec.date_fin - today).days
                rec.jours_restants = delta
                rec.expire = delta < 0
            else:
                rec.jours_restants = 0
                rec.expire = False