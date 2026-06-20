from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import date


class ItEquipement(models.Model):
    _name = 'it.equipement'
    _description = 'Équipement Informatique'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'name'

    # Informations générales
    name = fields.Char(
        string='Nom de l\'équipement',
        required=True,
        tracking=True
    )
    reference = fields.Char(
        string='Référence interne',
        readonly=True,
        default='Nouveau'
    )
    categorie = fields.Selection([
        ('poste_travail', 'Poste de travail'),
        ('serveur', 'Serveur'),
        ('imprimante', 'Imprimante'),
        ('reseau', 'Équipement réseau'),
        ('telephone', 'Téléphone IP'),
        ('autre', 'Autre'),
    ], string='Catégorie', required=True, tracking=True)

    marque = fields.Char(string='Marque')
    modele = fields.Char(string='Modèle')
    numero_serie = fields.Char(
        string='Numéro de série',
        required=True,
        tracking=True
    )

    # Informations financières
    valeur_achat = fields.Float(string='Valeur d\'achat (FCFA)')
    date_achat = fields.Date(string='Date d\'achat')

    # Garantie
    date_fin_garantie = fields.Date(string='Fin de garantie', tracking=True)
    garantie_expiree = fields.Boolean(
        string='Garantie expirée',
        compute='_compute_garantie_expiree',
        store=True
    )
    jours_avant_expiration = fields.Integer(
        string='Jours avant expiration garantie',
        compute='_compute_garantie_expiree',
        store=True
    )

    # Localisation
    site = fields.Selection([
        ('abidjan_1', 'Abidjan - Site 1'),
        ('abidjan_2', 'Abidjan - Site 2'),
        ('bouake', 'Bouaké'),
    ], string='Site', tracking=True)
    localisation = fields.Char(string='Localisation précise (bureau, salle...)')

    # Affectation courante
    employe_id = fields.Many2one(
        'hr.employee',
        string='Employé affecté',
        tracking=True
    )
    departement_id = fields.Many2one(
        'hr.department',
        string='Département',
        tracking=True
    )

    # Workflow état
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('affecte', 'Affecté'),
        ('maintenance', 'En maintenance'),
        ('retire', 'Retiré'),
    ], string='État', default='brouillon', tracking=True)

    # Relations
    affectation_ids = fields.One2many(
        'it.affectation',
        'equipement_id',
        string='Historique des affectations'
    )
    intervention_ids = fields.One2many(
        'it.intervention',
        'equipement_id',
        string='Interventions'
    )
    contrat_ids = fields.Many2many(
        'it.contrat',
        string='Contrats'
    )
    alerte_ids = fields.One2many(
        'it.alerte',
        'equipement_id',
        string='Alertes'
    )

    # Compteurs
    nb_interventions = fields.Integer(
        string='Nb interventions',
        compute='_compute_nb_interventions'
    )
    cout_total_maintenance = fields.Float(
        string='Coût total maintenance (FCFA)',
        compute='_compute_cout_total'
    )

    notes = fields.Text(string='Notes')

    # -------------------------------------------------------
    # Contrainte : numéro de série unique
    # -------------------------------------------------------
    _sql_constraints = [
        ('numero_serie_unique', 'UNIQUE(numero_serie)',
         'Ce numéro de série existe déjà dans le système.')
    ]

    # -------------------------------------------------------
    # Séquence automatique
    # -------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('reference', 'Nouveau') == 'Nouveau':
                vals['reference'] = self.env['ir.sequence'].next_by_code(
                    'it.equipement.sequence'
                ) or 'Nouveau'
        return super().create(vals_list)

    # -------------------------------------------------------
    # Calculs
    # -------------------------------------------------------
    @api.depends('date_fin_garantie')
    def _compute_garantie_expiree(self):
        today = date.today()
        for rec in self:
            if rec.date_fin_garantie:
                delta = (rec.date_fin_garantie - today).days
                rec.jours_avant_expiration = delta
                rec.garantie_expiree = delta < 0
            else:
                rec.jours_avant_expiration = 0
                rec.garantie_expiree = False

    @api.depends('intervention_ids')
    def _compute_nb_interventions(self):
        for rec in self:
            rec.nb_interventions = len(rec.intervention_ids)

    @api.depends('intervention_ids.cout')
    def _compute_cout_total(self):
        for rec in self:
            rec.cout_total_maintenance = sum(
                rec.intervention_ids.mapped('cout')
            )

    # -------------------------------------------------------
    # Transitions de workflow
    # -------------------------------------------------------
    def action_affecter(self):
        self.state = 'affecte'

    def action_mettre_en_maintenance(self):
        self.state = 'maintenance'

    def action_retirer(self):
        self.state = 'retire'

    def action_remettre_brouillon(self):
        self.state = 'brouillon'
    def action_open_reaffectation_wizard(self):
        return {
        'name': 'Réaffecter l\'équipement',
        'type': 'ir.actions.act_window',
        'res_model': 'it.reaffectation.wizard',
        'view_mode': 'form',
        'target': 'new',
        'context': {'default_equipement_id': self.id},
    }

        