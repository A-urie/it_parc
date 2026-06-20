from odoo import models, fields, api


class ItIntervention(models.Model):
    _name = 'it.intervention'
    _description = 'Intervention / Maintenance'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_debut desc'

    name = fields.Char(string='Titre', required=True)
    equipement_id = fields.Many2one(
        'it.equipement',
        string='Équipement',
        required=True,
        ondelete='cascade'
    )
    type_intervention = fields.Selection([
        ('corrective', 'Corrective'),
        ('preventive', 'Préventive'),
    ], string='Type', required=True, default='corrective')

    technicien_id = fields.Many2one(
        'hr.employee',
        string='Technicien'
    )
    date_debut = fields.Datetime(
        string='Date début',
        required=True,
        default=fields.Datetime.now
    )
    date_fin = fields.Datetime(string='Date fin')
    duree = fields.Float(
        string='Durée (heures)',
        compute='_compute_duree',
        store=True
    )
    cout = fields.Float(string='Coût (FCFA)')
    rapport = fields.Text(string='Rapport d\'intervention')

    state = fields.Selection([
        ('planifie', 'Planifiée'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminée'),
    ], string='État', default='planifie', tracking=True)

    @api.depends('date_debut', 'date_fin')
    def _compute_duree(self):
        for rec in self:
            if rec.date_debut and rec.date_fin:
                delta = rec.date_fin - rec.date_debut
                rec.duree = delta.total_seconds() / 3600
            else:
                rec.duree = 0.0

    def action_demarrer(self):
        self.state = 'en_cours'

    def action_terminer(self):
        self.state = 'termine'