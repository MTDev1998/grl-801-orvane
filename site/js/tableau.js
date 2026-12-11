// Indicateurs du tableau de bord, chargés depuis /api/stats :
// à l'ouverture, puis une fois par minute au plus, et seulement si l'onglet est visible.
// Le bouton « Actualiser » permet une mise à jour à la demande.
(function () {
  var etat = document.getElementById('etat');
  var dernier = 0;

  function afficher(id, valeur) {
    document.getElementById(id).textContent = valeur;
  }

  function rafraichir() {
    dernier = Date.now();
    fetch('/api/stats')
      .then(function (r) {
        if (!r.ok) { throw new Error(r.status); }
        return r.json();
      })
      .then(function (s) {
        afficher('k-factures', s.factures_du_mois);
        afficher('k-devis', s.devis_en_attente);
        afficher('k-ca', s.chiffre_affaires.toLocaleString('fr-FR') + ' €');
        etat.textContent = 'Mis à jour à ' + new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' }) + '.';
      })
      .catch(function () {
        etat.textContent = 'Indicateurs indisponibles pour le moment. Vérifiez le réseau, puis « Actualiser ».';
      });
  }

  function siVisible() {
    // Rien en arrière-plan, et jamais plus d'une requête automatique par minute.
    if (!document.hidden && Date.now() - dernier >= 60000) { rafraichir(); }
  }

  rafraichir();
  setInterval(siVisible, 60000);
  document.addEventListener('visibilitychange', siVisible);
  document.getElementById('actualiser').addEventListener('click', rafraichir);
})();
