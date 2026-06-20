from odoo import models, fields, api


class ItReaffectationWizard(models.TransientModel):
    _name = 'it.reaffectation.wizard'
    _description = 'Wizard de réaffectation d\'équipement'

    equipement_id = fields.Many2one(
        'it.equipement',
        string='Équipement',
        required=True,
        default=lambda self: self._context.get('active_id')
    )
    employe_id = fields.Many2one(
        'hr.employee',
        string='Nouvel employé',
        required=True
    )
    departement_id = fields.Many2one(
        'hr.department',
        string='Nouveau département',
        required=True
    )
    motif = fields.Text(
        string='Motif de la réaffectation',
        required=True
    )
    date_affectation = fields.Date(
        string='Date d\'affectation',
        required=True,
        default=fields.Date.today
    )

    def action_reaffecter(self):
        """Réaffecte l'équipement et crée un historique"""
        self.ensure_one()
        equipement = self.equipement_id
        
        # Clôturer l'affectation précédente
        old_affectation = self.env['it.affectation'].search([
            ('equipement_id', '=', equipement.id),
            ('date_retour', '=', False)
        ], limit=1)
        
        if old_affectation:
            old_affectation.write({
                'date_retour': self.date_affectation,
                'motif': self.motif
            })
        
        # Créer la nouvelle affectation
        self.env['it.affectation'].create({
            'equipement_id': equipement.id,
            'employe_id': self.employe_id.id,
            'departement_id': self.departement_id.id,
            'date_affectation': self.date_affectation,
            'motif': self.motif
        })
        
        # Mettre à jour l'équipement
        equipement.write({
            'employe_id': self.employe_id.id,
            'departement_id': self.departement_id.id,
            'state': 'affecte'
        })
        
        return {'type': 'ir.actions.act_window_close'}
