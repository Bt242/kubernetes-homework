# Multi-component cloud native application in a realistic environment

## 1. Alkalmazás áttekintése
Kétszintű (two-tier) webalkalmazás Kubernetes-ben, a `pib323` namespace-ben:
- **Nginx frontend:** Statikus HTML oldalt szolgál ki, és továbbítja az /api/* és /health kéréseket a Python backend felé.
- **Python backend:** Flask API, amely az /api/message, /api/info, /api/compute és /health végpontokat biztosítja.
- **Load generator:** Ugyanazt a Python Docker image-et futtatja APP_MODE=load-generator módban, párhuzamos kéréseket küld az /api/compute végpontra a HPA skálázás kiváltásához.

## 2. Architektúra
Böngésző / HTTP kliens
        |
        v (NodePort 30044)
  Nginx Frontend (1 replika, ConfigMap)
        |
        v (ClusterIP python-backend:8004)
  Python Backend (2-5 replika, HPA) <--- Python Load Generator (1 replika, ConfigMap)

## 3. Docker image készítése
docker build -t <sajat-image-nev>:<tag> ./python-app

## 4. Kubernetes telepítés
kubectl apply -f <manifest-fajl>.yaml -n pib323

## 5. Terhelésgenerálás
A load-generator-config ConfigMap paraméterei:
- BACKEND_URL: http://python-backend:8004
- REQUEST_INTERVAL: 1
- COMPUTE_DURATION: 5
- CONCURRENT_REQUESTS: 3

## 6. Erőforrás-kezelés

Python backend:
- CPU Request: 100m
- CPU Limit: 500m
- Memória Request: 128Mi
- Memória Limit: 256Mi

Nginx frontend:
- CPU Request: 50m
- CPU Limit: 250m
- Memória Request: 64Mi
- Memória Limit: 128Mi

Load generator:
- CPU Request: 50m
- CPU Limit: 200m
- Memória Request: 64Mi
- Memória Limit: 128Mi

CPU request vs. limit: A request a garantált minimum az ütemezéshez, a limit a maximálisan engedélyezett használat.
CPU limit túllépése: A konténer lassítva lesz, nem állítódik le.
Memória limit túllépése: A konténer OOMKilled hibával leáll, és a Kubernetes újraindítja.
CPU request és HPA: A HPA a CPU-kihasználtságot a CPU request százalékában számolja (használat / request).
Legnagyobb CPU-fogyasztó: A Python backend az /api/compute terhelés alatt.

## 7. HPA
Erőforrás: python-hpa (autoscaling/v2), célpont: Deployment/python-backend
Replikák: minReplicas: 2, maxReplicas: 5
Célérték: 50% átlagos CPU-kihasználtság
Ellenőrzés: kubectl get hpa -n pib323, kubectl top pods -n pib323, kubectl describe hpa python-hpa -n pib323

## 8. Hibatűrés
Egy Python backend vagy Nginx frontend Pod törlése után a Kubernetes automatikusan újat hoz létre:
kubectl delete pod -n pib323 <POD-NEVE>
kubectl get pods -n pib323 -w

Deployment: A Podok kívánt állapotát kezeli (replikaszám, image, frissítések).
ReplicaSet: Biztosítja, hogy pontosan a megadott számú Pod replika fusson.
Service: Stabil IP-címet/DNS-nevet ad, és az egészséges Podokhoz irányítja a forgalmat.
Pod törlése: A ReplicaSet pótolja a Podot, a forgalom a többi egészséges Podon folytatódik, a HPA által elvárt replikaszám nem változik.

## 9. Helm
Validálás és renderelés:
helm lint ./helm/pib323HW
helm template pib323-app ./helm/webapp --namespace pib323

Telepítés / Frissítés:
chmod +x deploy.sh
./deploy.sh

Ellenőrzés:
helm list -n pib323
helm status pib323-app -n pib323
helm get values pib323-app -n pib323 --all

Eltávolítás:
helm uninstall pib323-app -n pib323

A chart által kezelt összes erőforrás törlődik. A pib323 namespace üresen megmarad, mert a --create-namespace kapcsolóval jött létre.

## 10. Teszteredmények

![alt text](image.png)
![alt text](image-1.png)
![alt text](image-2.png)
![alt text](image-3.png)
![alt text](image-4.png)
![alt text](image-5.png)
![alt text](image-6.png)
![alt text](image-7.png)