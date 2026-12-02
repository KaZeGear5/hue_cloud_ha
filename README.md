# Philips Hue (Cloud) pour Home Assistant

Pilotez vos lampes Philips Hue **via le cloud Philips**, sans être sur le même réseau que le pont :
vous vous connectez avec votre compte Hue dans le navigateur, et c'est tout.

## Installation (HACS)

1. HACS → ⋮ → **Dépôts personnalisés** → ajoutez l'URL de ce dépôt, catégorie **Intégration**.
2. Installez **Philips Hue (Cloud)**, puis redémarrez Home Assistant.

## Configuration

**Une seule fois** (limite imposée par Philips : pas de connexion directe par mot de passe) :

1. Créez un compte sur <https://developers.meethue.com> → *Remote API apps* → *Add new Remote API app*.
2. Dans *Callback URL*, mettez `https://my.home-assistant.io/redirect/oauth`.
3. Dans Home Assistant : **Paramètres → Appareils et services → ⋮ → Identifiants d'application** → ajoutez *Philips Hue (Cloud)* avec le **Client ID / Client Secret** de l'étape 1.

Ensuite, pour chaque connexion :

**Ajouter une intégration → Philips Hue (Cloud)** → page de connexion Philips (email + mot de passe) → *Autoriser*. Terminé.

Votre mot de passe n'est jamais vu ni stocké par Home Assistant.

## Fonctionnalités

- Lampes : on/off, luminosité, couleur (teinte/saturation), température de couleur, transition
- Détection automatique des nouvelles lampes
- Rafraîchissement toutes les 30 s (limites de l'API cloud)

## Limites

- Passe par Internet : plus lent que l'intégration Hue locale native de Home Assistant.
- L'API distante Philips est limitée en débit. Les capteurs, pièces et scènes ne sont pas encore gérés.

## Licence

MIT
