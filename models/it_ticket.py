from odoo import models, fields, api

class ItTicket(models.Model):
    _name = 'it.ticket'
    _description = 'Ticket d\'intervention'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Référence', required=True, copy=False,
                       readonly=True, default='Nouveau')
    demandeur_id = fields.Many2one('res.users', string='Demandeur',
                                   default=lambda self: self.env.user, required=True)
    equipement_id = fields.Many2one('it.equipement', string='Équipement', required=True)
    description = fields.Text(string='Description du problème', required=True)
    priorite = fields.Selection([
        ('0', 'Faible'),
        ('1', 'Normale'),
        ('2', 'Haute'),
        ('3', 'Urgente'),
    ], string='Priorité', default='1')
    state = fields.Selection([
        ('nouveau', 'Nouveau'),
        ('en_cours', 'En cours'),
        ('resolu', 'Résolu'),
        ('annule', 'Annulé'),
    ], string='État', default='nouveau', tracking=True)
    technicien_id = fields.Many2one('res.users', string='Technicien assigné')
    intervention_id = fields.Many2one('it.intervention', string='Intervention liée')
    date_creation = fields.Datetime(string='Date de création', default=fields.Datetime.now)
    date_resolution = fields.Datetime(string='Date de résolution')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nouveau') == 'Nouveau':
                vals['name'] = self.env['ir.sequence'].next_by_code('it.ticket') or 'Nouveau'
        return super().create(vals_list)

    def action_prendre_en_charge(self):
        self.write({'state': 'en_cours', 'technicien_id': self.env.user.id})

    def action_resoudre(self):
        self.write({'state': 'resolu', 'date_resolution': fields.Datetime.now()})

    def action_annuler(self):
        self.write({'state': 'annule'})

    def action_nouveau(self):
        self.write({'state': 'nouveau'})