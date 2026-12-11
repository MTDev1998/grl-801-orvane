// Rafraîchit les indicateurs en continu
function rafraichir() {
  fetch('/api/stats').then(r => r.json()).then(s => {
    document.getElementById('k-factures').textContent = s.factures_du_mois;
    document.getElementById('k-devis').textContent = s.devis_en_attente;
    document.getElementById('k-ca').textContent = s.chiffre_affaires + ' €';
  });
}
rafraichir();
setInterval(rafraichir, 2000);
