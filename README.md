# LOG8985 - Projet Intégrateur Final
## Projet: BrainInnov inc.

### Superviseur: M. Lévis Thériault
### Développeurs:
- Vincent BOOGAART
- Charles DE LAFONTAINE
- Julie-Anne JAEGGI
- Olivier SAINT-CYR
- Einstein Franck TIOMO EPONGO

### Architecture

#### Model
- **Description**: relié au développement du modèle IA d'inférence du cancer du poumon.
- Plusieurs modèles sont développés, mais sont essentiellement scindés en deux parties: les modèles développés sur le dataset public (**Public**), et un second répertoire (**Private**) qui sont ceux développés sur le dataset privé (obtenu plus tard au sein de la session).
- Pour chaque modèle développé, des métriques sont fournies pour les comparer et, en vain, choisir le meilleur. Les résultats obtenus sont aussi intéressants à présenter au fur et à mesure au client.
- Pour chaque modèle développé, des références appropriées sont fournies à même les calepins Jupyter.
- Deux calepins globaux sont prévus (un par dataset) qui contiennent l'intégralité du développement jusqu'à maintenant. Advenant une lisibilité médiocre et un calepin surpassant X nombre de pages, lesdits calepins seront scindés à nouveau.

#### App
- **Description**: contient l'application développée qui intègre le modèle IA.
### Installation
## Dépendances
Plusieurs dépendances sont nécessaires pour rouler le projet. Il faut donc un ordinateur où il est installé Docker (https://docs.docker.com/get-docker/) et Node.js (https://nodejs.org/en/download)

## Utilisation
A. Pour partir le **backend**, voici les étapes à effectuer:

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
