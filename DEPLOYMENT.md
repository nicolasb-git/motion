# 🌡️ Motion Detection System with Temperature Monitoring

## 📁 Structure du Projet

```
motion/
├── backend/                    # 🍓 Code pour Raspberry Pi
│   ├── main_picamera2.py       # Serveur principal avec API
│   ├── control_display.py      # Script de contrôle
│   ├── config.py              # Configuration
│   ├── requirements.txt       # Dépendances Python
│   └── test_*.py             # Scripts de test
│
└── frontend/                   # 💻 Interface web (Windows local)
    ├── index.html             # Page principale
    ├── script.js              # Logique JavaScript
    ├── styles.css             # Styles CSS
    ├── server.py              # Serveur web simple
    └── server_enhanced.py     # Serveur web amélioré
```

## 🚀 Déploiement

### **Raspberry Pi (Backend)**
```bash
# 1. Copier le dossier backend sur le Raspberry Pi
scp -r backend/ pi@192.168.1.53:/home/pi/motion/

# 2. Sur le Raspberry Pi, installer les dépendances
cd /home/pi/motion/backend
pip install -r requirements.txt

# 3. Démarrer le backend
python main_picamera2.py --api-port 8080
```

### **Windows (Frontend)**
```bash
# 1. Dans le dossier frontend sur Windows
cd frontend

# 2. Démarrer le serveur frontend
python server_enhanced.py 3000

# 3. Ouvrir dans le navigateur
# http://localhost:3000
```

## 🔧 Configuration

### **URL de l'API**
Dans le frontend, modifier l'URL par défaut :
```javascript
// Dans script.js, ligne 4
this.apiUrl = 'http://192.168.1.53:8080';  // IP du Raspberry Pi
```

### **Test de Connexion**
1. Ouvrir `http://localhost:3000`
2. Cliquer sur "Test Connection"
3. Vérifier que la température s'affiche

## 🌡️ Fonctionnalités de Température

### **Backend (Raspberry Pi)**
- Lecture automatique de la température CPU
- Endpoints API : `/status` et `/temperature`
- Support de plusieurs méthodes de lecture
- Conversion Celsius ↔ Fahrenheit

### **Frontend (Windows)**
- Widget de température en temps réel
- Codes couleur selon la température
- Monitoring continu
- Logs d'activité

## 🧪 Tests

### **Sur Raspberry Pi**
```bash
cd backend
python test_temp_direct.py      # Test lecture température
python test_api_debug.py        # Test API backend
```

### **Sur Windows**
```bash
cd frontend
python server_enhanced.py 3000  # Démarrage frontend
# Ouvrir http://localhost:3000
```

## 📊 Codes Couleur Température

- 🟢 **Vert** : < 50°C (Normal)
- 🟡 **Jaune** : 50-70°C (Attention)
- 🔴 **Rouge** : > 70°C (Danger)
- ⚫ **Gris** : Erreur de lecture

## 🔗 Endpoints API

- `GET /status` - Statut complet (inclut température)
- `GET /temperature` - Température uniquement
- `GET /enable_display` - Activer l'affichage
- `GET /disable_display` - Désactiver l'affichage
- `POST /config` - Modifier la configuration

## 🛠️ Dépannage

### **Température "Unknown"**
1. Vérifier que le backend fonctionne : `python test_api_debug.py`
2. Vérifier la lecture température : `python test_temp_direct.py`
3. Vérifier la console du navigateur (F12)

### **Problème de Connexion**
1. Vérifier l'IP du Raspberry Pi
2. Vérifier que le port 8080 est ouvert
3. Tester avec `ping 192.168.1.53`

---

**Système prêt !** 🎉
