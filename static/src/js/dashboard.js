/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, onMounted, useState } from "@odoo/owl";

export class ItParcDashboard extends Component {
    static template = "it_parc.Dashboard";

    setup() {
        this.orm = useService("orm");
        this.state = useState({
            total_equipements: 0,
            equipements_affectes: 0,
            equipements_maintenance: 0,
            garanties_expirees: 0,
            cout_total: 0,
            contrats_actifs: 0,
            alertes_non_traitees: 0,
            categories: [],
            etats: [],
            tickets_nouveaux: 0,
            tickets_en_cours: 0,
            tickets_resolus: 0,
        });

        onMounted(async () => {
    await this.loadData();
    // Attendre que OWL mette à jour le DOM
    setTimeout(() => {
        this.renderCharts();
    }, 100);
        });
    }

    async loadData() {
        // Total équipements
        const equipements = await this.orm.searchRead(
            "it.equipement", [], 
            ["state", "garantie_expiree", "categorie", "cout_total_maintenance"]
        );
        
        this.state.total_equipements = equipements.length;
        this.state.equipements_affectes = equipements.filter(e => e.state === "affecte").length;
        this.state.equipements_maintenance = equipements.filter(e => e.state === "maintenance").length;
        this.state.garanties_expirees = equipements.filter(e => e.garantie_expiree).length;
        this.state.cout_total = equipements.reduce((sum, e) => sum + (e.cout_total_maintenance || 0), 0);

        // Catégories
        const categoriesCount = {};
        equipements.forEach(e => {
            categoriesCount[e.categorie] = (categoriesCount[e.categorie] || 0) + 1;
        });
        this.state.categories = Object.entries(categoriesCount).map(([k, v]) => ({ label: k, value: v }));

        // États
        const etatsCount = {};
        equipements.forEach(e => {
            etatsCount[e.state] = (etatsCount[e.state] || 0) + 1;
        });
        this.state.etats = Object.entries(etatsCount).map(([k, v]) => ({ label: k, value: v }));

        // Contrats actifs
        const contrats = await this.orm.searchCount("it.contrat", [["state", "=", "actif"]]);
        this.state.contrats_actifs = contrats;

        // Alertes non traitées
        const alertes = await this.orm.searchCount("it.alerte", [["traite", "=", false]]);
        this.state.alertes_non_traitees = alertes;
        // Tickets
        const tickets_nouveaux = await this.orm.searchCount("it.ticket", [["state", "=", "nouveau"]]);
        const tickets_en_cours = await this.orm.searchCount("it.ticket", [["state", "=", "en_cours"]]);
        const tickets_resolus = await this.orm.searchCount("it.ticket", [["state", "=", "resolu"]]);
        this.state.tickets_nouveaux = tickets_nouveaux;
        this.state.tickets_en_cours = tickets_en_cours;
        this.state.tickets_resolus = tickets_resolus;
    }

    renderCharts() {
        // Graphique catégories
        const ctxCat = document.getElementById("chartCategories");
        if (ctxCat && this.state.categories.length > 0) {
            new Chart(ctxCat, {
                type: "doughnut",
                data: {
                    labels: this.state.categories.map(c => c.label),
                    datasets: [{
                        data: this.state.categories.map(c => c.value),
                        backgroundColor: ["#4e73df","#1cc88a","#36b9cc","#f6c23e","#e74a3b","#858796"],
                    }]
                },
                options: { responsive: true, maintainAspectRatio: false }
            });
        }

        // Graphique états
        const ctxEtat = document.getElementById("chartEtats");
        if (ctxEtat && this.state.etats.length > 0) {
            new Chart(ctxEtat, {
                type: "bar",
                data: {
                    labels: this.state.etats.map(e => e.label),
                    datasets: [{
                        label: "Équipements",
                        data: this.state.etats.map(e => e.value),
                        backgroundColor: ["#4e73df","#1cc88a","#f6c23e","#e74a3b"],
                    }]
                },
                options: { responsive: true, maintainAspectRatio: false }
            });
        }
    }
}

registry.category("actions").add("it_parc.dashboard", ItParcDashboard);