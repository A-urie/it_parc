import io
import xlsxwriter
from odoo import models, fields, api
from odoo.exceptions import UserError
import base64
from datetime import datetime


class ItExportExcelWizard(models.TransientModel):
    _name = 'it.export.excel.wizard'
    _description = 'Export Excel du parc informatique'

    type_export = fields.Selection([
        ('inventaire', 'Inventaire complet'),
        ('maintenance', 'Synthèse des coûts de maintenance'),
        ('contrats', 'Contrats expirant dans 60 jours'),
    ], string='Type d\'export', required=True, default='inventaire')

    def action_exporter(self):
        self.ensure_one()
        if self.type_export == 'inventaire':
            return self._export_inventaire()
        elif self.type_export == 'maintenance':
            return self._export_maintenance()
        elif self.type_export == 'contrats':
            return self._export_contrats()

    def _export_inventaire(self):
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        sheet = workbook.add_worksheet('Inventaire')

        # Styles
        header_format = workbook.add_format({
            'bold': True, 'bg_color': '#1F4E79', 'font_color': 'white',
            'border': 1, 'align': 'center'
        })
        cell_format = workbook.add_format({'border': 1})
        date_format = workbook.add_format({'border': 1, 'num_format': 'dd/mm/yyyy'})

        # En-têtes
        headers = ['Référence', 'Nom', 'Catégorie', 'Marque', 'Modèle',
                   'N° Série', 'Site', 'Localisation', 'Employé',
                   'Valeur achat', 'Date achat', 'Fin garantie', 'État']
        for col, header in enumerate(headers):
            sheet.write(0, col, header, header_format)
            sheet.set_column(col, col, 18)

        # Données
        equipements = self.env['it.equipement'].search([])
        for row, eq in enumerate(equipements, start=1):
            sheet.write(row, 0, eq.reference or '', cell_format)
            sheet.write(row, 1, eq.name or '', cell_format)
            sheet.write(row, 2, dict(eq._fields['categorie'].selection).get(eq.categorie, ''), cell_format)
            sheet.write(row, 3, eq.marque or '', cell_format)
            sheet.write(row, 4, eq.modele or '', cell_format)
            sheet.write(row, 5, eq.numero_serie or '', cell_format)
            sheet.write(row, 6, dict(eq._fields['site'].selection).get(eq.site, ''), cell_format)
            sheet.write(row, 7, eq.localisation or '', cell_format)
            sheet.write(row, 8, eq.employe_id.name if eq.employe_id else '', cell_format)
            sheet.write(row, 9, eq.valeur_achat or 0, cell_format)
            sheet.write(row, 10, eq.date_achat.strftime('%d/%m/%Y') if eq.date_achat else '', cell_format)
            sheet.write(row, 11, eq.date_fin_garantie.strftime('%d/%m/%Y') if eq.date_fin_garantie else '', cell_format)
            sheet.write(row, 12, dict(eq._fields['state'].selection).get(eq.state, ''), cell_format)

        workbook.close()
        output.seek(0)
        xlsx_data = base64.b64encode(output.read())

        attachment = self.env['ir.attachment'].create({
            'name': f'inventaire_parc_{datetime.now().strftime("%Y%m%d")}.xlsx',
            'type': 'binary',
            'datas': xlsx_data,
            'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        })

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'self',
        }

    def _export_maintenance(self):
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        sheet = workbook.add_worksheet('Coûts Maintenance')

        header_format = workbook.add_format({
            'bold': True, 'bg_color': '#1F4E79', 'font_color': 'white',
            'border': 1, 'align': 'center'
        })
        cell_format = workbook.add_format({'border': 1})
        money_format = workbook.add_format({'border': 1, 'num_format': '#,##0 FCFA'})

        headers = ['Équipement', 'Référence', 'Nb interventions', 'Coût total (FCFA)']
        for col, header in enumerate(headers):
            sheet.write(0, col, header, header_format)
            sheet.set_column(col, col, 25)

        equipements = self.env['it.equipement'].search([])
        for row, eq in enumerate(equipements, start=1):
            sheet.write(row, 0, eq.name or '', cell_format)
            sheet.write(row, 1, eq.reference or '', cell_format)
            sheet.write(row, 2, eq.nb_interventions, cell_format)
            sheet.write(row, 3, eq.cout_total_maintenance, money_format)

        workbook.close()
        output.seek(0)
        xlsx_data = base64.b64encode(output.read())

        attachment = self.env['ir.attachment'].create({
            'name': f'couts_maintenance_{datetime.now().strftime("%Y%m%d")}.xlsx',
            'type': 'binary',
            'datas': xlsx_data,
            'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        })

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'self',
        }

    def _export_contrats(self):
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output)
        sheet = workbook.add_worksheet('Contrats 60 jours')

        header_format = workbook.add_format({
            'bold': True, 'bg_color': '#1F4E79', 'font_color': 'white',
            'border': 1, 'align': 'center'
        })
        cell_format = workbook.add_format({'border': 1})
        warning_format = workbook.add_format({'border': 1, 'bg_color': '#FFD700'})
        danger_format = workbook.add_format({'border': 1, 'bg_color': '#FF6B6B'})

        headers = ['Nom contrat', 'Fournisseur', 'Type', 'Date fin', 'Jours restants', 'Montant (FCFA)', 'État']
        for col, header in enumerate(headers):
            sheet.write(0, col, header, header_format)
            sheet.set_column(col, col, 22)

        contrats = self.env['it.contrat'].search([('jours_restants', '<=', 60)])
        for row, ct in enumerate(contrats, start=1):
            fmt = danger_format if ct.jours_restants < 0 else warning_format
            sheet.write(row, 0, ct.name or '', fmt)
            sheet.write(row, 1, ct.fournisseur_id.name if ct.fournisseur_id else '', fmt)
            sheet.write(row, 2, dict(ct._fields['type_contrat'].selection).get(ct.type_contrat, ''), fmt)
            sheet.write(row, 3, ct.date_fin.strftime('%d/%m/%Y') if ct.date_fin else '', fmt)
            sheet.write(row, 4, ct.jours_restants, fmt)
            sheet.write(row, 5, ct.montant, fmt)
            sheet.write(row, 6, dict(ct._fields['state'].selection).get(ct.state, ''), fmt)

        workbook.close()
        output.seek(0)
        xlsx_data = base64.b64encode(output.read())

        attachment = self.env['ir.attachment'].create({
            'name': f'contrats_expiration_{datetime.now().strftime("%Y%m%d")}.xlsx',
            'type': 'binary',
            'datas': xlsx_data,
            'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        })

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'self',
        }