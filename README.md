# LOG8985 - Projet Intégrateur Final
## Projet: BrainInnov inc.

## Superviseur: M. Lévis Thériault
## Développeurs
- Vincent BOOGAART
- Charles DE LAFONTAINE
- Julie-Anne JAEGGI
- Olivier SAINT-CYR
- Einstein Franck TIOMO EPONGO


## Application
- **Description**: contient l'application développée qui intègre les modèles de detection de langages, la traduction et le modèle de diagnostic du cancer du poumon.

#### Dépendances
- Plusieurs dépendances sont nécessaires pour rouler le projet. 

- Il faut donc un ordinateur où ces dépendances sont installées.
    - **[Docker](https://docs.docker.com/get-docker/)**
    - **[Node.js](https://nodejs.org/en/download)**
    - Python 3.10 minimalement installé. Afin de nous facilité la vie nous utilisons [Anaconda](https://www.anaconda.com/download).

#### Démarrage

Avant de partir quoi que ce soit il faut que vous installer les dépendances de la section Dépendances

1. Télécharger et placer les weights aux bons endroits.

Télécharger les weights de tous les modèles à l'aide du script models/utils/drive_downloader.py
```bash
cd models/utils
pip install -r requirements.txt
python drive_downloader.py
```

Sélectionner l'option 2 (Download Weights)\
Après le téléchargement selectionner q pour quitter.\
Ensuite, placer les modèles à leur emplacements en exécutant la commande: 
```bash
bash mv_model_weights.sh
```

2. Configurer les variables d'environnements.\
Copier et renommer le ficher .env.template à .env en exécutant les 2 commandes:
```bash
cd ../../app
cp .env.template .env
```
Ouvrir le fichier .env et remplacer les variables d'environnements. Si elles ne sont pas remplacées, le système est prône à une faille de sécurité.

Vous pouvez utiliser cette commande pour générer un string aléatoire de 64 caractères pour le SECRET_KEY
```bash
openssl rand -base64 64 | tr -d '\n'
```

3. Configuration des ressources du serveurs

Dans le fichier **compose.yaml**, modifier les configurations aux lignes suivantes afin d'allouer les ressources disponibles conformément à votre système.
- Module de traduction (ligne 99)
```
...
    environment:
        PYTHONUNBUFFERED: 1
    ->  TRANSLATION_BATCH_SIZE: 4 # Adjust according to the host
        WRITE_API_URL: "database_write_api:9095"
...
```
```
...
    resources:
        limits:
    ->      cpus: "5"   # Adjust according to the host
    ->      memory: 8GB # Adjust according to the host
...
```
- Module d'inférence (ligne 125)
```
...
    environment:
        PYTHONUNBUFFERED: 1
    ->  INFERENCE_BATCH_SIZE: 8 # Adjust according to the host
        WRITE_API_URL: "database_write_api:9095"
...
```
```
...
    resources:
        limits:
    ->      cpus: "10"  # Adjust according to the host
    ->      memory: 8GB # Adjust according to the host
...
```
Note: Si vous avez de la difficulté à partir le serveur, réduire les ressources allouées.

4. Démarrage du serveur

Pour instancier les conteneurs, exécuter dans le dossier *app/* la commande :

```bash
docker compose up --build
```
Sur **Linux**, exécuter la command suivante:
```bash
sudo docker compose up --build
```
*À noter que la première fois que les images sont construites et les dépendances installées, cela prend environ 10 minutes. La fois d'après, le temps nécessaire sera de 1 minute.*

Le backend est accessible à l'adresse http://localhost:80/

5. Démarrage du client (dans un autre terminal)
Pour partir le **client**, la commande à exécuter est: \
À partir du root du projet
```bash
cd app/client
npm ci
npm start
```
Il sera accessible à l'adresse suivante: http://localhost:4200

Pour la connexion vous pouvez utiliser cet utilisateur:
> Nom d'utilisateur: brainInnov \
> Mot de passe: test

Les autres informations de connexions possibles peuvent être trouvées dans *app/services/authentication/mongo-auth-init.js*

6. Suppression des données (hard reset)

Vous pouvez faire cette commande pour détruire les volumes docker.\
**Attention la commande suivante va détruire toutes les données**
```bash
docker compose down -v
```
Sur **Linux**, exécuter la command suivante:
```bash
sudo docker compose down -v
```
#### Utilisation de l'API
1. Pour envoyer une requête à l'API, l'utilisateur doit s'être préalablement authentifié en envoyant une requête à 
    [POST] http://localhost:80/login 

    avec l'objet :
    
    ```json
    {
     "username": xxx, 
     "passsword": zzz
    }
    ```

    En réponse, il y aura le JSON Web Token (JWT) nécessaire pour effectuer d'autres requêtes.

2. Les routes disponibles sont :

- Téléverser une note clinique brute:\
    [POST] ht<span>tp://<span>localhost:80/preprocess/

    Objet de la rquête sous "form-data":
    ```json
        {"data": fichier_à_téléverser.pdf}
    ```
- Obtenir une note clinique prétraitée (sous format json):\
    [GET] ht<span>tp://<span>localhost:80/preprocess/**filename**

- Obtenir les metadonnées associés aux documents dans le système:\
    [GET] ht<span>tp://<span>localhost:80/files

- Obtenir les metadonnées associés à un document dans le système:\
    [GET] ht<span>tp://<span>localhost:80/file_metadata/**filename**

- Supprimer un document du système:\
    [DELETE] ht<span>tp://<span>localhost:80/files/**file_id**

- Obtenir un rapport:\
    [GET] ht<span>tp://<span>localhost:80/reports/**file_id**
    
- Ajouter des commentaires à un rapport:\
    [POST] ht<span>tp://<span>localhost:80/reports/**id**/comments

- Obtenir les prédictions associés à un rapport:\
    [GET] ht<span>tp://<span>localhost:80/reports/info/**file_id**

- Obtenir tous les rapports générés:\
    [GET] ht<span>tp://<span>localhost:80/reports

- Obtenir une note clinique brute:\
    [GET] ht<span>tp://<span>localhost:80/file/**filename**

### Accès aux jeux de données et poids des modèles

- Pour télécharger les jeux de données et points de contrôle (ou poids des modèles), veuillez exécuter le fichier *Python* utilitaire **drive_downloader.py** au sein de `/models/utils/`. Déplacez votre invité de commandes au sein de ce répertoire et exécutez la commande suivante :

        python drive_downloader.py

#### Architecture des modèles

- **cancer_classifier**: Modèle **[BIOBert](https://www.kaggle.com/code/firozchowdury/bert-unbased-fine-tuning-for-text-classification)** pour l'inférence sur la détection préliminaire du cancer du poumon.

- **translate**:

    1. **fr_to_en_translator.py**: Implémentation du **[modèle de traduction](https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-fr-en)** (du français à l'anglais).

    2. **language_identifier.py**: Implémentation du **[modèle d'identification de langue](https://fasttext.cc/docs/en/language-identification.html)** (français, anglais ou autre langue).

    3. **pipeline_example.py**: Offre un exemple pipeliné et complet qui intègre l'identification de la langue suivi d'une traduction réussie.
