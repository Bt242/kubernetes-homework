1. What is the role of a Deployment?
A Deployment a Kubernetes egyik magasabb szintű vezérlő objektuma, amely deklaratív módon kezeli az alkalmazás Podjainak és ReplicaSetjeinek életciklusát. Meghatározza a kívánt állapotot (például a használt konténer image-et, a replikaszámot, az erőforrás-beállításokat és a frissítési stratégiát), és folyamatosan gondoskodik arról, hogy a klaszter tényleges állapota megegyezzen a kívánt állapottal.

2. What is the role of a ReplicaSet?
A ReplicaSet feladata, hogy biztosítsa, hogy minden pillanatban pontosan a megadott számú azonos Pod példány fusson a klaszterben. A Deployment automatikusan létrehozza és kezeli a ReplicaSetet. Ha egy Pod leáll vagy törlésre kerül, a ReplicaSet ezt azonnal észleli, és elindít egy új Podot a helyére.

3. What is the role of a Service?
A Service egy állandó hálózati végpontot (stabil IP-címet és DNS-nevet) biztosít a dinamikusan változó Podok egy csoportja elé. Mivel a Podok újraindításkor vagy skálázáskor új IP-címet kapnak, a Service címke-kiválasztók (selectors) alapján automatikusan követi az aktuálisan futó, egészséges Podokat (endpoints), és elosztja köztük a beérkező forgalmat (load balancing).

4. Why does deleting a Pod not permanently break the application?
Egy Pod kézi törlése nem teszi tönkre véglegesen az alkalmazást, mert a Kubernetes öngyógyító (self-healing) mechanizmussal működik:
- A Deploymenthez tartozó ReplicaSet azonnal észreveszi, hogy a futó Podok száma a kívánt érték alá csökkent, és automatikusan létrehoz egy új csere-Podot.
- A Service automatikusan eltávolítja a törölt Podot az aktív végpontok közül, majd amint az új Pod elkészül (Running/Ready), felveszi azt a terheléselosztásba. Így a szolgáltatás folytonos marad.

5. What happens to the HPA replica count when a Python Pod is deleted?
A HPA (Horizontal Pod Autoscaler) által meghatározott kívánt replikaszám (desired replicas) nem csökken meg egy Pod törlése miatt. A ReplicaSet azonnal új Podot indít a törölt helyére, hogy fenntartsa a HPA által elvárt darabszámot (például az 5 replikát). A HPA replikaszáma kizárólag a mért CPU-kihasználtság és a célzott százalékos érték (50%) alapján változik, a stabilizációs ablak figyelembevételével.
