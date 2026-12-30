<?php
// Installé sur https://aim.re/ilm/proposer.php : l'hébergement d'ilm.re refuse PHP. Ne pas envoyer ce fichier sur ilm.re.
// Reçoit une proposition de ressource et l'enregistre à côté de public_html, hors de la partie servie au public.
// Rien n'est publié : les fichiers sont relus, vérifiés, puis validés à la main.
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
header('Vary: Origin');

function repondre(int $code, array $corps): void {
    http_response_code($code);
    echo json_encode($corps, JSON_UNESCAPED_UNICODE);
    exit;
}

const TEXTES = ['nom' => 160, 'usage' => 600, 'auteur' => 200, 'autresLiens' => 1500, 'details' => 3000, 'prixDetail' => 400,
    'sources' => 1500, 'pointsForts' => 1500, 'limites' => 1500, 'motsCles' => 400, 'contactNom' => 120, 'message' => 1500];
const CHOIX = ['prix', 'niveau', 'horsLigne', 'publicite', 'ia', 'essai', 'profil'];
const LISTES = ['domaines', 'types', 'fonctions', 'usages', 'public', 'langues', 'plateformes', 'reunion'];
const LIENS = ['lien', 'lienAndroid', 'lienIos', 'lienAuteur'];

$origine = $_SERVER['HTTP_ORIGIN'] ?? '';
if (!in_array($origine, ['https://ilm.re', 'https://www.ilm.re'], true)) repondre(403, ['erreur' => 'Envoi refusé.']);
header('Access-Control-Allow-Origin: ' . $origine);
$methode = $_SERVER['REQUEST_METHOD'] ?? '';
if ($methode === 'OPTIONS') {
    header('Access-Control-Allow-Methods: POST');
    header('Access-Control-Allow-Headers: Content-Type');
    header('Access-Control-Max-Age: 86400');
    http_response_code(204);
    exit;
}
if ($methode !== 'POST') repondre(405, ['erreur' => 'Méthode non autorisée.']);
$brut = file_get_contents('php://input', false, null, 0, 40001);
if ($brut === false || strlen($brut) > 40000) repondre(413, ['erreur' => 'Proposition trop longue.']);
$recu = json_decode($brut, true, 6);
if (!is_array($recu)) repondre(400, ['erreur' => 'Données illisibles.']);
// Piège à robots : champ invisible rempli, ou formulaire envoyé en moins de trois secondes.
if (!empty($recu['site2']) || (int)($recu['duree'] ?? 0) < 3) repondre(422, ['erreur' => 'Envoi trop rapide. Attendez quelques secondes, puis renvoyez.']);

$propre = static function ($v, int $max): string {
    if (!is_string($v) || !preg_match('//u', $v)) return '';
    $v = trim((string)preg_replace('/[^\P{C}\n]/u', '', $v));
    return preg_match('/^.{0,' . $max . '}/us', $v, $m) ? $m[0] : '';
};
$f = [];
foreach (TEXTES as $k => $max) if (($v = $propre($recu[$k] ?? '', $max)) !== '') $f[$k] = $v;
foreach (CHOIX as $k) if (($v = $propre($recu[$k] ?? '', 60)) !== '') $f[$k] = $v;
foreach (LISTES as $k) {
    $l = [];
    foreach (array_slice(is_array($recu[$k] ?? null) ? $recu[$k] : [], 0, 40) as $v) if (($v = $propre($v, 60)) !== '') $l[] = $v;
    if ($l) $f[$k] = array_values(array_unique($l));
}
foreach (LIENS as $k) {
    $v = $propre($recu[$k] ?? '', 500);
    if ($v === '') continue;
    if (!preg_match('~^https?://[^\s/.]+\.[^\s]+$~iu', $v)) repondre(422, ['erreur' => 'Un lien n’est pas valide.', 'champ' => $k]);
    $f[$k] = $v;
}
$courriel = $propre($recu['contactCourriel'] ?? '', 200);
if ($courriel !== '') {
    if (!filter_var($courriel, FILTER_VALIDATE_EMAIL)) repondre(422, ['erreur' => 'Le courriel n’est pas valide.', 'champ' => 'contactCourriel']);
    $f['contactCourriel'] = $courriel;
}
foreach (['nom', 'lien', 'domaines', 'usage'] as $k) if (empty($f[$k])) repondre(422, ['erreur' => 'Il manque une information obligatoire.', 'champ' => $k]);

// public_html/ilm/proposer.php -> dossier ilm-propositions, voisin de public_html. Refuser d'écrire ailleurs.
if (basename(dirname(__DIR__)) !== 'public_html') repondre(500, ['erreur' => 'Enregistrement impossible pour le moment.']);
$dossier = dirname(__DIR__, 2) . '/ilm-propositions';
if (!is_dir($dossier) && !mkdir($dossier, 0700)) repondre(500, ['erreur' => 'Enregistrement impossible pour le moment.']);

// Limites : 5 envois par heure et par adresse, 100 par jour. L'adresse IP n'est jamais conservée, seulement une empreinte du jour.
$sel = "$dossier/sel.php";
if (!is_file($sel)) file_put_contents($sel, '<?php exit; ?>' . bin2hex(random_bytes(16)), LOCK_EX);
$jour = gmdate('Ymd');
$qui = substr(hash_hmac('sha256', $jour . ($_SERVER['REMOTE_ADDR'] ?? ''), (string)file_get_contents($sel)), 0, 16);
$h = fopen("$dossier/compteur.php", 'c+');
if (!$h || !flock($h, LOCK_EX)) repondre(500, ['erreur' => 'Enregistrement impossible pour le moment.']);
$c = json_decode(substr((string)stream_get_contents($h), 14), true);
if (!is_array($c) || ($c['jour'] ?? '') !== $jour) $c = ['jour' => $jour, 'total' => 0, 'envois' => []];
$recents = array_values(array_filter($c['envois'][$qui] ?? [], static fn($t) => $t > time() - 3600));
if ($c['total'] >= 100 || count($recents) >= 5) repondre(429, ['erreur' => 'Trop d’envois. Réessayez plus tard.']);

$numero = $jour . '-' . strtoupper(bin2hex(random_bytes(4)));
$fiche = ['numero' => $numero, 'recue' => gmdate('c'), 'suivi' => 'Nouvelle'] + $f;
// L'en-tête « exit » empêche la lecture du contenu même si le fichier est demandé directement.
$texte = "<?php exit; ?>\n" . json_encode($fiche, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT | JSON_HEX_TAG);
if (file_put_contents("$dossier/$numero.php", $texte, LOCK_EX) === false) repondre(500, ['erreur' => 'Enregistrement impossible pour le moment.']);
$recents[] = time();
$c['envois'][$qui] = $recents;
$c['total']++;
ftruncate($h, 0);
rewind($h);
fwrite($h, '<?php exit; ?>' . json_encode($c));
fclose($h);
repondre(201, ['ok' => true, 'numero' => $numero]);
