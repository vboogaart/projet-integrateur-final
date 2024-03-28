# LOG8985 - Projet Intégrateur Final
## Projet: BrainInnov inc.

## Superviseur: M. Lévis Thériault
## Développeurs
- Vincent BOOGAART
- Charles DE LAFONTAINE
- Julie-Anne JAEGGI
- Olivier SAINT-CYR
- Einstein Franck TIOMO EPONGO

## Architecture

### >>> app <<<
- **Description**: contient l'application développée qui intègre le modèle IA.

#### Dépendances
- Plusieurs dépendances sont nécessaires pour rouler le projet. 

- Il faut donc un ordinateur où **[Docker](https://docs.docker.com/get-docker/)** et **[Node.js](https://nodejs.org/en/download)** sont installés.

#### Utilisation
A. Pour partir le **l'application dorsale (*backend*)**, voici les étapes à effectuer:

1. Télécharger les checkpoints du modèle à utiliser pour l'inférence.
2. Copier les fichiers dans le répertoire */Modele/bert/*
3. Exécuter la commande à partir du dossier */app* :
    
        python export_checkpoint.py
4. Copier le fichier *.env template*, le renommer à .env et remplir les champs indiqués.

5. Pour instancier les conteneurs, exécuter dans le dossier *app/services/* la commande :

        docker-compose up --build

    *À noter que la première fois que les images sont construits et les dépendances installées, cela prends environ 10 minutes. La fois d'après, le temps nécessaire sera de 1 minute.*

Le backend est accessible à l'adresse http://localhost:80/

B. Pour partir le **client**, la commande à exécuter est:

    npm start

Il sera accessible à l'addresse suivante: http://localhost:4200

C. **API**
1. Pour envoyer une requête à l'API, l'utilisateur doit s'être préalablement authentifié en envoyant une requête à 
    [POST] http://localhost:80/login 

    avec l'objet :
    
    ```json
    {
     "username": xxx, 
     "passsword": zzz
    }
    ```

    En réponse, il y aura le Jason Web Token (JWT) nécessaire pour effectuer d'autres requêtes.

2. Les routes disponibles sont :
- Obtenir une note clinique brute:\
    [GET] ht<span>tp://<span>localhost:80/preprocess/filename

- Téléverser une note clinique brute:\
    [POST] ht<span>tp://<span>localhost:80/preprocess/

    Objet de la rquête sous "form-data":
    ```json
        {"data": fichier_à_téléverser.pdf}
    ```
- Obtenir une note clinique prétraitée:\
    [GET] TBD    

- Obtenir le nom des fichiers traités:\
    [GET] ht<span>tp://<span>localhost:80/files/\ 

- Obtenir un rapport:\
    [GET] ht<span>tp://<span>localhost:80/reports/id


### >>> models <<<

- Pour télécharger les jeux de données et points de contrôle (ou poids des modèles), veuillez exécuter le fichier *Python* utilitaire **drive_downloader.py** au sein de `/models/utils/`. Déplacez votre invité de commandes au sein de ce répertoire et exécutez la commande suivante :

        python drive_downloader.py

#### Architecture

- **cancer_classifier**: Modèle **[BIOBert](https://www.kaggle.com/code/firozchowdury/bert-unbased-fine-tuning-for-text-classification)** pour l'inférence sur la détection préliminaire du cancer du poumon.

- **translate**:

    1. **fr_to_en_translator.py**: Implémentation du **[modèle de traduction](https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-fr-en)** (du français à l'anglais).

    2. **language_identifier.py**: Implémentation du **[modèle d'identification de langue](https://fasttext.cc/docs/en/language-identification.html)** (français, anglais ou autre langue).

    3. **pipeline_example.py**: Offre un exemple pipeliné et complet qui intègre l'identification de la langue suivi d'une traduction réussie.
